"""comfy-vault MCP server.

Exposes comfy-vault's model-management functions as MCP tools so an agent
(Claude Code, Codex, Cursor) can audit and clean up a ComfyUI model library.
Every tool is a thin wrapper over ``comfy_vault.core`` — the heavy lifting lives
in the library, not here.
"""

from __future__ import annotations

from pathlib import Path

from comfy_vault.core import (
    collect_references,
    delete_orphans,
    find_duplicates,
    find_orphans,
    hash_models,
    resolve_scan_roots,
    scan,
    sha256_file,
    total_reclaimable,
)
from mcp.server.fastmcp import FastMCP

from .config import civitai_client
from .serialize import (
    duplicates_to_dict,
    index_to_dict,
    metadata_to_dict,
    orphans_to_dict,
)

mcp = FastMCP("comfy-vault")


def _roots(models_dir: str, extra_paths: str | None) -> list[Path]:
    roots = resolve_scan_roots(
        Path(models_dir) if models_dir else None,
        Path(extra_paths) if extra_paths else None,
    )
    if not roots:
        raise ValueError("No model directory to scan; check models_dir / extra_paths.")
    return roots


@mcp.tool()
def vault_scan(models_dir: str, extra_paths: str | None = None) -> dict[str, object]:
    """Index a ComfyUI models directory recursively (including subfolders).

    Returns the model count, total size, a per-category breakdown, and the full
    file list. ``extra_paths`` may point at an extra_model_paths.yaml to also
    scan every root it declares.
    """
    index = scan(_roots(models_dir, extra_paths))
    return index_to_dict(index)


@mcp.tool()
def vault_orphans(
    models_dir: str,
    workflows: list[str],
    extra_paths: str | None = None,
) -> dict[str, object]:
    """List models that no workflow references (candidates for deletion).

    ``workflows`` is a list of directories holding ComfyUI workflow .json files
    (e.g. ``user/default/workflows``). Returns the orphan files and the bytes
    they occupy. This is read-only; use ``vault_delete`` to remove them.
    """
    index = scan(_roots(models_dir, extra_paths))
    referenced = collect_references([Path(w) for w in workflows])
    return orphans_to_dict(find_orphans(index, referenced))


@mcp.tool()
def vault_lora_info(lora_path: str) -> dict[str, object]:
    """Look up Civitai metadata for any model file by its content hash.

    Works for checkpoints, LoRAs, VAEs, and so on (the name is a historical
    artefact). Hashes the file and queries Civitai by SHA256. Returns the model
    name, type, base model and version, or ``{"found": false}`` if Civitai has no
    match. Runs offline against recorded fixtures when
    COMFY_VAULT_CIVITAI_FIXTURES is set.
    """
    path = Path(lora_path)
    if not path.is_file():
        raise ValueError(f"Not a file: {lora_path}")
    sha = sha256_file(path)
    return metadata_to_dict(civitai_client().fetch_by_hash(sha))


@mcp.tool()
def vault_duplicates(models_dir: str, extra_paths: str | None = None) -> dict[str, object]:
    """Find byte-identical duplicate models (same SHA256).

    Only files with identical content are grouped, so distinct models that share
    a name are never reported. Returns each duplicate set and the space freeable
    by keeping one copy.
    """
    index = scan(_roots(models_dir, extra_paths))
    groups = find_duplicates(hash_models(index.files))
    return duplicates_to_dict(groups, total_reclaimable(groups))


@mcp.tool()
def vault_delete(
    models_dir: str,
    workflows: list[str],
    confirm: bool = False,
    extra_paths: str | None = None,
) -> dict[str, object]:
    """Delete orphan models — DRY-RUN unless ``confirm`` is true.

    Computes orphans exactly like ``vault_orphans``. With ``confirm=false`` (the
    default) it only reports what *would* be deleted. With ``confirm=true`` it
    removes them, and only ever touches files inside the scanned roots. Returns
    the affected paths and bytes freed.
    """
    roots = _roots(models_dir, extra_paths)
    index = scan(roots)
    referenced = collect_references([Path(w) for w in workflows])
    report = find_orphans(index, referenced)
    result = delete_orphans(report.orphans, roots, dry_run=not confirm)
    return {
        "dry_run": not confirm,
        "count": len(result.deleted),
        "freed_bytes": result.freed_bytes,
        "paths": [str(f.path) for f in result.deleted],
        "skipped": [{"path": str(m.path), "reason": r} for m, r in result.skipped],
    }


def main() -> None:
    """Entry point: run the server over stdio (how Claude Code / Codex talk to it)."""
    mcp.run()


if __name__ == "__main__":  # pragma: no cover
    main()
