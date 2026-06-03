# Contributing to comfy-vault-mcp

This repo is a thin MCP wrapper over [comfy-vault](https://github.com/Chepko932/comfy-vault).
Most behaviour changes belong in that library; this repo changes when a *tool*
needs adding, renaming, or reshaping.

## Development setup

```bash
git clone https://github.com/Chepko932/comfy-vault-mcp
cd comfy-vault-mcp
python -m venv .venv
. .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -e ".[dev]"         # pulls comfy-model-vault from PyPI
```

If you are iterating on the hero library at the same time, install it from a
local checkout *before* the line above:

```bash
pip install -e ../comfy-vault   # only if you have the hero repo checked out alongside
```

## Before a PR

```bash
ruff check .
mypy comfy_vault_mcp
pytest --cov=comfy_vault_mcp --cov-report=term-missing
```

## Ground rules

- **Keep tools thin.** A tool adapts arguments, calls one `comfy_vault.core`
  function, and serialises the result. If you find yourself writing logic, it
  probably belongs in comfy-vault.
- **Every tool gets an integration test** against the fixtures in `tests/`.
- **Anything destructive stays gated.** `vault_delete` must remain dry-run
  unless `confirm=true`; a test must prove the default does not delete.
- Conventional commits (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`).
