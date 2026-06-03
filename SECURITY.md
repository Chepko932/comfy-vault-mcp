# Security Policy

## Reporting a vulnerability

Please report security issues privately to **joshua.dormann@googlemail.com**
rather than opening a public issue. Include the MCP client you used, the tool
call, and steps to reproduce. You can expect an initial response within a few
days.

## Scope

This server exposes a ComfyUI model library to an AI agent, including
`vault_delete`, which removes files. The security boundaries are:

- `vault_delete` is **dry-run unless `confirm=true`** and only ever deletes files
  inside the directories that were scanned (enforced by
  `comfy_vault.core.delete_orphans` in the hero library).
- The other tools are read-only.
- A Civitai API key, if configured via `CIVITAI_API_KEY`, is sent only to
  `civitai.com` as a bearer token and is never logged or returned in a tool
  result.

Reports demonstrating a way to make `vault_delete` remove files outside the
scanned roots, or to leak the API key, are in scope and high priority.
