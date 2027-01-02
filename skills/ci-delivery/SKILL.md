---
name: ci-delivery
description: Add or update GitHub Actions checks, container builds, smoke tests, staging deployments, production promotion and rollback workflows.
---

# CI and delivery

Compare existing checks, protected environments, image registry and release conventions. Preserve required check names and environment gates. Merge only the requested stages. For infrastructure prerequisites see `project-operations` (`../project-operations/SKILL.md`).

Read [`references/ci-and-delivery.md`](references/ci-and-delivery.md). Copy
`templates/.github/`, `templates/Dockerfile`, `templates/deploy/`,
`templates/scripts/`, and `templates/communique.toml`, then trim the steps and `[module: …]` blocks of
unselected modules. Replace `<product-summary>` in `communique.toml` with two
or three sentences on what the product does and who uses it.

Complete when `nub run lint` passes actionlint, the image builds locally,
`.github/scripts/smoke-image.sh <image>` passes against it including the
in-container health probe, `next-release-tag.sh` gives the expected tags for a
first release, a same-day second release, and an already-released commit,
the copied `templates/scripts/release-image.test.ts` passes, `hk run pre-push` passes, and a
communiqué dry run against a local, unpushed tag produces notes.
