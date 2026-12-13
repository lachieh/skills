---
name: reflect
description: Find where this thread went wrong and fix the instruction that caused it, now. Use when Lachie asks how to stop a mistake happening again, asks where an agent went wrong, or asks for a skill or AGENTS.md to learn from the work.
---

# Reflect

Reflect turns a mistake in the current work into a change to the text or
mechanism that produced it, and applies that change straight away. It answers
"where did you go wrong?" and "how do we stop this happening again?" in the
same thread, including partway through a long run. `dream` does the same thing
overnight across every thread, and uses this routing table.

## Procedure

1. **Take the span.** Use this thread unless Lachie named another thread or a
   span such as the last few hours. Read a named thread through the host's
   thread tools or `atuin threads show`.
2. **Find each correction.** Find each place Lachie redirected the work, and
   the agent move he redirected. Name the move. "The agent asked before
   merging" is a move. "The agent was cautious" is not.
3. **Find the cause.** Read the instruction text the agent was following: the
   project's `AGENTS.md` or `CLAUDE.md`, its local skills, the loaded shared
   skills, and agent memory. The cause is one of these:
   - a line that told the agent to do the wrong thing,
   - a missing step or fact,
   - a rule that is already written and was not followed.
4. **Land it.** Make the change in the owning file using the routing table, then
   verify it. Do not wait for row-by-row approval. When two homes could own a
   lesson and the choice changes behavior elsewhere, ask once with the host's
   question tool and give a recommended option.
5. **Confirm.** Reply with one line per change: the file and the rule it now
   carries. Then continue the work that was in progress.

## Routing

| Lesson | Home |
|---|---|
| Repository text produced the wrong move | Change that line where it is written |
| A convention of one project | That project's `AGENTS.md` or `CLAUDE.md` |
| A procedure of one project | That project's local skill, such as `.agents/skills/<name>/` |
| A step missing from a shared skill | That skill in `lachie-skills` |
| A working rule of Lachie's that applies everywhere | `lachie-mode` in `lachie-skills` |
| A written rule that was broken again | `correct`: a check, test, or hook in the repository |
| A fact about a machine, account, or environment | Agent memory for that project |
| One task's detail, or a decision later reversed | Nowhere |

Apply `principle-encode-lessons-in-structure` before writing prose. A rule
that already failed as prose needs a mechanism, not a second sentence. A hook
that ships in `lachie-skills` lands, releases, and rolls out like any other
change. Only changes to harness permission settings go to Lachie as a
recommendation.

## Where the edit lands

- In the repository this thread works in, the change joins the thread's work
  and ships with it.
- In another repository, open a pull request from a fresh worktree and carry it
  to merged with `shipit`. A change to `lachie-skills` is released with that
  repository's release procedure.
- Write a new or substantially changed skill through `technical-writing`, then
  `unslop`. Run the repository's skill validator on every touched skill.

Skill repositories can be public. Write every edit with placeholders. A
hostname, address, account, vault name, or quoted session line never goes
into one.

## Completion

Every correction in the span has a change that landed, a recommendation
waiting on Lachie, or a stated reason it needs none. Each landed change passes
the repository's validation.
