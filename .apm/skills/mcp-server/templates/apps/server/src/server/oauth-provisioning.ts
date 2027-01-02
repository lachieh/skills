import type { DatabaseClient } from '<scope>/db';
import { oauthClient, oauthClientResource, oauthResource } from '<scope>/db/schema';
// [module: Operator API and CLI]
import { cliOAuthClientId } from '<scope>/device-grant';
import { and, eq, ne } from 'drizzle-orm';

import { mcpResourceIdentifier, oauthScopes } from './oauth-identifiers';

// [module: Operator API and CLI]
export const cliOAuthScopes = ['openid', 'offline_access', 'cli:read', 'cli:write', 'cli:deploy'];

// [module: MCP door]
export const mcpRegistrationScopes = ['openid', 'offline_access', 'mcp', 'mcp:write'];

export function ensureMcpOAuthProvisioning(database: DatabaseClient, origin: string): void {
  const resourceIdentifier = mcpResourceIdentifier(origin);
  const at = new Date();

  // [module: Operator API and CLI]
  // The deployment origin is part of the resource identifier, so a moved
  // origin leaves a stale link behind; drop it before the identifier changes.
  database
    .delete(oauthClientResource)
    .where(
      and(
        eq(oauthClientResource.clientId, cliOAuthClientId),
        ne(oauthClientResource.resourceId, resourceIdentifier),
      ),
    )
    .run();

  database
    .insert(oauthResource)
    .values({
      id: crypto.randomUUID(),
      identifier: resourceIdentifier,
      name: 'MCP',
      allowedScopes: oauthScopes,
      disabled: false,
      createdAt: at,
      updatedAt: at,
    })
    .onConflictDoUpdate({
      target: oauthResource.identifier,
      set: {
        name: 'MCP',
        allowedScopes: oauthScopes,
        disabled: false,
        updatedAt: at,
      },
    })
    .run();

  // [module: Operator API and CLI]
  const cliClient = {
    name: '<Project> operator CLI',
    tokenEndpointAuthMethod: 'none',
    grantTypes: ['urn:ietf:params:oauth:grant-type:device_code', 'refresh_token'],
    responseTypes: [],
    redirectUris: [],
    scopes: [...cliOAuthScopes],
    skipConsent: true,
    disabled: false,
  };

  database
    .insert(oauthClient)
    .values({
      id: cliOAuthClientId,
      clientId: cliOAuthClientId,
      ...cliClient,
      createdAt: at,
      updatedAt: at,
    })
    .onConflictDoUpdate({
      target: oauthClient.clientId,
      set: {
        ...cliClient,
        updatedAt: at,
      },
    })
    .run();

  database
    .insert(oauthClientResource)
    .values({
      id: `link_${cliOAuthClientId}`,
      clientId: cliOAuthClientId,
      resourceId: resourceIdentifier,
      createdAt: at,
    })
    .onConflictDoNothing()
    .run();
}
