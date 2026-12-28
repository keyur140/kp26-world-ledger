# KP26 World Ledger: validation wrapper around tools/monthly_update.py.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
# Dual-licensed: AGPL-3.0-only or commercial (see LICENSE, COMMERCIAL.md).
"""Delegate validation to the existing tools/monthly_update.py validator.

This module does not reimplement the record rules. It locates the
project root, loads tools/monthly_update.py by path, and runs the same
checks its ``--validate`` mode runs: records, source registry, storage
and indicators (each only when the file is present, except records and
countries, which are required).
"""
import importlib.util
import json
from pathlib import Path


def find_root(start=None) -> Path:
    """Walk up from start (default cwd) to the project root.

    The root is the first directory holding both tools/monthly_update.py
    and data/records.json. Raises FileNotFoundError if none is found.
    """
    here = Path(start).resolve() if start else Path.cwd().resolve()
    for candidate in (here, *here.parents):
        if (candidate / "tools" / "monthly_update.py").is_file() and \
                (candidate / "data" / "records.json").is_file():
            return candidate
    raise FileNotFoundError(
        f"no KP26 World Ledger root found from {here} "
        "(need tools/monthly_update.py and data/records.json); "
        "pass --root explicitly")


def load_tool(root: Path, name: str):
    """Load tools/<name>.py from the project root by path."""
    path = Path(root) / "tools" / f"{name}.py"
    if not path.is_file():
        raise FileNotFoundError(f"tool not found: {path}")
    spec = importlib.util.spec_from_file_location(
        f"world_ledger_tool_{name}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _load_json(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def validate_root(root) -> tuple:
    """Run the monthly_update checks. Returns (errors, summary dict)."""
    root = Path(root)
    tool = load_tool(root, "monthly_update")
    records = _load_json(root / "data" / "records.json")
    countries = _load_json(root / "data" / "countries.json")
    errors = list(tool.validate(records, countries))
    summary = {
        "records": len(records.get("records", [])),
        "countries": len(countries.get("countries", [])),
        "sources": len(records.get("sources", [])),
    }
    registry_path = root / "data" / "source_registry.json"
    if registry_path.is_file():
        registry = _load_json(registry_path)
        errors += tool.validate_registry(registry)
        summary["registry_families"] = registry.get("seed_count")
        summary["licence_verified"] = registry.get(
            "counts_by_licence_status", {}).get("verified", 0)
        summary["licence_to_verify"] = registry.get(
            "counts_by_licence_status", {}).get("to_verify", 0)
    storage_path = root / "data" / "storage.json"
    if storage_path.is_file():
        errors += tool.validate_storage(_load_json(storage_path))
    indicators_path = root / "data" / "indicators.json"
    if indicators_path.is_file():
        indicators = _load_json(indicators_path)
        if indicators:
            errors += tool.validate_indicators(indicators)
            summary["indicators"] = len(indicators.get("indicators", []))
    return errors, summary
