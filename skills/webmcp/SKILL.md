---
name: webmcp
description: Expose page-scoped tools to browser agents with document.modelContext, React and Zod. Use for WebMCP registration, navigation cleanup or browser tool tests.
---

# WebMCP

Identify the route owner and existing actions. Follow [browser tools](references/browser-tools.md). Mount one provider at the existing root and adapt one route at a time. Exercise navigation, invalid input and browsers without the API. For remote HTTP clients use `mcp-server` (`../mcp-server/SKILL.md`).


## Choose the page action

Follow `forms-and-data` (`../forms-and-data/SKILL.md`). Drive the page's TanStack
Form instance with `setFieldValue` and `handleSubmit`. Read server state through
the same TanStack Query options or DB collection as the page.

Start with the task a visitor can complete on this page. Prefer a client-side
action when the person would fill or submit a form, generate a page, or
navigate. Submission belongs to the page even if validation stops it, several
requests run, the UI updates optimistically, or the action stays local.

Use an API-backed tool when the task is itself a server operation, such as
reading availability. Register only relevant tools on the active page.
Reserve global registration for a small, deliberate set of API operations
needed across pages. Never generate a site-wide tool catalog from the API.
See [both examples](references/browser-tools.md#booking-page).
