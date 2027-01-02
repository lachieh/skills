const betterAuthBasePath = '/api/auth';

export type AuthEnvironment = {
  readonly APP_URL?: string;
  readonly BETTER_AUTH_URL?: string;
  readonly BETTER_AUTH_SECRET?: string;
  readonly NODE_ENV?: string;
};

/**
 * The origin Better Auth is anchored to: an explicit base URL, the APP_URL
 * environment variable (the deployment convention), the BETTER_AUTH_URL
 * alias, or the development default. Shared by the auth instance and the MCP
 * resource server so both derive the same issuer, JWKS, and
 * protected-resource identifiers.
 */
export function resolveBetterAuthOrigin(
  explicitBaseURL?: string,
  environment: AuthEnvironment = {},
): string {
  const origin =
    explicitBaseURL ??
    environment.APP_URL ??
    environment.BETTER_AUTH_URL ??
    'http://localhost:3000';
  return origin.replace(/\/+$/, '');
}

/** The token issuer Better Auth's jwt plugin stamps into access tokens. */
export function betterAuthIssuerURL(origin = resolveBetterAuthOrigin()): string {
  return `${origin}${betterAuthBasePath}`;
}

/** The JWKS URL the MCP transport verifies access tokens against. */
export function betterAuthJwksURL(origin = resolveBetterAuthOrigin()): string {
  return `${betterAuthIssuerURL(origin)}/jwks`;
}
