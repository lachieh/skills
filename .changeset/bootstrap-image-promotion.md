---
"lachie-skills": minor
---

`project-bootstrap` now builds each commit's image once. Staging CD builds, smoke-tests, and publishes it and records its digest in the staging job name. Production promotes that same digest by retagging it in GHCR, after checking for green main CI and a successful staging deploy of the commit. It never rebuilds. The build cache exports only final layers (`mode=min`). PR CI builds the image only for packaging changes. A check-only `pre-push` hook runs affected typechecks, script tests, and actionlint before a push. Agents in bootstrapped repositories now run Release without separate approval, and a bootstrap ends with production live.

The `release` skill now accepts a repository's agent instructions that let agents release as authorization when the task calls for production.
