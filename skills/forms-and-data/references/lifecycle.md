# Form and server state

Install `@tanstack/react-form`, `@tanstack/react-query` and `zod` in the app.
Copy `templates/query-client.ts` into the app. Call `getQueryClient()` once
in the router factory so each SSR request gets its own client and the browser
reuses one. Pass it to both the loader context and the React tree. Merge
this into the existing router options.

```tsx
const queryClient = getQueryClient()
return createRouter({
  routeTree,
  context: { queryClient },
  Wrap: ({ children }) => (
    <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
  ),
})
```

Use `createRootRouteWithContext<{ queryClient: QueryClient }>()` for the
root route. Install `@tanstack/react-db` when adding live collections.
Scope keys by tenant, account
and filters, and clear private queries on sign-out or account changes.

Define shared `queryOptions` beside the API adapter. Use them with
`ensureQueryData` in loaders, `useQuery` in components and `fetchQuery` in
agent reads. Keep network calls inside adapters. For live collections use
`@tanstack/react-db` and `useLiveQuery` over the collection's sync adapter.

Bind controls through `form.Field`, including blur, change and field errors.
Call `form.handleSubmit()` from the submit event. Await `mutateAsync` inside
the form's onSubmit. Map server field errors into the form error map. Await
invalidation of affected list and detail keys before reporting success.
Roll back optimistic edits on failure. Recheck authorization and validate
the actual payload at the server boundary.

Test the page with a fresh QueryClient, retries disabled and the real form.
Reject an invalid client-only field, correct it, verify the transformed
payload and observe both views change without a reload. Repeat with a
rejected mutation and confirm the draft survives.
