# lachie-skills

## 0.21.1

### Patch Changes

- f26e1c2: Accept public MCP clients across vendors with HTTPS, loopback HTTP and native callbacks. Verify exact redirect matching with the RFC 8252 loopback port exception.

## 0.21.0

### Minor Changes

- 8a92569: Add Database Deslop and its extension packs for SQL design and review. The database-workflow skill selects packs for Drizzle, SQLite, D1 and Postgres.

## 0.20.0

### Minor Changes

- bd02666: Connect remote MCP clients through OAuth registration, PKCE and browser consent. Validate forms and manage client state with TanStack Form and Query or DB. Use forms-and-data, authentication, mcp-server, operator-cli, webmcp, project-vault and ci-delivery independently or through project-bootstrap. SEO now owns agent-readable routes.

## 0.19.7

### Patch Changes

- 64e1322: Dream now keeps human replies after provider handoffs, skips automated notices and counts messages copied into thread forks only once.

## 0.19.6

### Patch Changes

- 5f314e7: Dream now excludes status notices for completed, failed and interrupted child tasks from the digest of human messages.

## 0.19.5

### Patch Changes

- 2c475e6: The Stop hook asks agents to fix reversible defects they report leaving unresolved. `interrogate` continues reviews when a provider is unavailable. `project-operations` directs passkey steps to the human's browser. Even with production approval, the human accepts agreements and confirms declaration answers.

## 0.19.4

### Patch Changes

- 9bd714a: Require the 1Password account at runtime during project bootstrap, verify the main checkout ignores fnox.local.toml before adoption setup, and exclude that file from Docker contexts at every depth.

## 0.19.3

### Patch Changes

- 10711bd: project-operations: leave the human signed in to dashboards in the shared browser, and sign out or switch accounts only when they ask.

## 0.19.2

### Patch Changes

- 24f84cb: Send agents back when a reply's open question sits above a closing "Otherwise" paragraph or reads "tell me if you'd rather", and add three lachie-mode rules: keep Lachie's personal details off anything public, answer a question without starting new work, and move a thread to the machine whose devices it needs.

## 0.19.1

### Patch Changes

- d89a024: Send agents back when they hand Lachie the merge of a verified pull request whose merge does not deploy, and say in `shipit` that such a merge needs no request in his own repositories.
  
  Spell Lachie's consultancy "Hellotimber" in `write-good`.

## 0.19.0

### Minor Changes

- 5a2e55c: Add the `seo` skill: a baseline every public site must pass, console signup for Google, Bing, Yandex, and IndexNow, a playbook for raising a new project's rankings, and a script that checks a live site and catches public pages missing from the sitemap. It takes over the search and AI-answer rules from `write-good`, which now points to them.

## 0.18.5

### Patch Changes

- 3933c6e: The dream's digest no longer counts automated turns as the human's: delegated-task and launched-thread completion notices, the Hindsight repository seeding prompt, and bare slash commands such as `/compact`. It keeps the human's request from scheduled-run quotation wrappers and Codex attachment wrappers. A new test runs in CI.

## 0.18.4

### Patch Changes

- a2a8577: Handoff briefs carry the human's real endpoint, take reserved decisions from the target repository instead of always reserving production, and word sensitive verification so safety review does not refuse it. Release honours a repository grant in delegated threads. Lachie mode corrects docs, instructions, and memory that contradict a later decision.

## 0.18.3

### Patch Changes

- b3603aa: The Stop hook now sends an agent back when the human's last message approved a production step and the reply stops at it anyway, for example on "blocked on you" or "who should press Run". Never-block-on-the-human says that approval naming production covers merge, release, deploy, and verification, and that a service with no API is reached through the human's signed-in browser rather than by asking them to sign in.

## 0.18.2

### Patch Changes

- 5463791: The Stop hook now sends an agent back when it ends with finished work left uncommitted, or held for the human's review before committing. Lachie mode spreads parallel T3 threads across every linked environment, and finish-the-migration drops redirects for routes nobody outside the project has used.

## 0.18.1

### Patch Changes

- cfae1f3: Put commands that may outlast the shell's time limit in a Herdr tab without waiting to be asked. `herdr-delegation` used to apply only when the human asked for Herdr, so agents ran long copies and log sweeps inline and hit the timeout.
- 8a6bc75: Release the default branch's latest commit, including work other threads merged after the request, and list those commits instead of asking before including them.

## 0.18.0

### Minor Changes

- 2cf04c0: `project-bootstrap` now builds each commit's image once. Staging CD builds, smoke-tests, and publishes it and records its digest in the staging job name. Production promotes that same digest by retagging it in GHCR, after checking for green main CI and a successful staging deploy of the commit. It never rebuilds. The build cache exports only final layers (`mode=min`). PR CI builds the image only for packaging changes. A check-only `pre-push` hook runs affected typechecks, script tests, and actionlint before a push. Agents in bootstrapped repositories now run Release without separate approval, and a bootstrap ends with production live.
  
  The `release` skill now accepts a repository's agent instructions that let agents release as authorization when the task calls for production.

## 0.17.1

### Patch Changes

- 95b4ee5: The Stop hook now sends an agent back when it ends by waiting for approval of reversible work, such as "If you approve, I'll make it on a new branch". Approving a pull request, payment, or charge still lets the turn end.

## 0.17.0

### Minor Changes

- cd526ce: Use Caramel-2 by default for local podcast rendering and retain Kokoro as an explicit fallback.

## 0.16.2

### Patch Changes

- 2ac1c60: The Stop hook now sends an agent back when its reply ends on a "Still to do", "Next steps" or "Suggested order" list with an item it could do itself. Items that deploy, publish, communicate outside the repository or need a credential may stay on the list.

## 0.16.1

### Patch Changes

- 9cd4237: The Stop hook now sends an agent back when it hands the human a credential step (a permission rule, a pasted token, "run it yourself") before checking the project vaults and earlier threads. Release says production deploys run in CI, and project-operations keeps CI-only tokens out of `fnox.toml`.

## 0.16.0

### Minor Changes

- 29b8f68: Ship a Stop hook for Claude Code and Codex that sends an agent back to work when its reply ends by offering reversible work ("Want me to open the PR?"). Offers to deploy, release, communicate outside the repository, or use a credential still end the turn. The dream and reflect now land hooks that ship in this package instead of leaving them for Lachie.

## 0.15.1

### Patch Changes

- 6e294ce: Agents delete the backups, exports, and probe data they created once the new state is verified, and take their own recommended option on reversible in-scope decisions instead of asking to confirm it.

## 0.15.0

### Minor Changes

- b796304: Add `dream`, an overnight pass that reads the threads Lachie started, lands recurring lessons as merged changes, cleans agent memory, and leaves a morning summary. Rework `reflect` to fix the instruction behind a mistake in the current thread right away, and `recall` to answer status from live repository state first.

## 0.14.0

### Minor Changes

- 6dc2cce: New skill: `write-good` is a rule set for the posts, articles, and marketing copy Lachie publishes. It writes from his material, marks what only he can supply as a `TODO`, and leaves a draft he hands over as he wrote it. Most rules show what to write and then the tell it replaces, and worked examples follow the rules. It carries its own voice, word, punctuation, and pattern rules, with references for search and AI-answer visibility. `lachie-mode` routes to it.

## 0.13.0

### Minor Changes

- 6aaf1fe: Changes from a review of two weeks of agent threads.
  
  - The model can load `shipit` and `working-session`. `shipit` loads when the human asks to ship, merge, or land work. It names each gate as a skill to load, waits on checks inside the turn, checks the default branch's run after the merge, and reports one line per gate.
  - `lachie-mode` gains a "Finish the work" section, gates written as load steps, and reporting rules. The agent merges a pull request it verified in Lachie's own repositories when the merge does not deploy. An instruction in the thread is the authorization for a deploy or release.
  - New skills: `release` runs a production release the human asked for and verifies it, `handoff` moves work to a new thread with one brief, `tidy` removes merged worktrees and settles threads, and `project-operations` makes `project-bootstrap`'s secrets and hosting knowledge loadable in an existing project.
  - `project-bootstrap` covers aligning an existing repository, lets an agent run a release the human asked for, stops merged pull requests from cancelling CI on `main`, and writes a "Finishing and reporting" section into each repository's `AGENTS.md`.
  - `reflect` reads named threads or a period of work as well as the active session, and takes over refreshing `lachie-mode` from `automate-me`.
  - `working-session` runs the dev server in a Herdr tab through `herdr-delegation`, because a background shell command stops at the harness's time limit.
  - `unslop` covers interface text. `swarm` requires the boss to read each code slice's diff before merging it. `recall` returns a work timeline when asked and searches another project when the human says the answer is there. `tdd` requires a reproduction before a fix.
  - Removed `automate-me` and `bro`, which no captured thread invoked.
  - The repository gains a local `release-lachie-skills` skill and a `rollout.sh` script that updates Claude Code, Codex, and OpenCode and compares each installed copy with `main`. The README's Codex update steps now include `codex plugin add`, because upgrading the marketplace leaves the installed plugin on its old version.

## 0.12.1

### Patch Changes

- d23f714: `project-bootstrap` resolves fnox secrets in every git worktree. Before, the token lived in a gitignored `fnox.local.toml` that only the bootstrapped checkout had. Now a `main_checkout` mise var finds the main checkout from any worktree, and `.config/mise.toml` exports `OP_SERVICE_ACCOUNT_TOKEN` from that checkout's `fnox.local.toml`. If that file is missing, mise keeps a token the caller already set. `bootstrap-fnox.sh` writes to the main checkout even when run from a worktree, and verifies through `mise x`.

## 0.12.0

### Minor Changes

- 5d09a9e: Add podcast to turn source material into a two-voice script and mastered audio rendered locally with Kokoro, with scripts for rendering, mastering, and a Whisper diff against the script.
- 1e2944b: project-bootstrap now takes a project live,. It settles every input and the plan in one round. Each project gets a `project-<project>` vault and an `agent-<project>` service account, whose token is stored age-encrypted per machine, and 1Password items use scriptable `<service>-<purpose>[-<environment>]` names. Staging and production run on Coolify behind a Cloudflare Tunnel with an origin certificate, with Litestream backups to B2. Production releases are date tags with communiqué notes, replacing Changesets. Bootstrap now also writes a verification skill. It folds in the fixes that run needed: nub's GitHub backend, `@repo/tsconfig` as a runtime dependency, SQLite WAL, a database-backed auth rate limit, curl for Coolify's health check, deploys started with `POST`, and CD change detection that covers every file reaching the image.
- 56bd150: Add a secrets step to project-bootstrap: a shared `Agent Automation` vault plus a per-project 1Password vault and service account, fnox reading the service-account token, and an agent-browser credential plugin and mise task for signing in to sites with no API.
- c11b1c8: Add interview-questions to build repo-grounded practice libraries with architect, PM, and CEO variants and handoff notes.

### Patch Changes

- 925dfba: The Claude plugin manifest and marketplace entry no longer pin `version`, so Claude Code versions the plugin by commit and `claude plugin update` picks up every change on `main` instead of waiting for a release.
- 8c5df62: `project-bootstrap` covers adopting a project whose 1Password service account predates the vault layout, hands the 1Password setup script to the human to run in their own Terminal, unsets the token fnox's shell hook exports before using the human's session, adds a `cloudflare-workers-deploy` token for Workers deploys, and installs hk hooks by hand instead of from `prepare`, because the hook lives in git config every worktree shares.

## 0.11.0

### Minor Changes

- dc32b2b: `working-session` runs on T3 Code instead of Herdr. The dev server runs as a background command, the human watches the app in a T3 Code preview tab, and workers and testers are `delegate_task` children that the foreman pauses and resumes through their threads.

## 0.10.1

### Patch Changes

- babc8ba: `principle-make-operations-idempotent` judges a leftover's staleness by evidence that holds wherever the previous run could have stopped, covers a claimed job as well as a lock, temporary file, or half-written record, and adds comparison by content as a second example. The 0.10.0 note for `correct` said it drops a weak test. The skill fixes or deletes it.

## 0.10.0

### Minor Changes

- 836db7a: Let the model load every skill `lachie-mode` routes to, including `lachie-mode`, `configure-models`, and the `no-comments` gate, and check skill routing, frontmatter, and local paths during package verification.

### Patch Changes

- 34cb960: `principle-make-operations-idempotent` requires a leftover lock, temporary file, or half-written record to be recognizable as stale wherever the previous run stopped. `correct` drops a test that still passes when the behavior breaks, or that fails when only the internals change.
- bf6bf61: Tighten skill bodies: cut duplicated instructions in `tdd`, `blast-radius`, `show-me-your-work`, and `teach`, point `automate-me` and `reflect` at the package source instead of installed copies, and stop `figure-it-out` and `configure-models` from blocking on reversible decisions.

## 0.9.0

### Minor Changes

- 30729b6: Add a Cursor and Grok Bot plugin manifest, and build the package with APM 0.33.0.
- 226b757: Add `correct` for repeated agent mistakes, `principle-explain-the-number` and `benchmark-checklist` for measured numbers, and architect checks for split ownership, duplicate paths, importable internals, and hand-synced lists. Verification launch now means a usable application, and `lachie-mode` labels every claim that lacks a measurement.

## 0.8.0

### Minor Changes

- 670475b: Port the project-bootstrap skill's templates and references to Effect 4: `Context.Service` instead of `Context.Tag`, `Layer.effect` for the scoped SQLite connection, `ConfigProvider.layer`, the capitalised `Config` constructors, and `Cause.findErrorOption`.
