---
name: operator-cli
description: Build or extend an operator REST API and oclif CLI with device login, environment contexts and scoped resource operations.
---

# Operator API and CLI

Inventory the existing commands, resource operations and application guards. Preserve their wire formats and stored contexts. Use the OAuth server from `mcp-server` (`../mcp-server/SKILL.md`), including its shared device grant package. Follow [operator API](references/operator-api.md) to implement the contract first, then the CLI. Exercise login and resource listing against a spawned server and prove an MCP client cannot use the operator endpoints.
