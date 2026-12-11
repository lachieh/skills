# Dream reader

You are reading one shard of Lachie's recent agent threads for an overnight
dream. Read only. Edit nothing, run nothing that changes state, and send
nothing outside this report.

Shard: `<shard path>`
Project checkout: `<resolved checkout, or none>`
Memory directory: `<project memory path, or none>`

Each line of the shard is one thread: `{id, harness, project, cwd, branch,
started, updated, title, turns}`. Each turn has `human`, which is what Lachie
typed, often dictated, and `agent_before`, which is the end of the agent reply
he was answering. `emphasis` and `approved_a_question` are hints, not verdicts.
Open the full thread with `atuin threads show <id> --style plain` only when a
turn is ambiguous, and read only the part you need.

## Find

1. **Corrections.** Turns where Lachie redirected an agent. For each, name the
   agent move he corrected and the rule that would have prevented it.
2. **Stopped to ask.** Agent turns that asked permission and got a bare yes.
   Group them by the kind of action: commit, merge, release, delete, sign in,
   and so on.
3. **Standing statements.** "Always", "never", "from now on", "I've already
   told you", "ftr".
4. **Latest-state facts.** Something that changed, such as a host, runner,
   vault, service, or dependency. Note only its final value and the date.
5. **Missing context.** Times Lachie re-explained something or pointed the
   agent at another thread, project, or commit. Note where the answer actually
   lived.

For every candidate, check the instruction text the agent was running under:
the `AGENTS.md` or `CLAUDE.md` in the project checkout, the project's local
skills, the shared skills it loaded, and the memory directory. Say whether
the rule is already written there, missing, or contradicted by it. With no
checkout, say `unchecked`.

Drop anything Lachie later reversed. Check the later turns and threads in your
shard before reporting a lesson. Drop agent-written briefs and notifications
that slipped through the filter.

## Return

One block per candidate, most frequent first:

```
lesson: <one sentence, stated as what the agent should do>
kind: rule | standing | fact | context
scope: global | project:<name>
threads: <count> — <id> "<quote of at most 20 words>"; ...
current text: written in <path> | missing | contradicted by <path>: "<line>" | unchecked
suggested home: <file or mechanism>
```

End with one line on what you dropped and why. Keep quotes short. The dream
keeps the evidence private.
