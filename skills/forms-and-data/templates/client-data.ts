import type { OxlintConfig } from 'oxlint';

export const clientData = {
  files: ['apps/server/src/{routes,features,components}/**/*.tsx'],
  rules: {
    'no-restricted-globals': [
      'error',
      { name: 'fetch', message: 'Call a query or mutation backed by the API adapter.' },
    ],
    'no-restricted-properties': [
      'error',
      ...['window', 'globalThis'].map((object) => ({
        object,
        property: 'fetch',
        message: 'Use the API adapter through TanStack Query or DB.',
      })),
    ],
  },
} satisfies NonNullable<OxlintConfig['overrides']>[number];
