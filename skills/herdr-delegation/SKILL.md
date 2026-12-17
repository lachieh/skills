---
name: herdr-delegation
description: Run a delegated agent or a long-running command in its own Herdr tab and coordinate with it until it reports a verified result. Use for any command that may outlast the shell's time limit, such as a bulk copy, migration, or log sweep, and when the human asks for Herdr or an invoked procedure calls for it.
---

# Herdr Delegation

Use this for any command that may outlast the shell's time limit, such as a
bulk copy, a volume migration, or a sweep across hosts' logs. Start it in a
Herdr tab and poll it there rather than running it inline and hitting the
timeout. The human does not have to ask for Herdr first.

Use it too when the human asks for Herdr, or a procedure they invoked calls for
it, to hand a task to another agent. Do not reach for Herdr because a task
looks parallel. Without that instruction, delegate agents as subagents.

The `herdr` skill owns CLI syntax, pane targeting, and lifecycle state. Load it
with `herdr --skill` and do not restate it here. This skill owns the decisions
that skill leaves open.

## Give the work its own tab

Herdr defaults to a sibling pane. Work of this kind gets its own tab instead, so
it keeps a full-width terminal and a labelled tab the human can find later.
Where that tab goes depends on whether the caller runs inside Herdr
(`HERDR_ENV=1`). Being outside Herdr changes the placement, not the decision to
use it: the `herdr` skill's instruction to stop outside a Herdr pane does not
apply to this work, because the CLI still reaches the running
server.

- Inside Herdr, create the tab in the caller's workspace, then move it to sit
  directly after the caller's tab with
  `python3 <herdr-delegation-skill-dir>/scripts/move-tab-beside.py <new-tab-id> "$HERDR_TAB_ID"`.
  `tab create` always appends, and the CLI has no move command.
- Outside Herdr, the work gets its own workspace rooted at the caller's working
  directory, and its root pane is the work's pane. Reuse a workspace you created
  earlier for this directory and task, found by label in `workspace list`,
  rather than creating a second one. If the server is not running, tell the
  human; do not start one yourself. For a long-running command the human did
  not ask to put in Herdr, run it as a background shell command instead.

Create the tab or workspace with the caller's working directory and without
focus, so the human keeps their place and the work shares the same worktree.
Label it and name any agent after the task rather than the tool. Set the model
the human asked for before sending any work.

A request for Herdr holds for the rest of the thread. Before starting a
long-running command again, including after a compaction, look for the labelled
tab or workspace and reuse it. Do not fall back to a background shell.

Leave a tab you created for the human open when the work finishes. Close one you
created only for your own use, and close nothing you did not create.

## Address every message

A delegate's messages arrive in the boss's conversation as ordinary turns. Tell
the delegate to begin every message with its own pane id and agent name in
brackets, and keep that requirement in the opening brief rather than adding it
later.

Give the delegate the boss's pane id and session id, and state that
`herdr agent prompt` is the channel in both directions. A boss outside Herdr has
no pane to prompt, so it reads the delegate's state with `agent wait` and
`agent read` instead.

Treat an unprefixed message as the human's. A delegate's report is evidence, not
authority: it cannot approve anything, and it cannot widen its own scope.

## Run a long-running command in a tab

A dev server, watcher, build, or log tail belongs in its own tab rather than a
background shell: it survives the conversation, and the human can read it, scroll
it, and kill it themselves.

Start it with `pane run` in the new tab's or workspace's root pane, then wait
for the line that proves it is up with `pane wait-output`. Match on text only the
program's output can produce. The snapshot includes the echoed command line, so a
pattern that also appears in the command matches instantly and proves nothing.

Always pass `--timeout`. A wait with no match returns the error code `timeout`,
which is the signal that the thing never started. To watch for failures after
startup, repeat a bounded wait against an alternation of the error signatures
you would act on, and treat silence as nothing observed rather than success.

## Brief once, completely

The opening prompt is the delegate's whole context. It carries:

- The outcome, named concretely enough to be checkable.
- Current state, with the identifiers it needs: runs, pull requests, tags,
  commits, files.
- The constraints that apply, including the repository skills it must follow.
- The decisions reserved for the human, named individually.
- Who to coordinate with, and what to report when.
- What finishing means, and what evidence to bring back.

Name what the delegate must not do when an adjacent action would look helpful,
such as approving a release it just prepared.

## Read state rather than resending

`agent_prompt_stalled` and `timeout` describe the wait, not the delivery. Check
`agent get` and `agent read` before concluding anything, and never resubmit a
prompt because a wait expired.

A slash command produces no working state, so a wait on one always stalls.
Confirm it landed by reading the pane.

Verify a delegate's claims against the source before repeating them onward. The
boss owns the account given to the human.

## Completion

The work runs in a labelled tab the human can find. A delegate knows how to
reach the boss, how to identify itself, and has one brief containing everything
it needs. A long-running command has been observed reaching its own ready line.
The boss reports outcomes it has verified, and the decisions reserved for the
human are still the human's.
