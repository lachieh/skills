---
name: recall
description: Answer where work stands, from live repository, pull request, and deploy state first and session records second. Use when resuming work, when Lachie asks for status, or when he says something was already done or decided elsewhere.
---

# Recall

Recall answers "where's this at?", "is this done?", "what's left?", and "we
already did this" with evidence, briefly. Live state is the record. Session
records explain how it got there.

## Procedure

1. **Answer the question asked.** A status question gets a status, and "we
   already fixed this" gets the fix. A timeline is only for a request for one.
2. **Follow Lachie's pointer first.** When he names a thread, project, commit,
   or link, or quotes an earlier message, read that first. Treat it as the
   answer unless the evidence contradicts it. When it does, show the evidence.
   Do not argue for an alternative design.
3. **Read live state.** In each repository involved:
   - `git status`, recent `git log`, and whether the branch is behind local
     and remote `main`.
   - Open and recently merged pull requests.
   - The latest release or deploy, and whether it includes the work.
   - Other worktrees of the same repository that hold related work.
4. **Search sibling projects.** When the answer could live in another project,
   search its checkout and configuration, such as `mise.toml`, `AGENTS.md`,
   and its local skills, as well as its history. One search term that finds
   nothing does not show the thing is absent. Search the names Lachie used.
5. **Read session records last.** Use `atuin threads search` and `atuin threads
   show`, or the host's thread tools, for the decisions and reasons that live
   state does not hold. Read only the relevant parts. For a large span, split
   the records by project and delegate reading through `configure-models` with
   the `exploration` role at `S`. Keep only findings and thread ids.
6. **Check before repeating work.** When the task looks like work that was
   started elsewhere, confirm it is not already done before you start it.
7. **After `/compact`**, reread the decisions this thread made before acting on
   your summary of them.

## Answer

- **Status.** One to three lines answering the question, each claim checked
  against live state. Tag work items with `[merged #N]`, `[open PR #N]`,
  `[in flight <branch>]`, `[uncommitted]`, `[released <version>]`, or
  `[not started]`.
- **Waiting on you.** Only what Lachie must do himself. For each item, say
  exactly what to do and why. Leave out anything the agent can find out or do.
- **Next.** The next action, which you then take unless it is his.

When Lachie asks for a timeline, write one dated line per thread with its
outcome to a file and link it. Cite threads by id and shared evidence by link.
Keep private details out of any public output.
