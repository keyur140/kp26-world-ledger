# KP26 World Ledger: build the all-country frame from ISO 3166 alpha-2.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Build data/countries.json from the public-domain ISO 3166 alpha-2 table.

Continent assignment is a primary-continent frame for navigation only.
Transcontinental states keep one primary continent here and must carry a
multi-continent note in their deep record before any public use.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path("/usr/share/zoneinfo/iso3166.tab")

CONTINENTS = {
    "Africa": "DZ AO BJ BW BF BI CV CM CF TD KM CG CD CI DJ EG GQ ER SZ ET GA GM GH GN GW KE LS LR LY MG MW ML MR MU YT MA MZ NA NE NG RE RW SH ST SN SC SL SO ZA SS SD TZ TG TN UG EH ZM ZW",
    "Asia": "AF AM AZ BH BD BT BN KH CN CY GE HK IN ID IO IR IQ IL JP JO KZ KP KR KW KG LA LB MO MY MV MN MM NP OM PK PS PH QA SA SG LK SY TW TJ TH TL TR TM AE UZ VN YE",
    "Europe": "AL AD AT BY BE BA BG HR CZ DK EE FO FI FR DE GI GR GG HU IS IE IM IT JE XK LV LI LT LU MT MD MC ME NL MK NO PL PT RO RU SM RS SK SI ES SJ SE CH UA GB VA AX",
    "North America": "AI AG AW BS BB BZ BM BQ CA KY CR CU CW DM DO SV GL GD GP GT HT HN JM MQ MX MS NI PA PR BL MF PM KN LC MF VC SX TT TC US VG VI",
    "South America": "AR BO BR CL CO EC FK GF GY PY PE SR UY VE",
    "Oceania": "AS AU CX CC CK FJ PF GU HM KI MH FM NR NC NZ NU NF MP PW PG PN WS SB TK TO TV UM VU WF",
    "Antarctica": "AQ BV GS TF",
}
CODE_TO_CONTINENT = {}
for continent, codes in CONTINENTS.items():
    for code in codes.split():
        CODE_TO_CONTINENT[code] = continent


def main() -> None:
    countries = []
    for line in SOURCE.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        code, name = line.split("\t", 1)
        continent = CODE_TO_CONTINENT.get(code, "Unknown")
        countries.append({
            "code_alpha2": code,
            "name": name,
            "continent_primary": continent,
            "coverage_tier": 3 if code in {"IN", "PK"} else 1,
            "entity_type": "state_or_territory_frame",
            "claim_type": "fact",
            "source_id": "iso3166_alpha2_public_domain",
            "checked_date": "2026-12-28",
            "freshness": "frame_only_not_live_verified",
            "unknowns": [] if code in {"IN", "PK"} else [
                "Deep decision record not built yet",
                "Live indicators not loaded yet",
            ],
        })
    countries.sort(key=lambda c: c["name"])
    out = {
        "generated_from": str(SOURCE),
        "source_licence": "Public domain, as stated in the source file header (clarified 2009-05-17)",
        "checked_date": "2026-12-28",
        "note": "Frame level only. Inclusion is not a sovereignty judgement.",
        "countries": countries,
    }
    (ROOT / "data" / "countries.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    unknown = [c["code_alpha2"] for c in countries if c["continent_primary"] == "Unknown"]
    print(f"countries={len(countries)} unknown_continent={unknown}")


if __name__ == "__main__":
    main()
