# SPDX-License-Identifier: AGPL-3.0-only
"""Build lazy-load PWA shards: app/shards/<CODE>.json for all 249
countries + continent shards + index. Every record inside the named
decision/indicator sources is carried per country (WB projects full
rows, UNSC Q4 vote rows, ReliefWeb rows, WDI 492 series all years,
snapshot 12 series all years, deep records full). NC-quarantine
sources (UNGA/UNSC/IPU) stay counts-by-year only: licence forbids
redistributing record text, so counts are coverage evidence.
Unknown stays unknown; nothing invented, nothing dropped silently:
totals cross-checked against decision_coverage.json, refuse on mismatch.
"""
import collections, csv, gzip, hashlib, json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "app/shards"; OUT.mkdir(parents=True, exist_ok=True)
CI = json.loads((ROOT/"data/country_index.json").read_text())
DC = json.loads((ROOT/"data/decision_coverage.json").read_text())
REC = json.loads((ROOT/"data/records.json").read_text())
WS = json.loads((ROOT/"data/world_snapshot.json").read_text())
FR = json.loads((ROOT/"data/forecast_report.json").read_text())
BULK = json.loads((ROOT/"data/bulk_index.json").read_text())
dc = {c["code_alpha2"]: c for c in DC["countries"]}
fr = {c["code_alpha2"]: c for c in FR["countries"]}
assert len(CI["countries"]) == 249
# WDI all series all years
wdi = json.load(gzip.open(ROOT/"data/bulk/world_bank/wdi_values.json.gz","rt"))
cat = json.load(gzip.open(ROOT/"data/bulk/world_bank/wdi_indicator_catalogue.json.gz","rt"))
catmap = {i["id"]: {"name": i["name"], "unit": i.get("unit",""),
  "topics": [t["value"].strip() for t in i.get("topics",[])],
  "source_organization": i.get("sourceOrganization","")} for i in cat["indicators"]}
# WB projects full rows by alpha2
wb = json.load(gzip.open(ROOT/"data/bulk/world_bank/wb_projects.json.gz","rt"))
projects = collections.defaultdict(list)
for p in wb["projects"]:
    for code in p.get("countrycode") or []: projects[code].append(p)
# UNSC Q4 rows by member name
name_map = {c["name"].lower(): c["code_alpha2"] for c in CI["countries"]}
name_map.update({"united states":"US","united kingdom":"GB","russia":"RU","south korea":"KR"})
q4 = collections.defaultdict(list)
for r in csv.DictReader(gzip.open(ROOT/"data/bulk/unsc_psdh/unsc_psdh_2026q4_member_votes_long.csv.gz","rt")):
    code = name_map.get(r["member"].strip().lower())
    if code: q4[code].append(r)
# ReliefWeb rows by iso3 (fallback map from decision builder)
ISO3_FB = {"YT":"MYT","RE":"REU","SH":"SHN","EH":"ESH","AQ":"ATA","BV":"BVT","TF":"ATF","GS":"SGS","IO":"IOT","GG":"GGY","JE":"JEY","SJ":"SJM","VA":"VAT","AX":"ALA","AI":"AIA","BQ":"BES","GP":"GLP","MQ":"MTQ","MS":"MSR","BL":"BLM","MF":"MAF","PM":"SPM","CX":"CXR","CC":"CCK","CK":"COK","HM":"HMD","NU":"NIU","NF":"NFK","PN":"PCN","TK":"TKL","UM":"UMI","WF":"WLF","FK":"FLK","GF":"GUF"}
iso3_to_a2 = {c["snapshot_iso3"]: c["code_alpha2"] for c in CI["countries"] if c.get("snapshot_iso3")}
for a2, i3 in ISO3_FB.items(): iso3_to_a2.setdefault(i3, a2)
relief = collections.defaultdict(list)
for r in csv.DictReader(gzip.open(ROOT/"data/bulk/disasters_reliefweb/disasters_reliefweb_affected_country_year_type.csv.gz","rt")):
    code = iso3_to_a2.get(r["affected_country_iso3"])
    if code: relief[code].append(r)
# Factbook gov fields list per country (names only inside; count sealed)
fact = {}
for r in csv.DictReader(open(ROOT/"study/decision_coverage_expansion_2026-12-29/factbook_government_fields.csv")):
    fact[r["summary_name"].lower()] = r
deep = collections.defaultdict(list)
for r in REC["records"]:
    for code in r.get("countries", []): deep[code].append(r)
errors, index_countries, continent_rows = [], [], collections.defaultdict(list)
for c in CI["countries"]:
    code, iso3 = c["code_alpha2"], c.get("snapshot_iso3")
    d = dc[code]
    # indicators: WDI 492 + snapshot 12, all years, missing = absent+labelled
    wdi_vals = {s: v[iso3] for s, v in wdi["values"].items() if iso3 and v.get(iso3)}
    snap_vals = {s: v.get(iso3, {}) for s, v in WS["values"].items() if iso3 and v.get(iso3)}
    proj = sorted(projects.get(code, []), key=lambda p: p.get("boardapprovaldate") or "9999")
    if len(proj) != d["counts"]["wb_projects"]:
        errors.append(f"{code} wb {len(proj)} != {d['counts']['wb_projects']}")
    if len(q4.get(code, [])) != d["counts"]["unsc_q4_2026_votes"]:
        errors.append(f"{code} q4 {len(q4.get(code,[]))} != {d['counts']['unsc_q4_2026_votes']}")
    relief_total = sum(int(r["disaster_country_type_count"]) for r in relief.get(code, []))
    if relief_total != d["reliefweb_rows"]:
        errors.append(f"{code} relief {relief_total} != {d['reliefweb_rows']}")
    frow = fact.get(c["name"].lower()) or fact.get((c.get("snapshot_name") or "").lower())
    sectors = collections.Counter()
    for p in proj:
        for s in p.get("sector") or []: sectors[s.get("Name","unknown")] += 1
    for s in wdi_vals:
        for t in catmap.get(s, {}).get("topics", []): sectors[t] += 1
    shard = {
      "code_alpha2": code, "name": c["name"], "continent": c["continent_primary"],
      "coverage_tier": c["coverage_tier"], "special_focus": c["special_focus"],
      "snapshot_iso3": iso3, "checked_date": "2026-12-30",
      "decision_tier": d["decision_tier"], "expansion_status": d["expansion_status"],
      "deep_records": deep.get(code, []),
      "deep_note": "Deep checked decision records: India + Pakistan only. Empty here = unknown, never 'no decisions happened'." if not deep.get(code) else "Deep checked records inside (full rows).",
      "bulk_counts": {**d["counts"], "wikidata_elections": d["wikidata_elections"],
        "factbook_gov_fields": d["factbook_gov_fields"], "reliefweb_rows": d["reliefweb_rows"]},
      "bulk_by_year": d["by_year"],
      "nc_counts_only_note": "UNGA/UNSC/IPU are NC-quarantine: counts by year only, record text not redistributed (licence).",
      "wb_projects": proj, "unsc_q4_2026_votes": q4.get(code, []),
      "reliefweb_rows_detail": relief.get(code, []),
      "factbook_gov_field_names": (frow["gov_fields"].split(";") if frow else []),
      "wikidata_elections_count": d["wikidata_elections"],
      "indicators_wdi": wdi_vals, "indicators_snapshot12": snap_vals,
      "indicator_series_known": len(wdi_vals),
      "indicator_values_known": sum(len(v) for v in wdi_vals.values()),
      "latest_values": c["latest_values"], "latest_status": c["latest_status"],
      "forecast": fr.get(code, {}), "sectors": dict(sectors.most_common()),
      "unknowns": c.get("unknowns", [])}
    text = json.dumps(shard, ensure_ascii=False, separators=(",",":")) + "\n"
    (OUT/f"{code}.json").write_text(text)
    row = {"code_alpha2": code, "name": c["name"], "continent": c["continent_primary"],
      "decision_tier": d["decision_tier"], "deep_records": len(deep.get(code, [])),
      "wb_projects": len(proj), "indicator_values": shard["indicator_values_known"],
      "shard_bytes": len(text.encode()), "shard_sha256": hashlib.sha256(text.encode()).hexdigest()}
    index_countries.append(row); continent_rows[c["continent_primary"]].append(row)
if errors: raise SystemExit("REFUSED:\n" + "\n".join(errors))
for name, rows in continent_rows.items():
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    payload = {"continent": name, "countries": rows,
      "totals": {"countries": len(rows),
        "deep_records": sum(r["deep_records"] for r in rows),
        "wb_projects": sum(r["wb_projects"] for r in rows),
        "indicator_values": sum(r["indicator_values"] for r in rows),
        "decision_tiers": dict(collections.Counter(r["decision_tier"] for r in rows))},
      "note": "Every country shard carries its full records; open a country for byte-by-byte rows. Unknown labelled, never zero-filled."}
    (OUT/f"continent-{slug}.json").write_text(json.dumps(payload, ensure_ascii=False, separators=(",",":"))+"\n")
index = {"label": "KP26 World Ledger country shards: every record inside named sources, lazy-loaded per country",
  "checked_date": "2026-12-30", "frame_entries": 249, "countries": index_countries,
  "continents": {k: len(v) for k, v in continent_rows.items()},
  "indicator_catalogue": {s: catmap[s] for s in wdi["series_codes"] if s in catmap},
  "snapshot_series": {s: {"name": v["name"], "sector": v["sector"]} for s, v in WS["series"].items()},
  "sources": DC["sources"],
  "bulk_files": [{k: e[k] for k in ("path","source","bucket","licence","sectors","coverage","gap","rows","bytes","sha256","retrieved")} for e in BULK["entries"]],
  "honesty": DC["honesty"]}
(OUT/"index.json").write_text(json.dumps(index, ensure_ascii=False, separators=(",",":"))+"\n")
print("shards", len(index_countries), "continents", len(continent_rows),
  "total_bytes", sum(r["shard_bytes"] for r in index_countries),
  "max_shard", max(index_countries, key=lambda r: r["shard_bytes"]))
