# KP26 World Ledger: forecast readiness gate.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
# Dual-licensed: AGPL-3.0-only or commercial (see LICENSE, COMMERCIAL.md).
"""Forecast readiness gate: no probability is issued until earned.

A forecast may be sealed only when every hard check passes: defined
outcome and falsifier, allowed horizon/role, probability strictly
inside (0, 1), a baseline probability to beat, named resolution
source and date after the issue date, evidence record IDs, licence-
verified inputs, stated unknowns, and a SHA-256 seal. Anything
missing returns ready=False with the exact reasons — the gate never
repairs, imputes or quietly downgrades a forecast.
"""
import re
from datetime import date

from .forecast import ALLOWED_MONTHS, expected_role

_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def _parse_date(value):
    try:
        return date.fromisoformat(str(value))
    except (TypeError, ValueError):
        return None


def forecast_readiness(entry: dict) -> dict:
    """Return {ready, errors, warnings} for one forecast entry."""
    errors, warnings = [], []
    if not isinstance(entry, dict):
        return {"ready": False, "errors": ["entry is not a dict"],
                "warnings": []}
    if entry.get("demo") or entry.get("is_demo"):
        errors.append("demo entry: a format demo is never ready")
    for field in ("id", "outcome", "falsifier", "resolution_source"):
        if not str(entry.get(field, "")).strip():
            errors.append(f"{field} is empty")
    months = entry.get("months")
    if months not in ALLOWED_MONTHS:
        errors.append(f"months must be one of {list(ALLOWED_MONTHS)}, "
                      f"got {months!r}")
    elif entry.get("role") != expected_role(months):
        errors.append(f"role for {months} months must be "
                      f"{expected_role(months)!r}")
    for field in ("probability", "baseline_probability"):
        p = entry.get(field)
        if p is None:
            errors.append(f"{field} is null: no probability issued "
                          "until the method earns it")
        elif not isinstance(p, (int, float)) or isinstance(p, bool) \
                or not 0.0 < p < 1.0:
            errors.append(f"{field} must be strictly inside (0, 1), "
                          f"got {p!r}")
    issued = _parse_date(entry.get("issued_date"))
    resolves = _parse_date(entry.get("resolution_date"))
    if issued is None:
        errors.append("issued_date missing or not ISO date")
    if resolves is None:
        errors.append("resolution_date missing or not ISO date")
    if issued and resolves and resolves <= issued:
        errors.append("resolution_date must be after issued_date: "
                      "no retrospective forecasts")
    evidence = entry.get("evidence_record_ids")
    if not isinstance(evidence, list) or not evidence:
        errors.append("evidence_record_ids must be a non-empty list")
    if entry.get("inputs_licence_verified") is not True:
        errors.append("inputs_licence_verified must be true: "
                      "unverified-licence inputs cannot be sealed")
    if not isinstance(entry.get("unknowns"), list):
        errors.append("unknowns must be a list (empty only if truly "
                      "none, and then say so in warnings review)")
    elif not entry["unknowns"]:
        warnings.append("unknowns list is empty: reviewer must "
                        "confirm nothing material is unknown")
    seal = str(entry.get("seal_sha256", ""))
    if not _SHA256.match(seal):
        errors.append("seal_sha256 must be 64 lowercase hex chars")
    return {"ready": not errors, "errors": errors,
            "warnings": warnings}


def batch_readiness(entries) -> dict:
    """Gate a batch: ready only if every entry is ready."""
    results = [{"id": e.get("id") if isinstance(e, dict) else None,
                **forecast_readiness(e)} for e in entries]
    return {"ready": bool(results) and all(r["ready"] for r in results),
            "n": len(results),
            "ready_n": sum(1 for r in results if r["ready"]),
            "results": results}
