"""Integration tests: one per MCP tool, against the synthetic fixtures."""

from __future__ import annotations

from pathlib import Path

from comfy_vault_mcp.server import (
    vault_delete,
    vault_duplicates,
    vault_lora_info,
    vault_orphans,
    vault_scan,
)


def test_vault_scan(models_tree: Path) -> None:
    result = vault_scan(str(models_tree))
    assert result["total_models"] == 6
    assert result["by_category"]["loras"] == 4  # detail, unused, dup_a, dup_b


def test_vault_orphans(models_tree: Path, workflows_dir: Path) -> None:
    result = vault_orphans(str(models_tree), [str(workflows_dir)])
    relpaths = {o["relpath"] for o in result["orphans"]}
    assert relpaths == {"style/unused.safetensors"}


def test_vault_lora_info_found(models_tree: Path, civitai_fixtures: Path) -> None:
    lora = models_tree / "loras" / "detail.safetensors"
    result = vault_lora_info(str(lora))
    assert result["found"] is True
    assert result["model_name"] == "Detail Slider"
    assert result["base_model"] == "Pony"


def test_vault_lora_info_not_found(models_tree: Path, civitai_fixtures: Path) -> None:
    # A file with no recorded fixture resolves to not-found, not an error.
    other = models_tree / "loras" / "style" / "unused.safetensors"
    assert vault_lora_info(str(other)) == {"found": False}


def test_vault_duplicates(models_tree: Path) -> None:
    result = vault_duplicates(str(models_tree))
    assert result["group_count"] == 1
    group = result["groups"][0]
    assert group["count"] == 2
    assert {Path(p).name for p in group["paths"]} == {"dup_a.safetensors", "dup_b.safetensors"}


def test_vault_delete_dry_run_by_default(models_tree: Path, workflows_dir: Path) -> None:
    orphan = models_tree / "loras" / "style" / "unused.safetensors"
    result = vault_delete(str(models_tree), [str(workflows_dir)])
    assert result["dry_run"] is True
    assert result["count"] == 1
    assert orphan.exists()  # nothing removed


def test_vault_delete_confirm_removes(models_tree: Path, workflows_dir: Path) -> None:
    orphan = models_tree / "loras" / "style" / "unused.safetensors"
    result = vault_delete(str(models_tree), [str(workflows_dir)], confirm=True)
    assert result["dry_run"] is False
    assert result["count"] == 1
    assert not orphan.exists()
