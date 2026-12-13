---
name: dream
description: Run the overnight dream. Read every thread Lachie started since the last dream, land the lessons that recur as merged changes, clean agent memory, and leave a morning summary. Use when the human or a scheduled task asks to dream.
---

# Dream

A dream replays the threads Lachie started since the last dream, across every
project and machine, and lands what they teach while he is away. It runs
unattended from start to finish. It reads, decides, edits, merges, and then
leaves one summary for him to read in the morning.

Lachie's own turns are the evidence. A correction he had to give twice is a
lesson. Anything an agent wrote is context, not evidence.

## 1. Gather

Run `python3 scripts/gather.py start`. It takes a lock, builds a private digest of
Lachie's turns since the watermark, splits it by project, and prints a
manifest. The dream state directory is `$XDG_STATE_HOME/lachie/dream`,
defaulting to `~/.local/state/lachie/dream`. It holds the watermark, the lock,
`watch.md`, memory snapshots, and morning reports.

- Exit 3: there is not enough new work yet. Reply with the one line it printed
  and stop.
- Exit 4: another dream holds the lock. Reply with that line and stop.
- Exit 0: continue. Keep the manifest's `run` id for step 5. `unread` lists
  threads atuin could not read after retries; name them under Coverage in the
  summary. Each shard lists its threads, its turns, and two signals.
  `emphasis` marks turns where Lachie repeated himself, quoted an agent, or
  stated a standing rule. `approved_a_question` marks a bare yes to an agent
  that stopped to ask.

The digest holds private names and credentials. Read it in place and keep it
out of every repository, pull request, and tracker. `finish` and `abort`
delete it.

## 2. Read

Resolve each shard's project to a checkout on this machine: its default
branch in an existing clone, or a fresh worktree of it. Threads from another
machine or a deleted worktree still belong to that project. A project with no
clone here goes under Coverage, and its lessons can only be watched.

Give each shard to one reader, and combine small shards so there are at most
six readers. Resolve readers through `configure-models` with the `review` role
at `M`, and run them concurrently. Pass `references/reader.md` with the shard's
path, the resolved checkout, and the project's memory directory filled in.
Claude Code keeps memory in `~/.claude/projects/<encoded path>/memory/`. Other
harnesses' memory stores are out of reach; name them under Coverage. Readers
only read and report.

## 3. Decide

Read `watch.md` in the dream state directory first. The boss then merges every
reader's candidates across shards with its entries and decides each one:

- **Rule.** Land it when it appears in two or more threads, or when Lachie
  stated it as standing: "always", "never", "from now on", "I've already told
  you".
- **Latest-state fact.** Something that changed, such as which runner, host,
  vault, or service is in use. Record only the final state, with its date.
- **Watch.** Seen once with no standing statement. Append it to `watch.md`
  with the thread id and date. A candidate that matches an existing entry is
  a rule. Remove entries older than 60 days.
- **Drop.** One-off task detail, decisions Lachie later reversed, guesses he
  rejected, speech-to-text slips, the tone of a frustrated turn, and anything
  that applies only to Lachie's own writing rather than to agents.

Before landing a rule, read the instruction text it would change. When that
text already states the rule and the mistake recurred anyway, the prose is
not holding. Route it to a check, test, or hook. When repository text caused
the mistake, for example a line telling agents to leave releases to a human,
change that line at its source.

## 4. Land

Route each lesson with `reflect`'s routing table. Work in one fresh worktree per
repository, cut from that repository's default branch, on a branch named
`dream/<date>`. Carry all of that night's changes for that repository in one
pull request, or one commit on local `main` where the repository's agent
instructions say work lands there.

Before writing, list the repository's open and recently merged `dream/` pull
requests and commits. Skip lessons they already carry, so a dream that reruns
after a failed night does not land anything twice.

- Write pull request text with placeholders. Never quote a session, hostname,
  account, vault, or credential.
- Carry each pull request to merged with `shipit`. Lachie authorized the
  dream to merge its own pull requests. The scheduled dream task is also his
  request to release and roll out `lachie-skills`: when a change lands there,
  run that repository's release procedure so every machine has it by morning.
- Agent memory lives outside source control. Copy each memory directory you
  will touch into `snapshots/<date>/` in the dream state directory before
  editing it, unless that night's snapshot already exists. Delete notes an agent saved that Lachie later contradicted or
  never confirmed, update latest-state facts in place, and keep each index
  short.
- A hook, check, or test that ships in `lachie-skills` is a change like any
  other: land it, release it, and roll it out the same night. Do not ask
  Lachie first.
- Leave these for Lachie: harness permission settings,
  credentials, product code, and production deploys. Put each in the summary
  with a recommendation.

A pull request that cannot merge stays open with its reason in the summary.
One repository failing does not stop the others.

## 5. Finish

When every shard is decided and every lesson is landed, watched, dropped, or
waiting on Lachie, run `python3 scripts/gather.py finish --run <id>`. It
moves the watermark to this dream's start and deletes the digest. When the
dream fails before that point, run `python3 scripts/gather.py abort --run <id>`
instead, so the next dream rereads the same threads. Both refuse when another
run holds the lock.

## Morning summary

Write the summary to `reports/<date>.md` in the dream state directory, and post
it as the final reply. Lead with what changed. Use no preamble.

- **Landed.** One line per merged pull request, with its link and the lessons
  it carries, each with the number of threads it came from.
- **Memory.** Notes removed and facts updated, one line each.
- **Needs you.** At most four decisions the dream is not allowed to make,
  each with a recommended option and what happens if he agrees. Anything the
  dream may land, it has already landed; it never appears here.
- **Watching.** Lessons seen once, one line each.
- **Coverage.** Threads read, projects, and anything the dream could not reach.
