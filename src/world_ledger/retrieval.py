# KP26 World Ledger: in-memory index and query over the ledger data.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
# Dual-licensed: AGPL-3.0-only or commercial (see LICENSE, COMMERCIAL.md).
"""In-memory index over countries, records and indicators.

Loads data/countries.json, data/records.json and data/indicators.json
when present; a missing file means that section is empty and is
reported as not loaded, never silently treated as zero results.
Query is plain substring/filter matching, not ranking or inference.
"""
import json
from pathlib import Path


def _load(path: Path):
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _matches(text, *fields) -> bool:
    if not text:
        return True
    needle = text.lower()
    return any(needle in str(f).lower() for f in fields if f)


class LedgerIndex:
    """Countries, records and indicators loaded into memory."""

    def __init__(self, countries=(), records=(), indicators=(),
                 loaded=()):
        self.countries = list(countries)
        self.records = list(records)
        self.indicators = list(indicators)
        self.loaded = list(loaded)

    @classmethod
    def from_root(cls, root) -> "LedgerIndex":
        root = Path(root)
        loaded, countries, records, indicators = [], [], [], []
        data = _load(root / "data" / "countries.json")
        if data is not None:
            countries = data.get("countries", [])
            loaded.append("countries")
        data = _load(root / "data" / "records.json")
        if data is not None:
            records = data.get("records", [])
            loaded.append("records")
        data = _load(root / "data" / "indicators.json")
        if data is not None:
            indicators = data.get("indicators", [])
            loaded.append("indicators")
        return cls(countries, records, indicators, loaded)

    def query(self, text=None, country=None, sector=None,
              claim_type=None, limit: int = 20) -> dict:
        """Filter search. country matches a record's country codes or
        a country's name/code; sector and claim_type filter records
        (sector also filters indicators)."""
        records = []
        for r in self.records:
            if country and country.upper() not in [
                    str(c).upper() for c in r.get("countries", [])]:
                continue
            if sector and sector not in r.get("sectors", []):
                continue
            if claim_type and r.get("claim_type") != claim_type:
                continue
            if not _matches(text, r.get("id"), r.get("title"),
                            r.get("summary"),
                            " ".join(r.get("actors", []))):
                continue
            records.append({"id": r.get("id"), "title": r.get("title"),
                            "claim_type": r.get("claim_type"),
                            "countries": r.get("countries", []),
                            "sectors": r.get("sectors", [])})
        countries = []
        for c in self.countries:
            if country and country.upper() not in (
                    str(c.get("code_alpha2", "")).upper(),
                    str(c.get("name", "")).upper()):
                continue
            if not _matches(text, c.get("name"), c.get("code_alpha2"),
                            c.get("continent_primary")):
                continue
            countries.append({"code_alpha2": c.get("code_alpha2"),
                              "name": c.get("name"),
                              "continent": c.get("continent_primary")})
        indicators = []
        for i in self.indicators:
            if sector and i.get("sector") != sector:
                continue
            if not _matches(text, i.get("code"), i.get("name")):
                continue
            indicators.append({"code": i.get("code"),
                               "name": i.get("name"),
                               "sector": i.get("sector")})
        return {
            "loaded": self.loaded,
            "counts": {"records": len(records),
                       "countries": len(countries),
                       "indicators": len(indicators)},
            "records": records[:limit],
            "countries": countries[:limit],
            "indicators": indicators[:limit],
        }
