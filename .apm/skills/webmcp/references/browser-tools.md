# WebMCP

Page-scoped tools for an agent acting in the visitor's browser, through the
draft `document.modelContext` API. No polyfill: when the API is absent, nothing
registers.

Copy `templates/apps/server/src/features/webmcp/`, tests included.

- `features/webmcp/model-context.ts`: the minimal API types and
  `findModelContext()`.
- `features/webmcp/tool.ts`: `defineTool({ name, description, input, execute })`
  turns a Zod object into the advertised JSON Schema
  (`z.toJSONSchema(input, { io: 'input' })`) and runs the handler only on parsed
  input.
- `features/webmcp/provider.tsx`: `WebMcpProvider`, mounted in
  `routes/__root.tsx`, and `useWebMcpTools(tools)`, which registers on mount
  and unregisters by `AbortSignal` on navigation.
- Page tools live beside their route as `routes/-<route>.webmcp.ts`: a pure
  factory `create<Page>Tools(deps)` that is tested directly, and a
  `use<Page>Tools(data)` hook that memoizes the array. Array identity drives
  registration.
- Trying it: Chrome 149 with `chrome://flags/#enable-webmcp-testing` exposes
  `document.modelContext` on a secure origin.
- Tool names are snake_case. Read-only tools carry `{ readOnlyHint: true }`.
  Navigating tools return `{ navigatedTo }`.

Complete when a unit test exercises one factory and an e2e spec stubs
`document.modelContext` and observes the tool registered on its page only.

## Booking page

Pass the page's form controller and existing API client into the route factory.
Here the visitor can check availability without changing the form, or fill and
submit it through the same handler as the Book button.

```ts
function createBookingTools(deps: {
  form: {
    setFieldValue(name: 'date', value: string): void
    validateField(name: 'date', cause: 'change'): Promise<unknown>
    handleSubmit(): Promise<void>
    state: { isSubmitSuccessful: boolean }
  }
  readAvailability(date: string): Promise<unknown>
}) {
  const input = z.object({ date: z.iso.date() })
  return [
    defineTool({
      name: 'book_date',
      description: 'Fill in the date and submit the booking form.',
      input,
      async execute(values) {
        deps.form.setFieldValue('date', values.date)
        await deps.form.validateField('date', 'change')
        await deps.form.handleSubmit()
        return { submitted: deps.form.state.isSubmitSuccessful }
      },
    }),
    defineTool({
      name: 'check_availability',
      description: 'Read available slots for a date.',
      annotations: { readOnlyHint: true },
      input,
      execute: ({ date }) => deps.readAvailability(date),
    }),
  ]
}
```

Pass the mounted TanStack Form instance and implement `readAvailability` with
`queryClient.fetchQuery(availabilityOptions(date))`. Preserve the
page's confirmation steps and report validation errors to the caller. Test
that invalid submissions stay on the page, reads leave the form untouched,
and both tools disappear on navigation.
