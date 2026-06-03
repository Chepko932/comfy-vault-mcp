# Architecture Decision Records

## ADR-0003: comfy-vault is a real dependency, not vendored

**Date:** 2026-06-02 · **Status:** Accepted

`comfy_vault` is declared in `pyproject.toml` as `comfy-model-vault>=0.2` and imported
normally; no source from the hero repo is copied in. This keeps a single source
of truth for the scanning/hashing/Civitai logic and lets this server inherit bug
fixes by bumping a version. The consequence: the hero package must be installable
(published to PyPI, or installed from source) for this repo's CI to be green —
the maintainer publishes `comfy-model-vault` first, then this satellite.

## ADR-0002: Thin tools, logic stays in the library

**Date:** 2026-06-02 · **Status:** Accepted

Each MCP tool is a few lines that adapt arguments, call one `comfy_vault.core`
function, and serialise the result. No model-management logic lives here. This
makes the server trivial to test (the tool functions are plain callables) and
ensures the CLI and the MCP server can never disagree about, say, what counts as
an orphan.

## ADR-0001: vault_delete is gated and dry-run by default

**Date:** 2026-06-02 · **Status:** Accepted

`vault_delete` returns a dry-run preview unless the caller passes
`confirm=true`. Deletion is also fenced to the scanned roots by the underlying
`comfy_vault.core.delete_orphans`. An agent acting on a vague instruction will
therefore preview, not destroy — the model has to take an explicit second step
to remove files. The same MIT license as the hero repo applies, for consistency.
