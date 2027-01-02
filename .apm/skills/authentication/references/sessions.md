# Auth

Use `forms-and-data` (`../../forms-and-data/SKILL.md`) for login and signup.

Better Auth with the Drizzle adapter. The application is its own identity
provider.

- Dependencies: `better-auth` in `apps/server` and `packages/db`.
- Tables: generate the Better Auth schema into `packages/db/src/schema/auth.ts`
  and pass each table to `drizzleAdapter(database, { provider: 'sqlite', schema })`.
- `server/auth-identifiers.ts`
  (`templates/apps/server/src/server/auth-identifiers.ts`): a leaf module with
  no Better Auth import. It resolves the origin (`APP_URL`, then `BETTER_AUTH_URL`, then
  `http://localhost:3000`), the issuer (`<origin>/api/auth`), and the JWKS URL.
  Every other module names these through it, which avoids an import cycle
  through the auth instance.
- `server/auth.ts` (`templates/apps/server/src/server/auth.ts`):
  `createBetterAuth({ database, baseURL, secret, environment, rateLimit })`.
  For sessions alone remove every marked OAuth line, including the import, schema spread, hook and plugins. Settings to keep:
  - `advanced.cookiePrefix: '<cookie>'`.
  - `advanced.ipAddress.ipAddressHeaders`: `cf-connecting-ip`, `x-real-ip`,
    `x-forwarded-for`, the same list the gateway strips or sets.
  - `rateLimit: { enabled: rateLimit, storage: 'database' }`, on in every
    environment. Better Auth defaults it to production only.
    `RATE_LIMIT_ENABLED=false` exists for the browser suite alone. The
    counters need a `rate_limit` table (`id`, unique `key`, `count`,
    `last_request`) in `packages/db/src/schema/auth.ts`. The memory store is
    per module copy, so the gateway and the site bundle would each keep a
    separate budget.
  - Site forms that sign in or sign up submit to Better Auth's HTTP router
    (`auth.handler` with a `Request` built from the incoming cookie,
    user-agent, and client-address headers), never to `auth.api`. Only the
    router runs the rate limiter and the origin check, so a form calling
    `auth.api` is an unthrottled password oracle. Map a 429 to "Too many
    attempts. Try again shortly." and forward the response's `Set-Cookie`s.
  - Throw when `NODE_ENV` is `production` and the secret is absent.
- The template enables `emailAndPassword` with the `username` plugin. Swap in
  the sign-in methods the project needs.
- `server/request-session.ts`: the one place server functions read the session
  from the request and write `Set-Cookie` back through TanStack Start
  (`setCookie` from `@tanstack/react-start/server`).
- `server/auth-edge.ts`: `getBetterAuthRequestHandler(run)` resolves the auth
  instance from the runtime and returns `auth.handler`; the gateway routes
  `/api/auth/*` to it.
- The auth instance is built once per runtime owner through
  `runtime/owner-resources.ts` and served at `/api/auth/*` by the gateway.
- Authorization is separate from authentication: an application-layer guard
  judges a grant for the signed-in account and records the decision. Browser
  pages, the operator API, and MCP tools all pass through that one guard.

Complete when a Vitest test signs in against a migrated in-memory database and
`GET /api/auth/ok` answers from the built server.
