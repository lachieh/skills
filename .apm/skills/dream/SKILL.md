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

Run `scripts/gather.py start`. It takes a lock, builds a private digest of
Lachie's turns since the watermark, splits it by project, and prints a
manifest. The dream state directory is `$XDG_STATE_HOME/lachie/dream`,
defaulting to `~/.local/state/lachie/dream`. It holds the watermark, the lock,
`watch.md`, memory snapshots, and morning reports.

- Exit 3: there is not enough new work yet. Reply with the one line it printed
  and stop.
- Exit 4: another dream holds the lock. Reply with that line and stop.
- Exit 0: continue. Each shard lists its threads, its turns, and two signals.
  `emphasis` marks turns where Lachie repeated himself, quoted an agent, or
  stated a standing rule. `approved_a_question` marks a bare yes to an agent
  that stopped to ask.

The digest holds private names and credentials. Read it in place and keep it
out of every repository, pull request, and tracker. `finish` and `abort`
delete it.

## 2. Read

Give each shard to one reader, and combine small shards so there are at most
six readers. Resolve readers through `configure-models` with the `review` role
at `M`, and run them concurrently. Pass `references/reader.md` with the shard's
path and working directories filled in. Readers only read and report.

## 3. Decide

The boss merges every reader's candidates across shards and decides each one:

- **Rule.** Land it when it appears in two or more threads, or when Lachie
  stated it as standing: "always", "never", "from now on", "I've already told
  you".
- **Latest-state fact.** Something that changed, such as which runner, host,
  vault, or service is in use. Record only the final state, with its date.
- **Watch.** Seen once with no standing statement. Append it to
  `watch.md` in the dream state directory with the thread id and date. When a
  later dream sees it again, it becomes a rule. Remove entries older than 60
  days.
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
repository, cut from that repository's default branch, and carry all of that
night's changes for that repository in one pull request.

- Write pull request text with placeholders. Never quote a session, hostname,
  account, vault, or credential.
- Carry each pull request to merged with `shipit`. The dream is authorized to
  merge its own pull requests. Follow the repository's own flow. Where the
  project lands work on local `main`, merge there.
- When a change lands in the `lachie-skills` repository, run that repository's
  release procedure so every machine has it by morning.
- Agent memory lives outside source control. Copy each memory directory you
  will touch into `snapshots/<date>/` in the dream state directory before
  editing it. Delete notes an agent saved that Lachie later contradicted or
  never confirmed, update latest-state facts in place, and keep each index
  short.
- Leave these for Lachie: harness permission settings, global hooks,
  credentials, product code, and production deploys. Put each in the summary
  with a recommendation.

A pull request that cannot merge stays open with its reason in the summary.
One repository failing does not stop the others.

## 5. Finish

When every shard is decided and every lesson is landed, watched, dropped, or
waiting on Lachie, run `scripts/gather.py finish`. It moves the watermark to
this dream's start and deletes the digest. When the dream fails before that
point, run `scripts/gather.py abort` instead. The next dream then rereads the
same threads.

## Morning summary

Write the summary to `reports/<date>.md` in the dream state directory, and post
it as the final reply. Lead with what changed. Use no preamble.

- **Landed.** One line per merged pull request, with its link and the lessons
  it carries, each with the number of threads it came from.
- **Memory.** Notes removed and facts updated, one line each.
- **Needs you.** At most four decisions, each with a recommended option and
  what happens if he agrees.
- **Watching.** Lessons seen once, one line each.
- **Coverage.** Threads read, projects, and anything the dream could not reach.
