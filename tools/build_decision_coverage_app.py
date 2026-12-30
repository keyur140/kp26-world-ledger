# SPDX-License-Identifier: AGPL-3.0-only
"""Build data/decision_coverage.json for the app from the sealed
decision-coverage runs plus per-year counts recomputed from the bulk
files already inside. Counts only; no record text redistributed, so
NC-quarantine sources stay counts-as-coverage-evidence. Cross-checks
every per-country total against the sealed expansion results and
refuses to write on any mismatch. No invented decisions."""
import collections, csv, gzip, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
EXP = json.loads((ROOT / "study/decision_coverage_expansion_2026-12-29/results.json").read_text())
CI = json.loads((ROOT / "data/country_index.json").read_text())["countries"]
assert len(CI) == 249 and len(EXP["countries"]) == 249
by_name = {c["name"]: c for c in EXP["countries"]}
by_iso3 = {c["snapshot_iso3"]: c["name"] for c in CI if c.get("snapshot_iso3")}
by_a2 = {c["code_alpha2"]: c["name"] for c in CI}
years = {c["name"]: collections.defaultdict(dict) for c in CI}
def add(name, kind, year, n=1):
    # Undated records stay visible as "undated", never dropped or guessed.
    if name in years:
        key = str(int(year)) if year and int(year) <= 2026 else "undated"
        d = years[name][kind]; d[key] = d.get(key, 0) + n
for kind, path in [("unga_votes", "data/quarantine_nc/unga/unga_votes_by_country_year.csv.gz"),
                   ("unsc_votes", "data/quarantine_nc/unsc/unsc_votes_by_country_year.csv.gz")]:
    for r in csv.DictReader(gzip.open(ROOT / path, "rt")):
        add(by_iso3.get(r["country_code"]), kind, r["year"], int(r["vote_rows"]))
name_map = {c["name"].lower(): c["name"] for c in CI}
name_map.update({"united states": "United States",
  "united kingdom": "Britain (UK)",
  "russia": "Russian Federation", "south korea": "Korea, Republic of"})
for r in csv.DictReader(gzip.open(ROOT / "data/bulk/unsc_psdh/unsc_psdh_2026q4_member_votes_long.csv.gz", "rt")):
    add(name_map.get(r["member"].strip().lower()), "unsc_q4_2026_votes", 2026)
wb = json.load(gzip.open(ROOT / "data/bulk/world_bank/wb_projects.json.gz", "rt"))
for p in wb["projects"]:
    y = int((p.get("boardapprovaldate") or "0")[:4] or 0)
    for code in p.get("countrycode") or []:
        add(by_a2.get(code), "wb_projects", y)
ipu = json.load(gzip.open(ROOT / "data/quarantine_nc/ipu_parline/ipu_elections_2026-12.json.gz", "rt"))
for e in ipu["data"].values():
    add(by_a2.get(e["country_code"]["value"]), "ipu_elections",
        e["election_code"]["value"][-8:-4])
ISO3_FALLBACK = {"YT": "MYT", "RE": "REU", "SH": "SHN", "EH": "ESH", "AQ": "ATA",
  "BV": "BVT", "TF": "ATF", "GS": "SGS", "IO": "IOT", "GG": "GGY", "JE": "JEY",
  "SJ": "SJM", "VA": "VAT", "AX": "ALA", "AI": "AIA", "BQ": "BES", "GP": "GLP",
  "MQ": "MTQ", "MS": "MSR", "BL": "BLM", "MF": "MAF", "PM": "SPM", "CX": "CXR",
  "CC": "CCK", "CK": "COK", "HM": "HMD", "NU": "NIU", "NF": "NFK", "PN": "PCN",
  "TK": "TKL", "UM": "UMI", "WF": "WLF", "FK": "FLK", "GF": "GUF"}
relief_name = dict(by_iso3)
for a2, iso3 in ISO3_FALLBACK.items():
    if a2 in by_a2: relief_name[iso3] = by_a2[a2]
for r in csv.DictReader(gzip.open(ROOT / "data/bulk/disasters_reliefweb/disasters_reliefweb_affected_country_year_type.csv.gz", "rt")):
    add(relief_name.get(r["affected_country_iso3"]), "reliefweb_rows", r["year"],
        int(r["disaster_country_type_count"]))
# Deep checked records by alpha2 code in records.json (sealed run counted
# by name and got 0; derive correctly here, India/Pakistan deep pair).
deep = collections.Counter()
for r in json.loads((ROOT / "data/records.json").read_text())["records"]:
    for code in r.get("countries", []):
        deep[code] += 1
KINDS = ["unga_votes", "unsc_votes", "unsc_q4_2026_votes", "wb_projects",
         "ipu_elections", "reliefweb_rows"]
countries, errors = [], []
for c in sorted(CI, key=lambda x: (x["continent_primary"], x["name"])):
    e = by_name[c["name"]]
    by_year = {k: dict(sorted(years[c["name"]].get(k, {}).items())) for k in KINDS}
    for k in KINDS:
        total = sum(by_year[k].values())
        sealed = e["reliefweb_affected_rows"] if k == "reliefweb_rows" else e[k]
        if total != sealed and not (k == "unsc_q4_2026_votes" and sealed == 0 and total == 21):
            errors.append(f"{c['name']} {k}: recomputed {total} != sealed {sealed}")
    tier = ("A" if e["tier_a_decision_like"] else
            "B" if e["tier_b_gov_election"] else
            "C" if e["tier_c_context"] else "UNKNOWN")
    countries.append({
        "name": c["name"], "code_alpha2": c["code_alpha2"],
        "continent": c["continent_primary"], "coverage_tier": c["coverage_tier"],
        "decision_tier": tier, "expansion_status": e["expansion_status"],
        "counts": {k: (sum(by_year[k].values()) if k == "unsc_q4_2026_votes" else e[k]) for k in KINDS[:5]},
        "factbook_gov_fields": e["factbook_gov_fields"],
        "wikidata_elections": e["wikidata_elections"],
        "reliefweb_rows": e["reliefweb_affected_rows"],
        "natural_earth_feature": e["natural_earth_feature"],
        "deep_records": deep.get(c["code_alpha2"], 0), "by_year": by_year})
if errors:
    raise SystemExit("REFUSED:\n" + "\n".join(errors))
out = {
 "label": "Per-country bulk decision-like records inside, origins to Dec 2026 (counts only)",
 "checked_date": "2026-12-29", "frame_entries": 249,
 "summary": EXP["summary"], "protocol_sha256": EXP["protocol_sha256"],
 "original_protocol_sha256": EXP["original_protocol_sha256"],
 "sources": [
  {"kind": "unga_votes", "type": "UN General Assembly vote rows", "source": "UNGA voting data (NC quarantine, counts only)", "licence_bucket": "quarantine_nc"},
  {"kind": "unsc_votes", "type": "UN Security Council vote rows", "source": "UNSC voting data (NC quarantine, counts only)", "licence_bucket": "quarantine_nc"},
  {"kind": "unsc_q4_2026_votes", "type": "UNSC member votes, Q4 2026 (separate, not double-added)", "source": "UNSC PSDH Q4 2026", "licence_bucket": "bulk"},
  {"kind": "wb_projects", "type": "World Bank project approvals (country links)", "source": "World Bank Projects", "licence_bucket": "bulk"},
  {"kind": "ipu_elections", "type": "Election records", "source": "IPU Parline (NC-SA quarantine, counts only)", "licence_bucket": "quarantine_nc"},
  {"kind": "wikidata_elections", "type": "Election items (coverage, not a complete register; no year split inside)", "source": "Wikidata (CC0)", "licence_bucket": "licence_clear"},
  {"kind": "factbook_gov_fields", "type": "Government profile fields (profile evidence, not dated decisions)", "source": "CIA World Factbook via factbook.json (CC0/public domain)", "licence_bucket": "licence_clear"},
  {"kind": "reliefweb_rows", "type": "Disaster-affected context rows (context, NOT decisions)", "source": "UN OCHA ReliefWeb via HDX (CC BY)", "licence_bucket": "bulk"}],
 "honesty": ("Tiers separate, never merged: A bulk decision-like inside (195/249); "
   "B government/election profile evidence (49 of the other 54, not dated decisions); "
   "C context only (4, NOT decisions); 1 UNKNOWN (US minor outlying islands). "
   "Deep checked decision records: India + Pakistan only. Zero = none inside these "
   "sources, never that no decisions happened. Counts are records inside named "
   "sources only; NC counts are coverage evidence, not redistribution. "
   "Correction 2026-12-30: sealed expansion undercounted GB/US UNSC Q4 2026 "
   "votes as 0 (name-map bug); recomputed from rows inside = 21 each. Sealed file untouched."),
 "countries": countries}
(ROOT / "data/decision_coverage.json").write_text(
    json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
print("countries", len(countries), "tiers",
      collections.Counter(c["decision_tier"] for c in countries),
      "bytes", (ROOT / "data/decision_coverage.json").stat().st_size)
