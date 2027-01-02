# OAuth authorization server

Use Better Auth, `@better-auth/oauth-provider` and `@better-auth/mcp` at
matching versions. For 1.7.32 apply the [registration patch](#better-auth-1732) before installation. The MCP plugin includes the OAuth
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

RFC 7591 registration at `/api/auth/oauth2/register` **MUST accept any public
client** using `token_endpoint_auth_method: "none"` and valid metadata.
Accept all of these redirect URI forms without prior vendor registration.

- Any absolute HTTPS callback, including arbitrary domains and ports.
- HTTP on exactly `localhost`, `127.0.0.1` or `[::1]` on any port, including
  `http://localhost:8787/callback`. Reject HTTP elsewhere.
- Native private-use schemes such as `org.example.app:/oauth/callback` and
  `myapp://auth/oauth/callback`.

Keep `clientRegistrationDefaultApplicationType: 'infer'` so clients that omit
`application_type` can register native callbacks. Reject credentials,
fragments and reserved schemes. At authorization require an exact registered
URI. The only exception is the port of an HTTP loopback callback (RFC 8252
§7.3). The host, path and query must still match. At code exchange require
the exact URI used at authorization, including the chosen port.

**Common mistake: vendor-specific redirect allowlist.** Filtering callbacks
by a known provider's domains or paths locks out other clients. Never add a
vendor allowlist or a blanket redirect approval hook. Keep S256 PKCE, show
the client and actual redirect on the consent page, and retain the provider's
registered URI comparison.

The database limiter allows five registration
attempts per address per minute. Keep it enabled outside isolated tests.
Registration grants no operator privileges. Default to read and offline
access. Request `mcp:write` explicitly for mutations.

Send the RFC 8707 resource on authorization, token exchange and refresh.
Request `offline_access` to obtain a refresh token. Verify access JWTs against
the issuer's JWKS and require the exact resource audience. Keep the account
authorization guard in each application operation.

### Better Auth 1.7.32

The stock provider rejects HTTPS loopback at registration even with
`infer`. Pin `better-auth`, `@better-auth/mcp` and `@better-auth/oauth-provider`
to `1.7.32`. Copy `templates/patches/` to the workspace root. Merge this
entry into the root `package.json` for Nub and commit the patch and updated
lockfile after `nub install`.

```json
{
  "pnpm": {
    "patchedDependencies": {
      "@better-auth/oauth-provider@1.7.32": "patches/@better-auth+oauth-provider@1.7.32.patch"
    }
  }
}
```

The patch adds `allowPublicHttpsLoopback` for dynamic public registration
only. It leaves authorization and token matching unchanged. On an existing
repo use its package manager's patch mechanism. When upgrading, rerun the
callback tests against the new provider. Remove the patch and option once
all cases pass without them.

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
using the refreshed JWT. Run that flow for arbitrary HTTPS, HTTPS loopback,
all three HTTP loopback hosts with changed ports, and native schemes. Verify
that changing a path or HTTPS port fails and non-loopback HTTP cannot
register. Confirm registration throttles across instances
and the CLI still obtains a resource-bound JWT. In a browser exercise
Allow and Deny, verify the page security headers and state at the registered callback and confirm denial
returns no code.
