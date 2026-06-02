"""Fixtures: a synthetic models tree, workflows, and Civitai responses."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest


@pytest.fixture
def models_tree(tmp_path: Path) -> Path:
    root = tmp_path / "models"
    (root / "checkpoints" / "sdxl").mkdir(parents=True)
    (root / "loras" / "style").mkdir(parents=True)
    (root / "checkpoints" / "epic.safetensors").write_bytes(b"epic-weights")
    (root / "checkpoints" / "sdxl" / "base.safetensors").write_bytes(b"sdxl-weights")
    (root / "loras" / "detail.safetensors").write_bytes(b"detail")
    # an orphan (no workflow references it)
    (root / "loras" / "style" / "unused.safetensors").write_bytes(b"unused-weights")
    # a byte-identical duplicate pair
    (root / "loras" / "dup_a.safetensors").write_bytes(b"same-bytes")
    (root / "loras" / "dup_b.safetensors").write_bytes(b"same-bytes")
    return root


@pytest.fixture
def workflows_dir(tmp_path: Path) -> Path:
    wf = tmp_path / "workflows"
    wf.mkdir()
    (wf / "w.json").write_text(
        json.dumps(
            {
                "3": {"inputs": {"ckpt_name": "epic.safetensors"}},
                "4": {"inputs": {"ckpt_name": "sdxl/base.safetensors"}},
                "5": {"inputs": {"lora_name": "detail.safetensors"}},
                "6": {"inputs": {"lora_name": "dup_a.safetensors"}},
                "7": {"inputs": {"lora_name": "dup_b.safetensors"}},
            }
        ),
        encoding="utf-8",
    )
    return wf


@pytest.fixture
def civitai_fixtures(tmp_path: Path, models_tree: Path, monkeypatch) -> Path:
    """A fixtures dir keyed by the real SHA256 of one model, wired via env."""
    fixtures = tmp_path / "civitai"
    fixtures.mkdir()
    target = models_tree / "loras" / "detail.safetensors"
    sha = hashlib.sha256(target.read_bytes()).hexdigest()
    (fixtures / f"{sha}.json").write_text(
        json.dumps(
            {
                "id": 555,
                "modelId": 42,
                "name": "v1.0",
                "baseModel": "Pony",
                "model": {"name": "Detail Slider", "type": "LORA"},
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("COMFY_VAULT_CIVITAI_FIXTURES", str(fixtures))
    return fixtures
