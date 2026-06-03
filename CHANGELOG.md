# Changelog

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-06-02

First release. Wraps `comfy-model-vault>=0.2` (a real dependency, not vendored) as an
MCP server.

### Added

- Five MCP tools: `vault_scan`, `vault_orphans`, `vault_lora_info`,
  `vault_duplicates`, and `vault_delete` (dry-run unless `confirm=true`).
- Offline Civitai resolution via `COMFY_VAULT_CIVITAI_FIXTURES`, so the server
  and its tests run without network or an API key.
- stdio transport entry point `comfy-vault-mcp` for Claude Code and Codex CLI.

[Unreleased]: https://github.com/Chepko932/comfy-vault-mcp/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/Chepko932/comfy-vault-mcp/releases/tag/v0.1.0
