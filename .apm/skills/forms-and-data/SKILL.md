---
name: forms-and-data
description: Build or migrate React forms, validation, client reads, mutations and live collections with TanStack Form, Standard Schema, TanStack Query and TanStack DB. Use for page actions, WebMCP form tools or stale UI after a save.
---

# Forms and client data

Inventory the page's inputs, API contracts, existing query keys and mutation
effects. In an existing repository, migrate the affected journey with its
callers. Reuse the app's QueryClient and form components.

1. Use TanStack Form for every form's values, touched state, validation and
   errors. Pass a Standard Schema validator such as Zod directly to
   `useForm({ validators: { onSubmit: schema }, ... })`. Prefer deriving the
   schema and types from the API contract. At minimum, validate every field
   the client actually edits. Let wizard steps and client-only fields differ
   from the payload. Map validated values to the request at submission.
2. Use TanStack Query for all client server state, including loader prefetch,
   mutations and invalidation. Use TanStack DB for live or synchronized
   collections. Follow [the data lifecycle](references/lifecycle.md).
3. Merge [the Oxlint override](templates/client-data.ts) into the root lint
   config using the explicit `.ts` import path. Run lint and the journey tests before and after the migration.

## Common mistakes

- A submit handler calls `safeParse` after bypassing TanStack Form validation.
- The API type omits a client-only confirmation field, so nobody validates it.
- A component fetches directly or copies server rows into a `useState` cache.
- A save refreshes the detail view but leaves a stale list or count.
- A WebMCP tool posts the payload itself and skips the page's validation.

Complete when invalid input shows field errors without a write, a successful
save updates every visible projection, and a rejected save leaves editable
values and accurate server data. Exercise both human and tool submissions
when the page exposes WebMCP.
