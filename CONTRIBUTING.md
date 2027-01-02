# Contributing

This file covers changing the skills and agent, verifying the package, and
releasing it. Installation for each client is in [README.md](README.md).

## Source of truth

Follow [APM's authoring guide](https://microsoft.github.io/apm/producer/author-primitives/).
Edit `.apm/skills/` and `.apm/agents/lachie.agent.md`. Package identity, version,
and marketplace metadata live in `apm.yml`. Do not edit generated root files.

The build installs the package from a copy holding only `apm.yml`, `apm.lock.yaml`,
and `.apm/`, then generates shared `skills/`, Claude `agents/`, the Claude, Codex,
and Cursor plugin manifests, both marketplaces, and the OpenCode / Pi package
metadata at the root.

The build runs `apm install --frozen` in that copy. The entry under
`dependencies.apm` in `apm.yml` tracks Database Deslop. APM records its
commit and content hash in `apm.lock.yaml`. When the lock changes, regenerate
`skills/` with the sync command below. Keep local guidance in
`.apm/skills/database-workflow/` so the upstream files stay unchanged.

Installing from the repository root would let APM read the generated `skills/`
instead of `.apm/skills/`, and the drift check would compare the output with
itself. OpenCode uses the small adapter in `scripts/templates/opencode.js`;
APM 0.33.0 has no OpenCode plugin pack format. `reviews/` stays outside release
archives.

## Set up once

```sh
mise install
mise exec -- hk install
```

The release verifiers drive Codex, OpenCode, and Pi. `mise.ci.toml` pins them
and loads only with `MISE_ENV=ci`, which CI sets, so the everyday toolchain
stays small. It allowlists only the `@opencode/cli` install script. Native
verification resolves the managed executables with `mise which`, so another
globally installed binary cannot shadow them.

`hk install` registers the git hooks declared in `hk.pkl`. On every commit, a
change under `.apm/`, `apm.yml`, or the build script regenerates the root
package files and stages them into the same commit. A commit that touches a
generated root file without a matching source change fails the drift check.
`pre-push` runs the same check without fixing. Set `HK=0` to bypass a hook
deliberately.

## Add or change a skill

1. Create or edit `.apm/skills/<name>/SKILL.md`. The frontmatter carries `name`
   (matching the directory) and a one-line `description` that says what the
   skill does and when to use it.
2. Name it in `lachie-mode`. A skill the model may load goes under
   `Route procedures`. A skill only the human may start goes under
   `Human-invoked procedures` and sets `disable-model-invocation: true`, which
   hides it from the model entirely, so no other skill can route to it.
   `scripts/verify-package.py` enforces both lists, the frontmatter, and every
   local `references/`, `scripts/`, and `templates/` path.
3. Add a changeset, as described under [Release](#release).
4. Commit. The hook regenerates the root files and adds them to the commit.

## Verify

```sh
mise exec -- uv run scripts/build-release.py --sync
mise exec -- uv run scripts/build-release.py --check
mise exec -- python3 scripts/verify-package.py
MISE_ENV=ci mise install
MISE_ENV=ci mise exec -- python3 scripts/verify-codex-release.py .
MISE_ENV=ci mise exec -- python3 scripts/verify-native-release.py .
MISE_ENV=ci mise exec -- node scripts/verify-pi-release.mjs .
mise exec -- uv run scripts/verify-cursor-release.py .
```

Runtime checks use isolated temporary configuration. CI checks generated files
for drift, tests Codex installation and update, and checks Claude and OpenCode
skill and agent discovery, Pi package installation and skill discovery, and the
Cursor plugin manifest.

## Release

Every pull request carries a changeset, and CI fails without one. Run
`mise exec -- changeset`, choose `patch`, `minor`, or `major`, and write the
line that belongs in the changelog. A change that needs no release uses
`mise exec -- changeset --empty`.

Each push to `main` with pending changesets opens or updates the
`Version packages` pull request. Its commit runs `mise run version`, which
applies the changesets to `package.json` and `CHANGELOG.md`, copies the version
into both `apm.yml` fields, and regenerates the root files. Merging that pull
request leaves `main` on an untagged version, so CI validates it, creates the
`v<version>` tag and GitHub release with that version's changelog, and attaches
one combined ZIP.

Agents release with the repository's `release-lachie-skills` skill in
`.agents/skills/`. It merges the change and the version pull request, then runs
`scripts/rollout.sh` on every machine to update Claude Code, Codex, and
OpenCode and compare each installed copy with `main`.

All native installers consume `main`. No target-specific branches or releases
are needed. The old runtime branches contain historical releases and are no
longer updated.
