# KP26 World Ledger: ingestion wrapper with a licence gate.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
# Dual-licensed: AGPL-3.0-only or commercial (see LICENSE, COMMERCIAL.md).
"""Licence-gated ingestion, delegating to tools/ingest_world_bank.py.

The gate is checked here first, from data/source_registry.json: a
source whose licence_status is not "verified" is refused before any
network call or file write. The World Bank tool then applies its own
per-series gate. Running the real ingest writes data/indicators.json
and needs the network; --offline-fixture is passed through and the
tool refuses it honestly rather than fabricating data.
"""
import json
from pathlib import Path

from .validate import load_tool

WORLD_BANK_SOURCE_ID = "world_bank_wdi"


def licence_gate(root, source_id: str = WORLD_BANK_SOURCE_ID) -> dict:
    """Return the registry entry, or raise PermissionError if the
    source is missing or not licence-verified."""
    registry_path = Path(root) / "data" / "source_registry.json"
    if not registry_path.is_file():
        raise PermissionError(
            f"REFUSED: no source registry at {registry_path}; "
            "licence cannot be checked, so nothing is ingested")
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    entry = next((e for e in registry.get("entries", [])
                  if e.get("id") == source_id), None)
    if entry is None:
        raise PermissionError(
            f"REFUSED: source {source_id!r} is not in the registry")
    if entry.get("licence_status") != "verified":
        raise PermissionError(
            f"REFUSED: {source_id} licence_status is "
            f"{entry.get('licence_status')!r}, not 'verified'; "
            "link-and-summarise only until its terms are verified")
    return entry


def ingest_world_bank(root, offline_fixture: bool = False) -> int:
    """Gate, then delegate to tools/ingest_world_bank.py main().

    Returns the tool's exit code. A real run writes
    data/indicators.json under root and calls the World Bank API.
    """
    licence_gate(root)
    tool = load_tool(Path(root), "ingest_world_bank")
    return tool.main(["--offline-fixture"] if offline_fixture else [])
