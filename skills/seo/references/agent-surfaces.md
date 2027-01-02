# Agent-readable surfaces

Machine-readable representations of public pages, served by the gateway before
the application.

- `server/content-negotiation.ts`
  (`templates/apps/server/src/server/content-negotiation.ts`):
  `preferredRepresentation(accept)` returns `html` or `markdown`.
- `server/derived-surface-responses.ts`: `createDerivedSurfaceHandler(...)`
  answers `robots.txt`, `sitemap.xml`, `llms.txt`, `index.md`, and a markdown
  rendering of each public page, or `undefined` for any other path. It reads
  through the same application projections as the HTML pages, so one
  publication rule decides both.
- `runtime/derived-surfaces.ts`: `loadDerivedSurfaceHandlerEffect()` builds the
  handler over `SqliteConnection` and maps every storage failure to one
  `DerivedSurfaceUnavailable`, which the gateway answers with `503`.
- The gateway adds `Vary: Accept` and a `Link` header advertising the sitemap,
  `index.md`, and `llms.txt` on HTML responses, and answers a markdown `404`
  when a markdown request misses.

Complete when an e2e spec fetches a public page with `Accept: text/markdown`,
and every sitemap URL answers `200`.
