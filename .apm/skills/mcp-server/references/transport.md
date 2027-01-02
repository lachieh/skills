# MCP door

A Streamable HTTP MCP server at `/mcp`, acting as an OAuth resource server.

- `packages/mcp` (`<scope>/mcp`, `templates/packages/mcp/`): depends on
  `@modelcontextprotocol/server` and `@better-auth/mcp`; dev `jose` and `zod`.
- `createMcpFetchHandler({ serverName, serverVersion, allowedHosts, allowedOrigins, issuer, resource, jwksUrl, tools, responseMode: 'json' })`
  returns `(request: Request) => Promise<Response>`. It validates `Host` and
  `Origin`, verifies the bearer JWT against JWKS for issuer, audience, and
  expiry, and builds one server instance per request with the verified caller
  in `context.authInfo`.
- Scopes: `mcp` to connect, `mcp:write` for tools registered with
  `registerWriteTool`. A missing scope gets an RFC 6750 `insufficient_scope`
  challenge so a client can step up.
- Tools are supplied by registrars in `server/mcp-tools.ts`, exporting
  `createMcpTools(run)`. A tool handler calls the same application use case as
  the matching page, resolving its services inside the handler rather than at
  registration.
- `server/mcp.ts` (`templates/apps/server/src/server/mcp.ts`, with
  `mcp-server-card.ts`) wires configuration (`MCP_ALLOWED_HOSTS`,
  `MCP_ALLOWED_ORIGINS`, defaulting to localhost plus the deployment hostname)
  and serves a server card at `/.well-known/mcp/server-card.json`.
- The gateway also routes `/.well-known/oauth-protected-resource` (RFC 9728) to
  Better Auth so clients discover the authorization server.
- `<scope>/mcp/testing` exports a token harness that mints signed tokens against
  a local JWKS for transport tests.

Complete when a test calls a read tool with a harness token, a token without
`mcp:write` is refused on a write tool, and an unauthenticated request gets a
`401` with a `WWW-Authenticate` challenge.

Also run the [OAuth integration test](oauth.md#completion) through
`tools/list`. Verify the challenge's resource metadata URL resolves through
the gateway and points to the same issuer used for token verification.
