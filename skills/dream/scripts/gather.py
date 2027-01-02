#!/usr/bin/env python3
"""Build the private digest a dream reads, and keep the dream's watermark and lock.

  gather.py start [--force] [--since RFC3339]   take the lock, write the digest, print the manifest
  gather.py finish --run ID                     advance the watermark to the run's start, delete the digest, release the lock
  gather.py abort --run ID                      delete the digest, release the lock, keep the watermark

Exit codes: 0 digest written, 1 the run does not hold the lock, 3 nothing to do yet,
4 another dream holds the lock.
"""
import argparse, concurrent.futures as cf, datetime as dt, json, os, re, shutil, subprocess, sys, tempfile, time, uuid
from graphlib import TopologicalSorter

STATE = os.path.join(os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state"), "lachie", "dream")
LOCK = os.path.join(STATE, "lock")
STATE_FILE = os.path.join(STATE, "state.json")
MIN_GAP_HOURS = 20
MIN_THREADS = 3
LOCK_STALE_HOURS = 18

NOT_HUMAN = (
    "<agent-message", "<system-reminder", "<command-", "<task-notification", "Caveat:",
    "<local-command", "<user-prompt-submit-hook", "[Request interrupted", "<environment_context",
    "<user_instructions", "# AGENTS.md", "<turn_aborted", "This session is being continued",
    "<subagent_notification", "<permissions", "[T3 Code", "Delegated task node:",
    "Background command", "Update on pull request", "Continue where you left off",
    "Delegated task finished", "The thread you launched", "You are performing a one-time structural survey",
    "Note: Stop on this thread also stopped these delegated tasks before they finished.",
)
DELEGATED_NOTICE = re.compile(
    r'^Delegated task ".*?" \[(?:completed|failed|interrupted)\] in child thread \S+ \([^\n]*?\)'
    r'(?::|\. Use task_status with taskId \S+ to read the result\.)', re.S)
T3_NOTICE = re.compile(
    r"^(?:Context handoff \([^\n)]+\):\nProvider context handoff\. Thread: \S+\."
    r"|\[Historical \w+; \w+; (?:thread=[^;\]\n]+|same thread and run)(?:; [^\]\n]+)?\](?:\n|$)"
    r"|Pull request #\d+ \(https?://[^\s)]+\) was "
    r"(?:merged into [^\n]+|closed without merging), "
    r"so T3 Code stopped watching it\.)")
AGENT_BRIEF = re.compile(
    r"^(Context handoff|\"?reply with exactly|You own this task|Act as the \w+ sub-agent|Design and run an eval)"
    r"|\bLachie('s)?\b")
FILLER = {"continue", "continue.", "go", "ok", "retry", "next"}
WRAPPERS = (
    re.compile(r"^This thread's goal is already set.*?\n\n", re.S),
    re.compile(r"^The preceding assistant response in this thread came from a separate scheduled run.*?User message:\s*", re.S),
    re.compile(r"^# Files mentioned by the user:.*?## My request:\s*", re.S),
)
SLASH_COMMAND = re.compile(r"^/\S+$")
REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
EMPHASIS = re.compile(
    r"\b(again|already (said|told|did|fixed|decided)|i thought (we|i)|ftr|from now on|every time|"
    r"keep (asking|doing)|how many times|remember|stop (asking|doing)|why did you|i said)\b", re.I)
QUOTE = re.compile(r"\[assistant[- ]quote|t3-citation://", re.I)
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


def instant(stamp):
    moment = dt.datetime.fromisoformat(stamp)
    return moment if moment.tzinfo else moment.replace(tzinfo=dt.timezone.utc)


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


def read_thread(atuin_id):
    for attempt in range(3):
        try:
            shown = subprocess.run(["atuin", "threads", "show", atuin_id, "--style", "json"],
                                   capture_output=True, text=True, timeout=180)
        except subprocess.TimeoutExpired:
            continue
        if shown.returncode == 0:
            return json.loads(shown.stdout)["messages"]
        time.sleep(2 ** attempt)
    return None


def digest(row, since, until):
    messages = read_thread(row["atuin_id"])
    if messages is None:
        return "unread", row["atuin_id"]
    turns, tail, opening = [], "", True
    for message in messages:
        text = REMINDER.sub("", text_of(message)).strip()
        if message["role"] == "assistant":
            tail = text or tail
            continue
        if (message["role"] != "user" or not text or text.startswith(NOT_HUMAN)
                or DELEGATED_NOTICE.match(text) or T3_NOTICE.match(text)):
            continue
        if opening and AGENT_BRIEF.search(text):
            return "agent", None
        opening = False
        if not message.get("timestamp") or not since <= instant(message["timestamp"]) < until:
            continue
        for wrapper in WRAPPERS:
            text = wrapper.sub("", text).strip()
        text = re.sub(r"<image name=[^>]*>\s*</image>", "", text).strip()
        if not text or text.lower() in FILLER or SLASH_COMMAND.match(text):
            continue
        turns.append({
            "_identity": (message["timestamp"], text),
            "agent_before": tail[-700:],
            "human": text[:3000],
            "emphasis": bool(EMPHASIS.search(text) or QUOTE.search(text)),
            "approved_a_question": bool(ASKED.search(tail[-300:]) and APPROVAL.search(text) and len(text) < 160),
        })
    if not turns:
        return "empty", None
    return "human", {"id": row["atuin_id"], "harness": row["harness"], "project": project_of(row["cwd"]),
                     "cwd": row["cwd"], "branch": row.get("git_branch"), "started": row["started_at"][:16],
                     "updated": row["updated_at"][:16], "title": row.get("title"), "turns": turns}


def read_run():
    try:
        with open(os.path.join(LOCK, "run.json")) as f:
            return json.load(f)
    except FileNotFoundError:
        return None


def release(run):
    if run:
        shutil.rmtree(run["digest_dir"], ignore_errors=True)
    shutil.rmtree(LOCK, ignore_errors=True)


def take_lock():
    os.makedirs(STATE, exist_ok=True)
    try:
        os.mkdir(LOCK)
    except FileExistsError:
        if now().timestamp() - os.path.getmtime(LOCK) < LOCK_STALE_HOURS * 3600:
            return False
        release(read_run())
        os.mkdir(LOCK)
    return True


def start(args):
    state = read_state()
    since = args.since or state.get("last_success") or (now() - dt.timedelta(days=7)).isoformat()
    if not args.force and state.get("last_success"):
        gap = now() - instant(state["last_success"])
        if gap < dt.timedelta(hours=MIN_GAP_HOURS):
            print(json.dumps({"skip": f"last dream finished {gap} ago"}))
            return 3
    if not take_lock():
        print(json.dumps({"skip": "another dream holds the lock", "lock": LOCK}))
        return 4
    started = now()
    run = {"run": uuid.uuid4().hex[:12], "since": instant(since).isoformat(), "started": started.isoformat(),
           "digest_dir": tempfile.mkdtemp(prefix="dream-")}
    with open(os.path.join(LOCK, "run.json"), "w") as f:
        json.dump(run, f)
    try:
        return gather(run, instant(run["since"]), started, args.force)
    except BaseException:
        release(run)
        raise


def unique_threads(rows, results):
    candidates = {row["atuin_id"]: (row, thread)
                  for row, (kind, thread) in zip(rows, results) if kind == "human"}
    order = TopologicalSorter()
    for identifier in sorted(candidates):
        row, _ = candidates[identifier]
        order.add(identifier)
        for ancestor in (row.get("parent_atuin_id"), row.get("root_atuin_id")):
            if ancestor in candidates and ancestor != identifier:
                order.add(identifier, ancestor)

    owners = {}
    for identifier in order.static_order():
        row, thread = candidates[identifier]
        root = row.get("root_atuin_id") or row.get("parent_atuin_id") or identifier
        turns = []
        for turn in thread["turns"]:
            key = (root, turn.pop("_identity"))
            if owners.setdefault(key, identifier) == identifier:
                turns.append(turn)
        if turns:
            yield {**thread, "turns": turns}


def gather(run, since, until, force):
    listed = subprocess.run(["atuin", "threads", "list", "--since", run["since"], "--exclude-subagents",
                             "--style", "ndjson", "--limit", "100000"],
                            capture_output=True, text=True, check=True).stdout
    rows = [json.loads(line) for line in listed.splitlines() if line.strip()]
    rows = [r for r in rows if not any(p in (r.get("cwd") or "") for p in PRIVATE_DIRS)]
    with cf.ThreadPoolExecutor(12) as pool:
        results = list(pool.map(lambda r: digest(r, since, until), rows))
    threads = list(unique_threads(rows, results))
    unread = [value for kind, value in results if kind == "unread"]
    if len(threads) < MIN_THREADS and not unread and not force:
        release(run)
        print(json.dumps({"skip": f"{len(threads)} human threads since {run['since']}"}))
        return 3
    by_project = {}
    for thread in sorted(threads, key=lambda t: t["started"]):
        by_project.setdefault(thread["project"], []).append(thread)
    shards = {}
    for project, items in by_project.items():
        path = os.path.join(run["digest_dir"], f"{re.sub(r'[^\w.-]', '_', project)}.ndjson")
        with open(path, "w") as f:
            for item in items:
                f.write(json.dumps(item) + "\n")
        shards[project] = {"path": path, "threads": len(items), "turns": sum(len(i["turns"]) for i in items),
                           "emphasis": sum(t["emphasis"] for i in items for t in i["turns"]),
                           "approved_questions": sum(t["approved_a_question"] for i in items for t in i["turns"]),
                           "cwds": sorted({i["cwd"] for i in items})}
    print(json.dumps({**run, "threads_listed": len(rows), "human_threads": len(threads),
                      "unread": unread, "shards": shards}, indent=2))
    return 0


def end(run_id, advance):
    run = read_run()
    if not run or run["run"] != run_id:
        print(json.dumps({"error": f"run {run_id} does not hold the lock"}), file=sys.stderr)
        return 1
    if advance:
        state = read_state()
        state["last_success"] = run["started"]
        with open(STATE_FILE + ".tmp", "w") as f:
            json.dump(state, f)
        os.replace(STATE_FILE + ".tmp", STATE_FILE)
    release(run)
    print(json.dumps({"watermark": read_state().get("last_success"), "digest_removed": run["digest_dir"]}))
    return 0


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("start")
    s.add_argument("--force", action="store_true")
    s.add_argument("--since")
    for command in ("finish", "abort"):
        sub.add_parser(command).add_argument("--run", required=True)
    args = parser.parse_args()
    if args.command == "start":
        return start(args)
    return end(args.run, args.command == "finish")


if __name__ == "__main__":
    sys.exit(main())
