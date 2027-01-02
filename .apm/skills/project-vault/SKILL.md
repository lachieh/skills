---
name: project-vault
description: Configure or migrate a per-project 1Password vault, service account and fnox setup for a repository, machine or worktree.
---

# Project vault

Inspect existing vault names, service-account access and fnox providers first. Reuse working setup. Follow the reference's replacement procedure for incompatible permissions. For individual item writes use `op-write-item` when installed, following the naming and access rules in `project-operations` (`../project-operations/SKILL.md`). Keep existing items and unrelated providers.

Read [`references/secrets-and-agent-access.md`](references/secrets-and-agent-access.md).
Create the service account before reading or creating any other secret. Until
it exists, every `op` call raises an approval on the human's desktop.

Copy `templates/scripts/setup-1password.sh`,
`templates/scripts/bootstrap-fnox.sh`, and `templates/fnox.toml`, and
substitute their placeholders. Do not write a setup script of your own. The
copied `setup-1password.sh` creates `project-<project>` and the
`agent-<project>` service account, stores its token as `op-service-account`,
and runs `bootstrap-fnox.sh` for this machine. Give the human the one command
that runs it in their own Terminal, with the absolute path of this checkout,
then poll for its result as the reference describes. The human does not have
to report back.

`fnox.toml` declares the items that hosting setup creates and marks each
`if_missing = "ignore"`, so entering a worktree prints no 1Password warning
before they exist. Add the browser-session files only when the project has to
work in a site without an API.

Complete when the reference's completion line holds. From here on, no command
may raise a 1Password prompt.
