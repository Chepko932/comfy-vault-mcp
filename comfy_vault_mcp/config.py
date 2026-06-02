"""Runtime configuration for the MCP server.

The Civitai client is chosen from the environment so the same server binary runs
offline in tests/CI and live in production:

- ``COMFY_VAULT_CIVITAI_FIXTURES`` set -> offline, reads recorded responses.
- otherwise -> live Civitai API (optional ``CIVITAI_API_KEY`` for higher limits).
"""

from __future__ import annotations

import os
from pathlib import Path

from comfy_vault.core import FixtureCivitaiClient, LiveCivitaiClient
from comfy_vault.core.civitai import CivitaiClient

FIXTURES_ENV = "COMFY_VAULT_CIVITAI_FIXTURES"
API_KEY_ENV = "CIVITAI_API_KEY"


def civitai_client() -> CivitaiClient:
    """Build the Civitai client implied by the current environment."""
    fixtures = os.environ.get(FIXTURES_ENV)
    if fixtures:
        return FixtureCivitaiClient(Path(fixtures))
    return LiveCivitaiClient(api_key=os.environ.get(API_KEY_ENV))
