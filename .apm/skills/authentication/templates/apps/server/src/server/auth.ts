import type { DatabaseClient } from '<scope>/db';
import {
  account,
  rateLimit as rateLimitTable,
  session,
  user,
  verification,
} from '<scope>/db/schema';
import { betterAuth } from 'better-auth';
import { drizzleAdapter } from 'better-auth/adapters/drizzle';
import { username } from 'better-auth/plugins';

import {
  resolveBetterAuthOrigin,
  type AuthEnvironment,
} from './auth-identifiers';
// [module: OAuth authorization server]
import { oauthPlugins, oauthSchema, registrationPolicy } from './oauth';

export const betterAuthLoginPage = '/sign-in';

// The headers Better Auth's rate limiter reads the client address from, in
// priority order. The deployment's reverse proxy must set at least one of
// them; without a trustworthy client address Better Auth falls back to a single
// shared per-path bucket, which throttles every caller together. See
// request-session.ts, which forwards exactly these from the browser request.
export const authClientIpHeaderNames = [
  'cf-connecting-ip',
  'x-real-ip',
  'x-forwarded-for',
] as const;

export type BetterAuthOptionsInput = {
  database: DatabaseClient;
  baseURL?: string;
  secret?: string;
  environment?: AuthEnvironment;
  rateLimit?: boolean;
};

export function createBetterAuth({
  database,
  baseURL,
  secret,
  environment = {},
  rateLimit = true,
}: BetterAuthOptionsInput) {
  const resolvedBaseURL = resolveBetterAuthOrigin(baseURL, environment);
  const resolvedSecret = secret ?? environment.BETTER_AUTH_SECRET;
  if (environment.NODE_ENV === 'production' && !resolvedSecret) {
    throw new Error('BETTER_AUTH_SECRET is required in production.');
  }

  return betterAuth({
    baseURL: resolvedBaseURL,
    secret: resolvedSecret ?? '<cookie>-local-development-only-cookie-secret',
    database: drizzleAdapter(database, {
      provider: 'sqlite',
      schema: {
        user,
        session,
        account,
        verification,
        // [module: OAuth authorization server]
        ...oauthSchema,
        rateLimit: rateLimitTable,
      },
    }),
    emailAndPassword: { enabled: true },
    // Better Auth's limiter is the site's only credential-attempt bound, and
    // its `/sign-in/*` rule (3 attempts per 10 seconds per client address) is
    // what throttles the site sign-in form. It defaults to production-only, so
    // it is enabled here for every environment: an unthrottled development or
    // test run is still an unthrottled one. The counters live in the database
    // because each runtime owner builds its own instance (the gateway serves
    // `/api/auth/*`, the site app serves the form) and Better Auth's memory
    // store is per module copy: in memory, each door would get its own budget.
    rateLimit: { enabled: rateLimit, storage: 'database' },
    advanced: {
      // One cookie namespace for Better Auth; the site request adapter reads
      // and writes the same cookies through Better Auth.
      cookiePrefix: '<cookie>',
      ipAddress: {
        ipAddressHeaders: [...authClientIpHeaderNames],
      },
    },
    // [module: OAuth authorization server]
    hooks: { before: registrationPolicy },
    plugins: [
      username(),
      // [module: OAuth authorization server]
      ...oauthPlugins(database, resolvedBaseURL),
    ],
  });
}

export type BetterAuthInstance = ReturnType<typeof createBetterAuth>;
