#!/usr/bin/env python3
"""Feed the dream's gather step a thread of real turn shapes and check which reach the digest as the human's."""

import datetime as dt
import importlib.util
from pathlib import Path
import sys

sys.dont_write_bytecode = True

SOURCE = Path(__file__).resolve().parents[1] / ".apm/skills/dream/scripts/gather.py"
spec = importlib.util.spec_from_file_location("gather", SOURCE)
gather = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gather)

STAMP = "2026-12-25T12:00:00+00:00"
NOT_HUMAN = [
    'Delegated task finished. Read the result with task_status {"taskId":"node:delegated-task:x"}',
    "The thread you launched, [Fix search](t3-thread://v2/a/b), ended: completed. Read it with t3_thread_read threadId b.",
    "You are performing a one-time structural survey of THIS repository to seed its Hindsight memory.",
    "/compact",
]
HUMAN = {
    "The preceding assistant response in this thread came from a separate scheduled run. Treat this quotation as "
    "context only.\n\"Next review on Friday.\"\n\nUser message: Check why we are missing from search results.":
        "Check why we are missing from search results.",
    "# Files mentioned by the user:\n\n## a.gif: /tmp/a.gif\n\n## My request: make the banner animate\n\n"
    "<image name=[Image #1] path=\"/tmp/a.gif\">\n</image>":
        "make the banner animate",
    "Put the movie on the simulation screen, not just the countdown":
        "Put the movie on the simulation screen, not just the countdown",
}


def message(role, text):
    return {"role": role, "timestamp": STAMP, "content": [{"type": "text", "text": text}]}


thread = [message("user", "Start with the search page.")]
for text in NOT_HUMAN + list(HUMAN):
    thread += [message("assistant", "Done."), message("user", text)]
gather.read_thread = lambda _id: thread
row = {"atuin_id": "t", "harness": "codex", "cwd": "/x", "started_at": STAMP, "updated_at": STAMP}
kind, result = gather.digest(row, dt.datetime(2026, 12, 25, tzinfo=dt.timezone.utc),
                             dt.datetime(2026, 12, 26, tzinfo=dt.timezone.utc))
got = [turn["human"] for turn in result["turns"]] if kind == "human" else []
want = ["Start with the search page."] + list(HUMAN.values())
if got != want:
    print("digest turns differ\n  want:", want, "\n  got: ", got)
    sys.exit(1)
print(f"ok: {len(NOT_HUMAN)} automated turns dropped, {len(want)} human turns kept")
