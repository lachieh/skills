---
name: database-workflow
description: Apply Database Deslop to Drizzle schemas, SQL migrations and server queries during project bootstrap or changes to form and data flows.
---

# Database workflow

Load Colin McDonnell’s `database-deslop` (`../database-deslop/SKILL.md`) before
designing a schema or reviewing a database change. Follow its design or audit
procedure and load the core guides and extension packs it selects for the change.

Check the deployed driver and database configuration. Pair Drizzle with the
SQLite and Cloudflare packs for D1. For local SQLite, use the actual SQLite
driver pack. For Postgres, pair the Postgres pack with the configured driver
and include PgBouncer when the connection goes through it.

During `project-bootstrap`, apply this before the first migration. For
`forms-and-data`, trace the server read or mutation to its SQL and check the
transaction and tenant boundaries there. Leave form state and cache handling
to `forms-and-data`.
