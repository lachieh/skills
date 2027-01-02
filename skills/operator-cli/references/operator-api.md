# Operator API and CLI

A REST door for operators and automation, and a generic client for it.

- `server/operator-resource-api.ts` serves `/api/resources`.
  `GET /api/resources` answers without a token and publishes the contract:
  resources, operations, the scope each needs, and the resource identifier a
  device grant must name. Unsupported operations are listed with a reason.
- Every other request crosses three boundaries in order: token verification
  (signature, issuer, audience, expiry), strict Zod validation of path, query,
  and body before any storage read, then authorization (issued to the CLI
  client, carries the scopes, account holds a current grant).
- `server/operator-session.ts` projects a verified token into the session
  credential the application services already resolve, so no use case forks
  into a token-flavoured copy.
- Scopes: `cli:read`, `cli:write`, `cli:deploy`.
- `packages/cli` (`<scope>/cli`): `@oclif/core`, `effect`,
  `<scope>/device-grant`; dev `oclif`, `tsx`. Binary name `<cookie>`.
  Commands are verbs over a resource name: `get`, `list`, `create`, `patch`,
  `delete`, plus `auth login`, `auth logout`, and `config set-server`. The
  client sends documents uninterpreted; the server owns validation.
- Contexts per environment are stored at `.<cookie>/config.json` with mode
  `0600`, overridable by an environment variable.
- `packages/cli/turbo.json` extends the root and adds `oclif.manifest.json` to
  the `build` outputs. Add a root script
  `"cli": "nub --cwd packages/cli exec tsx bin/dev.js"`.
- Document the contract in `docs/operator-api.md` and the client in
  `docs/cli.md`.

Complete when an e2e spec logs the CLI in by device grant against the spawned
server and lists one resource.
