import { z } from 'zod';

export const credentials = z.object({ email: z.email(), password: z.string().min(1) });
export const decision = z.object({ accept: z.boolean() });

export function authorizationRequest(
  input: z.infer<typeof credentials> | z.infer<typeof decision>,
  query: string,
) {
  const endpoint = 'accept' in input ? '/oauth2/consent' : '/sign-in/email';
  return new Request(new URL('/api/auth' + endpoint, query), {
    method: 'POST',
    headers: { 'content-type': 'application/json', accept: 'application/json' },
    body: JSON.stringify({ ...input, oauth_query: new URL(query).search.slice(1) }),
  });
}

export async function continueAuthorization(input: Parameters<typeof authorizationRequest>[0]) {
  const response = await fetch(authorizationRequest(input, window.location.href));
  if (response.status === 429) throw new Error('Too many attempts. Try again shortly.');
  const result = z.object({ url: z.string().min(1) }).safeParse(await response.json());
  if (!response.ok || !result.success) throw new Error('Unable to continue. Try again.');
  window.location.assign(result.data.url);
}
