---
name: mcp-server
description: Add or repair a remote Streamable HTTP MCP server, OAuth discovery, dynamic client registration, PKCE login and consent, or resource-bound JWTs for MCP and CLI clients.
---

# MCP server

Map the public origin, reverse proxy, auth router, database and existing tools. Reuse the session provider or set up `authentication` (`../authentication/SKILL.md`). Preserve registered clients and grants during upgrades.

1. Follow [OAuth](references/oauth.md). Accept public clients across vendors, including native and loopback callbacks. Migrate the database and verify discovery through the public gateway.
2. Follow [transport](references/transport.md) for the MCP door. Register application tools and exercise the complete authorization flow. For an operator-only project, keep just the authorization server and CLI device flow, omit public DCR and the MCP transport, and test device approval.
3. Run both references' completion checks for the selected features. Keep browser tools in `webmcp` (`../webmcp/SKILL.md`).
