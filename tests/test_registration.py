"""Regression tests for tool registration, descriptions and input guards."""

from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from comfy_vault_mcp.server import mcp, vault_lora_info

EXPECTED_TOOLS = {
    "vault_scan",
    "vault_orphans",
    "vault_lora_info",
    "vault_duplicates",
    "vault_delete",
}


def _list_tools() -> list:
    return asyncio.run(mcp.list_tools())


def test_all_five_tools_registered() -> None:
    assert {t.name for t in _list_tools()} == EXPECTED_TOOLS


def test_every_tool_has_a_description() -> None:
    # The docstring is what the agent sees; an empty one is a usability bug.
    for tool in _list_tools():
        assert tool.description and tool.description.strip()


def test_vault_delete_advertises_dry_run() -> None:
    delete = next(t for t in _list_tools() if t.name == "vault_delete")
    assert "dry-run" in delete.description.lower()


def test_lora_info_rejects_non_file(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="Not a file"):
        vault_lora_info(str(tmp_path / "nope.safetensors"))
