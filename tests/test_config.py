"""Tests for environment-driven client selection and input guards."""

from __future__ import annotations

import pytest
from comfy_vault.core import FixtureCivitaiClient, LiveCivitaiClient

from comfy_vault_mcp.config import civitai_client
from comfy_vault_mcp.server import vault_scan


def test_fixture_client_when_env_set(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("COMFY_VAULT_CIVITAI_FIXTURES", str(tmp_path))
    assert isinstance(civitai_client(), FixtureCivitaiClient)


def test_live_client_when_env_unset(monkeypatch) -> None:
    monkeypatch.delenv("COMFY_VAULT_CIVITAI_FIXTURES", raising=False)
    assert isinstance(civitai_client(), LiveCivitaiClient)


def test_scan_without_target_raises() -> None:
    with pytest.raises(ValueError, match="No model directory"):
        vault_scan("")
