#!/usr/bin/env python3
"""Feed the dream's gather step a thread of real turn shapes and check which reach the digest as the human's."""

import contextlib
import datetime as dt
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.dont_write_bytecode = True

SOURCE = Path(__file__).resolve().parents[1] / ".apm/skills/dream/scripts/gather.py"
spec = importlib.util.spec_from_file_location("gather", SOURCE)
gather = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gather)

STAMP = "2026-12-25T12:00:00+00:00"
NOT_HUMAN = [
    'Delegated task "Review search" [completed] in child thread abc (review): Done.',
    'Delegated task "Review "quoted" title" [failed] in child thread def (test): Failed.',
    'Delegated task "Index" [interrupted] in child thread ghi (worker): Interrupted.',
    'Delegated task finished. Read the result with task_status {"taskId":"node:delegated-task:x"}',
    "The thread you launched, [Fix search](t3-thread://v2/a/b), ended: completed. Read it with t3_thread_read threadId b.",
    "You are performing a one-time structural survey of THIS repository to seed its Hindsight memory.",
    "Context handoff (delta_since_target_last_seen):\nProvider context handoff. Thread: thread-placeholder. Continue work.",
    "Context handoff (full):\nProvider context handoff. Thread: thread-placeholder. Continue work.",
    "[Historical user; user_message; thread=thread-placeholder; timestamp=example]\nOld human message.",
    "[Historical user; user_message; same thread and run; status=completed]\nAnother old message.",
    "[Historical user; user_message; thread=thread-placeholder; status=completed]",
    "[Historical assistant; assistant_message; thread=thread-placeholder; timestamp=example]\nOld assistant message.",
    "Note: Stop on this thread also stopped these delegated tasks before they finished. task-placeholder",
    'Delegated task "Review search" [completed] in child thread thread-id (…abcd). Use task_status with taskId task-id to read the result.',
    "Pull request #123 (https://example.org/org/repo/pull/123) was merged into main by reviewer as abc1234, so T3 Code stopped watching it.\n\nMore details.",
    "Pull request #124 (https://example.org/org/repo/pull/124) was closed without merging, so T3 Code stopped watching it. If needed, inspect it.",
]
SLASH_COMMANDS = ["/compact"]
HUMAN = [
    'Delegated task "Review search" [completed] in child thread thread-id (…abcd). Please review it.',
    "Pull request #123 (https://example.org/org/repo/pull/123) was merged into main by reviewer. Please check it.",
    "Pull request #124 was closed without merging. Can you investigate?",
    "Context handoff (full): Please explain the provider handoff.",
    "[Historical user; user_message; thread=thread-placeholder] is an example label.",
    "Note: Stop on this thread also stopped these delegated tasks before they finished? Is that expected?",
    'Delegated task "Review search" [completed] is the label I want to use.',
    "Put the movie on the simulation screen, not just the countdown",
]
WRAPPED_HUMAN = {
    "The preceding assistant response in this thread came from a separate scheduled run. Treat this quotation as "
    "context only.\n\"Next review on Friday.\"\n\nUser message: Check why we are missing from search results.":
        "Check why we are missing from search results.",
    "# Files mentioned by the user:\n\n## a.gif: /tmp/a.gif\n\n## My request: make the banner animate\n\n"
    "<image name=[Image #1] path=\"/tmp/a.gif\">\n</image>": "make the banner animate",
}


def message(role, text):
    return {"role": role, "timestamp": STAMP, "content": [{"type": "text", "text": text}]}


thread = [message("user", "Start with the search page.")]
for text in NOT_HUMAN + SLASH_COMMANDS + HUMAN + list(WRAPPED_HUMAN):
    thread += [message("assistant", "Done."), message("user", text)]
gather.read_thread = lambda _id: thread
row = {"atuin_id": "t", "harness": "codex", "cwd": "/x", "started_at": STAMP, "updated_at": STAMP}
since = dt.datetime(2026, 12, 25, tzinfo=dt.timezone.utc)
until = since + dt.timedelta(days=1)
kind, result = gather.digest(row, since, until)
got = [turn["human"] for turn in result["turns"]] if kind == "human" else []
want = ["Start with the search page."] + HUMAN + list(WRAPPED_HUMAN.values())
if got != want:
    print("digest turns differ\n  want:", want, "\n  got: ", got)
    sys.exit(1)
print(f"ok: {len(NOT_HUMAN)} automated turns dropped, {len(want)} human turns kept")

for notice in NOT_HUMAN:
    thread = [message("user", notice), message("user", "You own this task: review search.")]
    kind, _ = gather.digest(row, since, until)
    if kind != "agent":
        print("automated notice must not consume the opening agent-brief check:", notice, kind)
        sys.exit(1)
    thread = [message("user", notice), message("user", "Please continue with search.")]
    kind, result = gather.digest(row, since, until)
    if kind != "human" or [turn["human"] for turn in result["turns"]] != ["Please continue with search."]:
        print("automated opening notice must preserve the human follow-up:", notice, kind, result)
        sys.exit(1)
print("ok: opening notices preserve agent-brief detection and human follow-ups")


def fork(identifier, root, **fields):
    return {**row, "atuin_id": identifier, "parent_kind": "fork", "parent_atuin_id": root,
            "root_atuin_id": root, **fields}


rows = [
    fork("a-nested", "root", parent_atuin_id="fork"),
    fork("fork", "root"),
    fork("continuation", "root", parent_kind="continuation"),
    {**row, "atuin_id": "root"},
    {**row, "atuin_id": "other"},
    fork("orphan-b", "missing"),
    fork("orphan-a", "missing"),
    fork("duplicate-only", "root", cwd="/Projects/empty"),
]
copy = message("user", "Please fix this again.")
later = {**copy, "timestamp": "2026-12-25T13:00:00+00:00"}
threads = {
    "root": [{**copy, "id": "original"}],
    "a-nested": [copy, later, message("user", "A fork-only follow-up.")],
    "continuation": [copy, message("user", "Continue this work.")],
    "fork": [{**copy, "id": "copy"}, later, message("user", "A fork-only follow-up.")],
    "other": [copy],
    "orphan-a": [copy],
    "orphan-b": [copy, message("user", "Orphan follow-up.")],
    "duplicate-only": [copy],
}
gather.read_thread = lambda identifier: threads[identifier]
listed = subprocess.CompletedProcess([], 0, stdout="\n".join(json.dumps(r) for r in rows))
with tempfile.TemporaryDirectory() as directory:
    output = io.StringIO()
    with patch.object(gather.subprocess, "run", return_value=listed), contextlib.redirect_stdout(output):
        gather.gather({"since": since.isoformat(), "digest_dir": directory}, since, until, True)
    manifest = json.loads(output.getvalue())
    assert set(manifest["shards"]) == {"home"} and manifest["human_threads"] == 6, manifest
    shard = Path(manifest["shards"]["home"]["path"])
    items = [json.loads(line) for line in shard.read_text().splitlines()]
    result = {item["id"]: [turn["human"] for turn in item["turns"]] for item in items}
    assert result == {
        "root": ["Please fix this again."],
        "fork": ["Please fix this again.", "A fork-only follow-up."],
        "other": ["Please fix this again."],
        "continuation": ["Continue this work."],
        "orphan-a": ["Please fix this again."],
        "orphan-b": ["Orphan follow-up."],
    }, result
    assert all(set(turn) == {"agent_before", "human", "emphasis", "approved_a_question"}
               for item in items for turn in item["turns"])
print("ok: fork copies deduplicated within families without dropping unique turns")
