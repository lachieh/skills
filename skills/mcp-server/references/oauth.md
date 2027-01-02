# OAuth authorization server

Use Better Auth, `@better-auth/oauth-provider` and `@better-auth/mcp` at
matching versions (tested with 1.7.32). The MCP plugin includes the OAuth
provider. Use one issuer at `<origin>/api/auth` and one resource at
`<origin>/mcp`. All paths below are relative to the app's public origin.

## Wire the provider

1. Copy `templates/apps/server/src/server/oauth*.ts`. In the
   session factory in `../../authentication/templates/apps/server/src/server/auth.ts`
   keep the OAuth import, schema spread, registration hook and plugins. Merge
   with existing hooks. Set the public origin explicitly, trust only headers
   set by the proxy and share the same secret and database across instances.
2. Generate the Drizzle schema from the complete plugin set before running
   provisioning. For schema generation use a config with the same plugins
   and no startup writes. Migrate the session, verification, rate limit,
   JWKS, device code, client, resource, client-resource, consent, assertion,
   access and refresh token tables. Preserve existing rows and signing keys.
   The provider stores registrations and grants through the adapter.
   Provision only the resource and first-party CLI at startup. Retire any
   previous managed MCP device client after migrating its callers.
3. Route `/api/auth/*`, `/.well-known/oauth-authorization-server/api/auth`,
   `/.well-known/oauth-protected-resource` and
   `/.well-known/oauth-protected-resource/mcp` to the same auth handler.
   Keep the issuer path in RFC 8414 discovery. Serve both RFC 9728 URLs
   without cookies. Check them through the deployed reverse proxy.
4. Copy `templates/apps/server/src/features/oauth/` and
   `templates/apps/server/src/routes/` into the TanStack Start app. Use
   `forms-and-data` (`../../forms-and-data/SKILL.md`) and its QueryClient.
   Serve the login and consent routes outside signed-in page redirects.
   Preserve the provider's entire signed query through both steps. Set
   `Cache-Control: no-store`, `Referrer-Policy: no-referrer` and CSP
   `frame-ancestors 'none'` on these pages. Exclude them from analytics,
   query persistence, logs and public indexing. Show the requesting client,
   redirect, resource and scopes. Require consent on first use and scope expansion. Reuse a saved grant
   only for the same user, client, resource and covered scopes.

## Remote MCP clients

Default to RFC 7591 registration at `/api/auth/oauth2/register` with public
authentication method `none`, exact registered redirect URIs, authorization
code, S256 PKCE and refresh. The database limiter allows five registration
attempts per address per minute. Keep it enabled outside isolated tests.
Registration grants no operator privileges. Default to read and offline
access. Request `mcp:write` explicitly for mutations.

Send the RFC 8707 resource on authorization, token exchange and refresh.
Request `offline_access` to obtain a refresh token. Verify access JWTs against
the issuer's JWKS and require the exact resource audience. Keep the account
authorization guard in each application operation.

## First-party CLI

Copy `templates/packages/device-grant/` as `<scope>/device-grant` with Effect.
Use its managed identifier for RFC 8628. On the signed-in `/device` page,
claim the code via `GET /api/auth/device?user_code=…`, show the request and
post the user's choice to `/api/auth/device/approve` or `/api/auth/device/deny`.
Poll `/api/auth/oauth2/token`. The separate `/device/token` endpoint issues
a session token without the required audience.

For an MCP-only build omit the CLI package, device plugin, device table,
CLI imports, scopes, provisioning, device test and route. For CLI-only omit
the public registration options, hook, browser authorization routes and MCP
tests. Keep the shared issuer and configured resource.

## Completion

Run `templates/apps/server/src/server/oauth.test.ts` against migrated SQLite
with Vitest and `jose`. Require discovery to return an authorization endpoint,
registration endpoint, `response_types_supported: ["code"]` and
`code_challenge_methods_supported: ["S256"]`. Register, authorize, sign in,
consent, exchange the code, rebuild the provider, refresh and list tools
using the refreshed JWT. Confirm registration throttles across instances
and the CLI still obtains a resource-bound JWT. In a browser exercise
Allow and Deny, verify the page security headers and state at the registered callback and confirm denial
returns no code.
