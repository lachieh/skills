#!/usr/bin/env python3
"""Build the private digest a dream reads, and keep the dream's watermark and lock.

  gather.py start [--force] [--since RFC3339]   take the lock, write the digest, print the manifest
  gather.py finish                              advance the watermark to the start time, release the lock
  gather.py abort                               release the lock, keep the watermark

Exit codes: 0 digest written, 3 nothing to do yet, 4 another dream holds the lock.
"""
import argparse, concurrent.futures as cf, datetime as dt, json, os, re, shutil, subprocess, sys, tempfile

STATE = os.path.join(os.environ.get("XDG_STATE_HOME", os.path.expanduser("~/.local/state")), "lachie", "dream")
LOCK = os.path.join(STATE, "lock")
STATE_FILE = os.path.join(STATE, "state.json")
MIN_GAP_HOURS = 20
MIN_THREADS = 3
LOCK_STALE_HOURS = 6

NOT_HUMAN = (
    "<agent-message", "<system-reminder", "<command-", "<task-notification", "Caveat:",
    "<local-command", "<user-prompt-submit-hook", "[Request interrupted", "<environment_context",
    "<user_instructions", "# AGENTS.md", "<turn_aborted", "This session is being continued",
    "<subagent_notification", "<permissions", "[T3 Code", "Delegated task node:",
    "Background command", "Update on pull request", "Continue where you left off",
)
AGENT_BRIEF = (
    "Context handoff", "reply with exactly", '"reply with exactly', "You own this task", "Act as the",
    "You are ", "Goal: ", "Job: ", "Task: ", "Design and run an eval",
)
FILLER = {"continue", "continue.", "go", "ok", "retry", "next"}
GOAL_WRAPPER = re.compile(r"^This thread's goal is already set.*?\n\n", re.S)
REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
EMPHASIS = re.compile(
    r"\b(again|already (said|told|did|fixed|decided)|i thought (we|i)|ftr|from now on|every time|"
    r"keep (asking|doing)|how many times|remember|stop (asking|doing)|why did you|i said)\b", re.I)
QUOTE = re.compile(r"\[(assistant[- ]quote|Assistant quote)\]|t3-citation://", re.I)
ASKED = re.compile(r"(should i|want me to|shall i|say the word|do you want|would you like)[^?\n]*\?\s*$", re.I)
APPROVAL = re.compile(r"^\s*(yes|yep|yeah|do it|go( ahead)?|approved|merge it|ship it|/\S*shipit|ok go|do this)\b", re.I)
PRIVATE_DIRS = ("ClaudeProbe", "/private/var/folders", "/tmp/", "/T/tmp.")


def now():
    return dt.datetime.now(dt.timezone.utc)


def read_state():
    try:
        with open(STATE_FILE) as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def parse(stamp):
    if not stamp:
        return dt.datetime.min.replace(tzinfo=dt.timezone.utc)
    stamp = stamp.replace("Z", "+00:00")
    head, _, zone = stamp.partition("+")
    if "." in head:
        whole, frac = head.split(".")
        head = f"{whole}.{frac[:6].ljust(6, '0')}"
    return dt.datetime.fromisoformat(f"{head}+{zone}" if zone else head)


def text_of(message):
    parts = []
    for item in message.get("content") or []:
        if isinstance(item, dict) and item.get("type") in ("text", "input_text", "output_text"):
            parts.append(item.get("text") or "")
    return "\n".join(parts).strip()


def project_of(cwd):
    match = re.search(r"\.worktrees/([^/]+)/", cwd or "") or re.search(
        r"Projects/(?:github\.com/[^/]+/)?([^/]+)", cwd or "")
    return match.group(1) if match else "home"


def digest(row, since):
    shown = subprocess.run(["atuin", "threads", "show", row["atuin_id"], "--style", "json"],
                           capture_output=True, text=True, timeout=180)
    if shown.returncode:
        return None
    turns, tail, first_seen = [], "", False
    for message in json.loads(shown.stdout)["messages"]:
        text = text_of(message)
        if message["role"] == "assistant":
            tail = text or tail
            continue
        if message["role"] != "user" or not text or text.startswith(NOT_HUMAN):
            continue
        if parse(message.get("timestamp")) < since:
            first_seen = True
            continue
        text = REMINDER.sub("", GOAL_WRAPPER.sub("", text)).strip()
        if not text or text.lower() in FILLER:
            continue
        if not turns and not first_seen and text.startswith(AGENT_BRIEF):
            return None
        turns.append({
            "agent_before": tail[-700:],
            "human": text[:3000],
            "emphasis": bool(EMPHASIS.search(text) or QUOTE.search(text)),
            "approved_a_question": bool(ASKED.search(tail[-300:]) and APPROVAL.search(text) and len(text) < 160),
        })
    if not turns:
        return None
    return {"id": row["atuin_id"], "harness": row["harness"], "project": project_of(row["cwd"]),
            "cwd": row["cwd"], "branch": row.get("git_branch"), "started": row["started_at"][:16],
            "updated": row["updated_at"][:16], "title": row.get("title"), "turns": turns}


def take_lock():
    os.makedirs(STATE, exist_ok=True)
    try:
        os.mkdir(LOCK)
    except FileExistsError:
        age = now().timestamp() - os.path.getmtime(LOCK)
        if age < LOCK_STALE_HOURS * 3600:
            return False
        shutil.rmtree(LOCK)
        os.mkdir(LOCK)
    return True


def start(args):
    state = read_state()
    since = args.since or state.get("last_success") or (now() - dt.timedelta(days=7)).isoformat()
    if not args.force and state.get("last_success"):
        gap = now() - dt.datetime.fromisoformat(state["last_success"])
        if gap < dt.timedelta(hours=MIN_GAP_HOURS):
            print(json.dumps({"skip": f"last dream finished {gap} ago"}))
            return 3
    if not take_lock():
        print(json.dumps({"skip": "another dream holds the lock", "lock": LOCK}))
        return 4
    started = now().isoformat()
    listed = subprocess.run(["atuin", "threads", "list", "--since", since, "--exclude-subagents",
                             "--style", "ndjson", "--limit", "100000"],
                            capture_output=True, text=True, check=True).stdout
    rows = [json.loads(line) for line in listed.splitlines() if line.strip()]
    rows = [r for r in rows if not any(p in (r.get("cwd") or "") for p in PRIVATE_DIRS)]
    window = parse(since)
    with cf.ThreadPoolExecutor(12) as pool:
        threads = [t for t in pool.map(lambda r: digest(r, window), rows) if t]
    if len(threads) < MIN_THREADS and not args.force:
        os.rmdir(LOCK)
        print(json.dumps({"skip": f"{len(threads)} human threads since {since}"}))
        return 3
    out = tempfile.mkdtemp(prefix="dream-")
    os.chmod(out, 0o700)
    by_project = {}
    for thread in sorted(threads, key=lambda t: t["started"]):
        by_project.setdefault(thread["project"], []).append(thread)
    shards = {}
    for project, items in by_project.items():
        path = os.path.join(out, f"{re.sub(r'[^\w.-]', '_', project)}.ndjson")
        with open(path, "w") as f:
            for item in items:
                f.write(json.dumps(item) + "\n")
        shards[project] = {"path": path, "threads": len(items), "turns": sum(len(i["turns"]) for i in items),
                           "emphasis": sum(t["emphasis"] for i in items for t in i["turns"]),
                           "approved_questions": sum(t["approved_a_question"] for i in items for t in i["turns"]),
                           "cwds": sorted({i["cwd"] for i in items})}
    manifest = {"since": since, "started": started, "digest_dir": out,
                "threads_listed": len(rows), "human_threads": len(threads), "shards": shards}
    with open(os.path.join(LOCK, "run.json"), "w") as f:
        json.dump(manifest, f)
    print(json.dumps(manifest, indent=2))
    return 0


def end(advance):
    try:
        with open(os.path.join(LOCK, "run.json")) as f:
            run = json.load(f)
    except FileNotFoundError:
        print("no dream is running", file=sys.stderr)
        return 1
    if advance:
        state = read_state()
        state["last_success"] = run["started"]
        with open(STATE_FILE + ".tmp", "w") as f:
            json.dump(state, f)
        os.replace(STATE_FILE + ".tmp", STATE_FILE)
    shutil.rmtree(run["digest_dir"], ignore_errors=True)
    shutil.rmtree(LOCK)
    print(json.dumps({"watermark": read_state().get("last_success"), "digest_removed": run["digest_dir"]}))
    return 0


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("start")
    s.add_argument("--force", action="store_true")
    s.add_argument("--since")
    sub.add_parser("finish")
    sub.add_parser("abort")
    args = parser.parse_args()
    if args.command == "start":
        return start(args)
    return end(args.command == "finish")


if __name__ == "__main__":
    sys.exit(main())
