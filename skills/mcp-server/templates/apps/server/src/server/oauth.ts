import { mcp } from '@better-auth/mcp';
// [module: Operator API and CLI]
import { oauthDeviceAuthorization } from '@better-auth/oauth-provider';
import type { DatabaseClient } from '<scope>/db';
import {
  // [module: Operator API and CLI]
  deviceCode,
  jwks,
  oauthAccessToken,
  oauthClient,
  oauthClientAssertion,
  oauthClientResource,
  oauthConsent,
  oauthRefreshToken,
  oauthResource,
} from '<scope>/db/schema';
import { APIError, createAuthMiddleware } from 'better-auth/api';
import { jwt } from 'better-auth/plugins';

import { mcpResourceIdentifier, oauthScopes } from './oauth-identifiers';
import { ensureMcpOAuthProvisioning, mcpRegistrationScopes } from './oauth-provisioning';

export const oauthSchema = {
  // [module: Operator API and CLI]
  deviceCode,
  jwks,
  oauthAccessToken,
  oauthClient,
  oauthClientAssertion,
  oauthClientResource,
  oauthConsent,
  oauthRefreshToken,
  oauthResource,
};

// [module: MCP door]
export const registrationPolicy = createAuthMiddleware(async ({ path, body }) => {
  if (path !== '/oauth2/register') return;
  const grants: unknown = body?.grant_types;
  if (
    body?.token_endpoint_auth_method !== 'none' ||
    (grants !== undefined &&
      (!Array.isArray(grants) ||
        !grants.includes('authorization_code') ||
        grants.some((grant) => grant !== 'authorization_code' && grant !== 'refresh_token')))
  ) {
    throw new APIError('BAD_REQUEST', { error: 'invalid_client_metadata' });
  }
});

export function oauthPlugins(database: DatabaseClient, origin: string) {
  ensureMcpOAuthProvisioning(database, origin);
  return [
    jwt(),
    // [module: Operator API and CLI]
    oauthDeviceAuthorization(),
    mcp({
      loginPage: '/oauth/login',
      consentPage: '/oauth/consent',
      resource: mcpResourceIdentifier(origin),
      scopes: oauthScopes,
      // [module: MCP door]
      advertisedMetadata: { scopes_supported: mcpRegistrationScopes },
      grantTypes: ['authorization_code', 'refresh_token'],
      // [module: MCP door]
      allowDynamicClientRegistration: true,
      allowUnauthenticatedClientRegistration: true,
      clientRegistrationDefaultApplicationType: 'infer',
      allowPublicHttpsLoopback: true,
      clientRegistrationRequirePKCE: true,
      clientRegistrationDefaultScopes: ['mcp', 'offline_access'],
      clientRegistrationAllowedScopes: mcpRegistrationScopes,
      rateLimit: { register: { window: 60, max: 5 } },
    }),
  ] as const;
}
