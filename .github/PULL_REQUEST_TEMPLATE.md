<!-- Keep tools thin: logic belongs in the comfy-vault library. -->

## What this changes

## Tool(s) affected

<!-- vault_scan / vault_orphans / vault_lora_info / vault_duplicates / vault_delete -->

## Checklist

- [ ] Integration test added/updated for each affected tool
- [ ] `ruff check .` and `mypy comfy_vault_mcp` pass
- [ ] `pytest` passes
- [ ] Destructive behaviour stays gated (vault_delete remains dry-run by default)
- [ ] README/CHANGELOG updated if a tool's signature or behaviour changed
