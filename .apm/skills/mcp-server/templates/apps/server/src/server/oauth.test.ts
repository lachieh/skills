import { createHash, randomBytes } from 'node:crypto';
import { once } from 'node:events';
import { createServer } from 'node:http';

import { cliOAuthClientId } from '<scope>/device-grant';
import { createMcpFetchHandler } from '<scope>/mcp';
import { toNodeHandler } from 'better-auth/node';
import { decodeJwt } from 'jose';
import { expect, it, type TestContext } from 'vitest';

import { openMigratedDatabase } from '../testing/migrated-database';
import { authorizationRequest } from '../features/oauth/authorization';
import { createBetterAuth } from './auth';

const callbacks = [
  ['https://unrelated.example:9443/oauth/finish', 'https://unrelated.example:9443/oauth/finish'],
  ['http://localhost:8787/callback', 'http://localhost:49152/callback'],
  ['http://127.0.0.1:9000/callback', 'http://127.0.0.1:49153/callback'],
  ['http://[::1]:8787/callback', 'http://[::1]:49154/callback'],
  ['org.example.app:/oauth/callback', 'org.example.app:/oauth/callback'],
  ['myapp://auth/oauth/callback', 'myapp://auth/oauth/callback'],
  ['https://localhost:8443/callback', 'https://localhost:8443/callback'],
] as const;

const registration = {
  client_name: 'Remote client',
  token_endpoint_auth_method: 'none',
  redirect_uris: ['https://client.example/callback'],
  grant_types: ['authorization_code', 'refresh_token'],
  response_types: ['code'],
};

function json(body: unknown) {
  return {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify(body),
  };
}

it.for(callbacks)('authorizes %s at %s and lists tools after refresh', runAuthorization);

async function runAuthorization(
  [registeredUri, redirectUri]: (typeof callbacks)[number],
  { onTestFinished }: TestContext,
) {
  const { database, close } = openMigratedDatabase();
  const server = createServer();
  onTestFinished(() => {
    server.close();
    close();
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Missing TCP address');
  const origin = 'http://127.0.0.1:' + address.port;
  const resource = origin + '/mcp';
  const secret = randomBytes(32).toString('hex');
  const start = () => createBetterAuth({ database, baseURL: origin, secret });
  let auth = start();
  server.on('request', (req, res) => toNodeHandler(auth)(req, res));

  async function request(url: string, options: RequestInit = {}) {
    const headers = new Headers(options.headers);
    headers.set('origin', origin);
    headers.set('x-real-ip', '192.0.2.1');
    return auth.handler(new Request(new URL(url, origin), { ...options, headers }));
  }
  async function read(response: Response) {
    const data = await response.json();
    expect(response.ok, JSON.stringify(data)).toBe(true);
    return data;
  }
  const metadata = await read(await request('/.well-known/oauth-authorization-server/api/auth'));
  expect(metadata).toMatchObject({
    issuer: origin + '/api/auth',
    authorization_endpoint: origin + '/api/auth/oauth2/authorize',
    registration_endpoint: origin + '/api/auth/oauth2/register',
    response_types_supported: ['code'],
    code_challenge_methods_supported: ['S256'],
  });
  expect(await read(await request('/.well-known/oauth-protected-resource/mcp'))).toMatchObject({
    resource,
    authorization_servers: [metadata.issuer],
  });
  const registered = await request(
    metadata.registration_endpoint,
    json({ ...registration, redirect_uris: [registeredUri] }),
  );
  expect(registered.status).toBe(201);
  const client = await read(registered);
  expect(client.redirect_uris).toEqual([registeredUri]);
  expect(client.client_secret).toBeUndefined();
  expect(client.scope.split(' ')).not.toContain('cli:read');
  auth = start();
  const credentials = { email: 'member@example.com', password: randomBytes(20).toString('hex') };
  await read(await request('/api/auth/sign-up/email', json({ ...credentials, name: 'Member' })));
  const verifier = randomBytes(32).toString('base64url');
  const query = new URLSearchParams({
    client_id: client.client_id,
    redirect_uri: redirectUri,
    resource,
    response_type: 'code',
    scope: 'mcp offline_access',
    state: 'return-to-client',
    code_challenge_method: 'S256',
    code_challenge: createHash('sha256').update(verifier).digest('base64url'),
  });
  const mismatch = new URLSearchParams(query);
  const other = new URL(redirectUri);
  if (other.protocol === 'https:') other.port = '7000';
  else other.pathname = '/different';
  mismatch.set('redirect_uri', other.href);
  const rejected = await request(metadata.authorization_endpoint + '?' + mismatch, {
    headers: { accept: 'text/html' },
  });
  const failure = new URL(rejected.headers.get('location') ?? '', origin);
  expect(failure.origin).toBe(origin);
  expect(failure.searchParams.has('error')).toBe(true);
  expect(failure.searchParams.has('code')).toBe(false);

  const missingPkce = new URLSearchParams(query);
  missingPkce.delete('code_challenge');
  missingPkce.delete('code_challenge_method');
  const refused = await request(metadata.authorization_endpoint + '?' + missingPkce, {
    headers: { accept: 'text/html' },
  });
  expect(new URL(refused.headers.get('location') ?? '', origin).searchParams.has('error')).toBe(
    true,
  );
  const authorize = await request(metadata.authorization_endpoint + '?' + query, {
    headers: { accept: 'text/html' },
  });
  const login = new URL(authorize.headers.get('location') ?? '', origin);
  expect(login.pathname).toBe('/oauth/login');
  const loginRequest = authorizationRequest(credentials, login.href);
  loginRequest.headers.set('origin', origin);
  const signedIn = await auth.handler(loginRequest);
  const cookie = signedIn.headers
    .getSetCookie()
    .map((item) => item.split(';')[0])
    .join('; ');
  const consent = new URL((await read(signedIn)).url, origin);
  expect(consent.pathname).toBe('/oauth/consent');
  expect(consent.searchParams.get('client_id')).toBe(client.client_id);
  expect(consent.searchParams.get('redirect_uri')).toBe(redirectUri);
  const approve = authorizationRequest({ accept: true }, consent.href);
  approve.headers.set('origin', origin);
  approve.headers.set('cookie', cookie);
  const approved = await read(await auth.handler(approve));
  const callback = new URL(approved.url);
  expect(callback.href.split('?')[0]).toBe(redirectUri);
  expect(callback.searchParams.get('state')).toBe('return-to-client');
  const code = callback.searchParams.get('code');
  if (!code) throw new Error('Missing authorization code');
  function token(params: Record<string, string>) {
    return request(metadata.token_endpoint, {
      method: 'POST',
      body: new URLSearchParams({ client_id: client.client_id, resource, ...params }),
    });
  }
  const initial = await read(
    await token({
      grant_type: 'authorization_code',
      code,
      redirect_uri: redirectUri,
      code_verifier: verifier,
    }),
  );
  expect(decodeJwt(initial.access_token).aud).toBe(resource);
  auth = start();
  async function authorizeAgain(scope: string) {
    const params = new URLSearchParams(query);
    params.set('scope', scope);
    const response = await request(metadata.authorization_endpoint + '?' + params, {
      headers: { cookie, accept: 'text/html' },
    });
    return new URL(response.headers.get('location') ?? '', origin);
  }
  const repeat = await authorizeAgain('mcp offline_access');
  expect(repeat.href.split('?')[0]).toBe(redirectUri);
  expect(repeat.searchParams.has('code')).toBe(true);
  const expanded = await authorizeAgain('mcp mcp:write offline_access');
  expect(expanded.pathname).toBe('/oauth/consent');
  const deny = authorizationRequest({ accept: false }, expanded.href);
  deny.headers.set('origin', origin);
  deny.headers.set('cookie', cookie);
  const denied = new URL((await read(await auth.handler(deny))).url);
  expect(denied.searchParams.get('error')).toBe('access_denied');
  expect(denied.searchParams.has('code')).toBe(false);

  const refreshed = await read(
    await token({ grant_type: 'refresh_token', refresh_token: initial.refresh_token }),
  );
  const mcp = createMcpFetchHandler({
    serverName: 'test',
    serverVersion: '1',
    resource,
    issuer: metadata.issuer,
    jwksUrl: metadata.jwks_uri,
    allowedHosts: ['127.0.0.1'],
    allowedOrigins: ['127.0.0.1'],
    responseMode: 'json',
    tools: [
      ({ server }) =>
        server.registerTool('status', { description: 'Read status' }, () => ({ content: [] })),
    ],
  });
  const list = json({ jsonrpc: '2.0', id: 1, method: 'tools/list', params: {} });
  const response = await mcp(
    new Request(resource, {
      ...list,
      headers: {
        ...list.headers,
        host: address.address + ':' + address.port,
        accept: 'application/json, text/event-stream',
        authorization: 'Bearer ' + refreshed.access_token,
      },
    }),
  );
  expect(response.status).toBe(200);
  const result = response.headers.get('content-type')?.includes('text/event-stream')
    ? JSON.parse(
        (await response.text())
          .split('\n')
          .find((line) => line.startsWith('data:'))
          ?.slice(5) ?? '',
      )
    : await response.json();
  expect(result.result.tools).toMatchObject([{ name: 'status' }]);
}

it('shares the registration budget across auth instances and rejects private clients', async ({
  onTestFinished,
}) => {
  const { database, close } = openMigratedDatabase();
  onTestFinished(close);
  const origin = 'http://localhost:3000';
  const secret = randomBytes(32).toString('hex');
  async function register(metadata: typeof registration) {
    const auth = createBetterAuth({ database, baseURL: origin, secret });
    const options = json(metadata);
    const response = await auth.handler(
      new Request(origin + '/api/auth/oauth2/register', {
        ...options,
        headers: { ...options.headers, 'x-real-ip': '192.0.2.5' },
      }),
    );
    return response.status;
  }
  expect(
    await register({ ...registration, token_endpoint_auth_method: 'client_secret_basic' }),
  ).toBe(400);
  expect(
    await register({ ...registration, redirect_uris: ['http://client.example/callback'] }),
  ).toBe(400);
  for (let i = 0; i < 3; i++) expect(await register(registration)).toBe(201);
  expect(await register(registration)).toBe(429);
});

it('keeps device authorization for the first-party CLI', async ({ onTestFinished }) => {
  const { database, close } = openMigratedDatabase();
  onTestFinished(close);
  const origin = 'http://localhost:3000';
  const auth = createBetterAuth({
    database,
    baseURL: origin,
    secret: randomBytes(32).toString('hex'),
  });
  const resource = origin + '/mcp';
  function post(path: string, body: unknown, cookie = '') {
    const options = json(body);
    return auth.handler(
      new Request(origin + '/api/auth' + path, {
        ...options,
        headers: { ...options.headers, origin, cookie, 'x-real-ip': '192.0.2.6' },
      }),
    );
  }
  const signedIn = await post('/sign-up/email', {
    email: 'operator@example.com',
    name: 'Operator',
    password: randomBytes(20).toString('hex'),
  });
  const cookie = signedIn.headers
    .getSetCookie()
    .map((item) => item.split(';')[0])
    .join('; ');
  const code = await post('/device/code', {
    client_id: cliOAuthClientId,
    resource,
    scope: 'cli:read offline_access',
  });
  expect(code.status).toBe(200);
  const device = await code.json();
  const review = await auth.handler(
    new Request(origin + '/api/auth/device?user_code=' + encodeURIComponent(device.user_code), {
      headers: { cookie },
    }),
  );
  expect(review.status).toBe(200);
  expect((await post('/device/approve', { userCode: device.user_code }, cookie)).status).toBe(200);
  const response = await auth.handler(
    new Request(origin + '/api/auth/oauth2/token', {
      method: 'POST',
      body: new URLSearchParams({
        grant_type: 'urn:ietf:params:oauth:grant-type:device_code',
        client_id: cliOAuthClientId,
        device_code: device.device_code,
        resource,
      }),
    }),
  );
  expect(response.status).toBe(200);
  expect(decodeJwt((await response.json()).access_token).aud).toBe(resource);
});
