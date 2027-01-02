export const mcpResourcePath = '/mcp';

export const oauthScopes = [
  'openid',
  'profile',
  'email',
  'offline_access',
  'mcp',
  'mcp:write',
  // [module: Operator API and CLI]
  'cli:read',
  'cli:write',
  'cli:deploy',
];

export function mcpResourceIdentifier(origin: string): string {
  return new URL(mcpResourcePath, origin).toString();
}
