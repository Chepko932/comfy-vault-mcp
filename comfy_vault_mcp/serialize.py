"""Convert comfy-vault domain objects into plain JSON-serialisable dicts.

MCP tool results must be plain data, so every tool returns the output of one of
these functions rather than a pydantic model.
"""

from __future__ import annotations

from collections.abc import Sequence

from comfy_vault.core.models import (
    CivitaiMetadata,
    DuplicateGroup,
    ModelIndex,
    OrphanReport,
)


def index_to_dict(index: ModelIndex) -> dict[str, object]:
    return {
        "roots": [str(r) for r in index.roots],
        "total_models": len(index.files),
        "total_bytes": index.total_bytes,
        "by_category": {
            category: len(files) for category, files in index.by_category().items()
        },
        "files": [
            {
                "name": f.name,
                "category": f.category,
                "relpath": f.relpath,
                "size_bytes": f.size_bytes,
                "path": str(f.path),
            }
            for f in index.files
        ],
    }


def orphans_to_dict(report: OrphanReport) -> dict[str, object]:
    return {
        "total_models": report.total_models,
        "referenced": len(report.referenced_names),
        "orphan_count": report.orphan_count,
        "orphan_bytes": report.orphan_bytes,
        "orphans": [
            {"relpath": o.relpath, "size_bytes": o.size_bytes, "path": str(o.path)}
            for o in report.orphans
        ],
    }


def duplicates_to_dict(
    groups: Sequence[DuplicateGroup], reclaimable: int
) -> dict[str, object]:
    return {
        "group_count": len(groups),
        "reclaimable_bytes": reclaimable,
        "groups": [
            {
                "sha256": g.sha256,
                "count": g.count,
                "reclaimable_bytes": g.reclaimable_bytes,
                "paths": [str(r.path) for r in g.records],
            }
            for g in groups
        ],
    }


def metadata_to_dict(meta: CivitaiMetadata | None) -> dict[str, object]:
    if meta is None:
        return {"found": False}
    payload = meta.model_dump()
    payload["found"] = True
    return payload
