# KP26 World Ledger: all-data integration wave 2 (2026-12-29).
# Author: KEYUR SHAILESHKUMAR PATEL. SPDX-License-Identifier: AGPL-3.0-only
"""Integrate wave-2 staging into licence-segregated buckets and
rebuild data/bulk_index.json provenance. Local only: no push, no OSF.

Buckets: data/bulk/ licence-clear; data/bulk_sa/ CC BY-SA separate;
data/quarantine_nc/ non-commercial only, NOT commercial.
Wave-1 WHO/UNESCO files are replaced by wave-2 reselected files
(provenance note kept in index entries); ILO missing-4 added.
Every stored file <40 MB in wave 2 (wave-1 cap was <50 MB).
Staging manifests are read first and copied (gzip, mtime=0) per
source. Missing staging dirs are reported, never invented.
"""
import gzip
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 40_000_000
RETRIEVED = "2026-12-29"
STAGING = {k: Path.home() / f"workspace/kp26-wave2-staging/wave2{k}"
           for k in "ABCD"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_index():
    return json.loads((ROOT / "data/bulk_index.json").read_text())


def add_file(entries, staging, bucket, source, licence, sectors,
             coverage, denominator, gap, rows, note, dest_name=None):
    staging = Path(staging)
    if not staging.is_file():
        raise SystemExit(f"MISSING staging file: {staging}")
    dest = ROOT / "data" / bucket / source / (dest_name or staging.name)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.name.endswith(".gz") and not staging.name.endswith(".gz"):
        dest.write_bytes(gzip.compress(staging.read_bytes(), 9, mtime=0))
    else:
        shutil.copyfile(staging, dest)
    size = dest.stat().st_size
    if size >= MAX_BYTES and "wave2" in note:
        raise SystemExit(f"wave2 file >=40MB: {dest} {size}")
    entries[:] = [e for e in entries
                  if e["path"] != str(dest.relative_to(ROOT))]
    entries.append({
        "path": str(dest.relative_to(ROOT)), "source": source,
        "bucket": bucket, "licence": licence, "sectors": sectors,
        "coverage": coverage, "denominator": denominator, "gap": gap,
        "rows": rows, "note": note, "bytes": size,
        "sha256": sha256(dest), "retrieved": RETRIEVED,
        "staging_origin": str(staging),
        "commercial_redistribution": bucket == "bulk"})
    return dest


def manifest_copy(entries, staging_dir, bucket, source, licence,
                  sectors, coverage, denominator, gap, tag):
    m = Path(staging_dir) / "manifest.json"
    if m.is_file():
        add_file(entries, m, bucket, source, licence, sectors, coverage,
                 denominator, gap, None,
                 f"wave2 staging manifest copy ({tag})",
                 dest_name=f"manifest_wave2{tag}.json.gz")


def integrate_b(entries):
    base = STAGING["B"]
    man = json.loads((base / "manifest.json").read_text())
    out = base / "out"
    rows = {Path(o["path"]).name: o["data_rows_excl_header"]
            for o in man["outputs"]}
    # FAO FAOSTAT CC BY: 67/69 domains streamed, 10 core retained.
    cov = ("67 of 69 catalogue domains streamed ok (168,227,918 rows, "
           "167,590,766 non-null values, years 1947-2100 incl. "
           "projections >2026 labelled); core values retained for 10 "
           "domains (CAHD,CP,ET,FS,MDDW,OA,PP,QI,RL,SUA); other "
           "domains as country-year-domain summary "
           "(567,315 rows); catalogue 69 rows")
    den = "69 FAOSTAT catalogue domains"
    gap = ("GT+EM refused (PRIMAP-hist CC BY-NC-SA third-party); "
           "non-core streamed domains retained as summary counts "
           "only, raw zips not stored (sha256 in manifest); "
           "per-domain third-party metadata check owed before "
           "frozen redistribution; survey domains without Area/Year "
           "have no country-year summary; OA to 2100 / GLE to 2050 "
           "are projections, not observations; SDGB future-dated "
           "DateUpdate 2027-02-28 anomaly flagged")
    lic = ("CC BY 4.0 (FAO Statistical Database Terms of Use, with "
           "additional terms; third-party exceptions possible per "
           "domain metadata)")
    sec = ["food", "climate", "water", "economy", "demographics"]
    for name in sorted(rows):
        if name.startswith("fao_"):
            add_file(entries, out / name, "bulk", "fao_faostat", lic,
                     sec, cov, den, gap, rows[name],
                     "wave2 FAO core/summary/catalogue values")
    manifest_copy(entries, base, "bulk", "fao_faostat", lic, sec, cov,
                  den, gap, "b")
    # WFP CC BY-IGO aggregate complete 1990-2026 (replaces wave1 ref-only)
    cov = ("37 yearly files 1990-2026 complete: 4,723,336 rows "
           "streamed, 99 countries, 1990-01-15..2026-12-15; "
           "country-year-commodity aggregate 32,369 rows; reference "
           "commodities 1,218 / currencies 128 / markets 11,573")
    den = "37 yearly files 1990-2026 + 3 reference files"
    gap = ("WFP-monitored countries/markets only, not 249 frame; "
           "2026 year-to-date at retrieval; unweighted mean across "
           "market-month observations, no median")
    lic = "CC BY-IGO (WFP via HDX)"
    sec = ["food", "economy"]
    for name, dest in [
            ("wfp_country_year_commodity_aggregate.csv.gz", None),
            ("wfp_ref_wfp_commodities_global.csv.gz",
             "wfp_commodities.csv.gz"),
            ("wfp_ref_wfp_currencies_global.csv.gz",
             "wfp_currencies.csv.gz"),
            ("wfp_ref_wfp_markets_global.csv.gz", "wfp_markets.csv.gz")]:
        add_file(entries, out / name, "bulk", "wfp_food_prices", lic,
                 sec, cov, den, gap, rows[name],
                 "wave2 WFP aggregate/reference (replaces wave1 "
                 "reference-only; provenance: wave1 aggregate was "
                 "incomplete, stream killed at 2005)", dest_name=dest)
    # drop stale wave1 wfp manifest entry file remains; update its meta
    for e in entries:
        if e["source"] == "wfp_food_prices" and \
                "manifest_wave_f" in e["path"]:
            e.update(coverage=cov, denominator=den, gap=gap,
                     licence=lic, sectors=sec)
    manifest_copy(entries, base, "bulk", "wfp_food_prices", lic, sec,
                  cov, den, gap, "b")
    # GDELT sample aggregate 48 days (adds to wave1 norm aggregates)
    cov = ("Wave1 norm aggregates (1979-2026) + wave2 sample: 48 "
           "sampled days (15th Jan/Apr/Jul/Oct 2015-2026), "
           "6,777,269 events sampled, aggregate 370,199 rows by "
           "sample-date x ActionGeo country (FIPS) x EventCode; "
           "175,734 missing action country; 250 FIPS codes")
    den = ("48 sampled days of 4,383 days 2015-2026 = 1.095% of "
           "days; NOT full population, no extrapolation")
    gap = ("Sample only, seasonal/weekday bias possible; "
           "machine-coded signal, never fact alone; FIPS codes "
           "need ISO/249 mapping; pre-2015 not sampled; licence "
           "text not re-read wave2 (primary page HTTP 403), "
           "aggregate counts only")
    lic = "Unrestricted with citation (GDELT terms)"
    sec = ["conflict", "culture", "technology"]
    name = "gdelt_sample_country_year_eventcode_aggregate.csv.gz"
    add_file(entries, out / name, "bulk", "gdelt", lic, sec, cov, den,
             gap, rows[name], "wave2 GDELT 48-day sample aggregate")
    for e in entries:
        if e["source"] == "gdelt" and "manifest_wave2" not in e["path"]:
            e.update(coverage=cov, denominator=den, gap=gap)
    manifest_copy(entries, base, "bulk", "gdelt", lic, sec, cov, den,
                  gap, "b")
    # EIA public domain INTL
    cov = ("INTL bulk: 82,023 series catalogued (78,586 annual / "
           "1,897 monthly / 1,540 quarterly); annual values retained "
           "3,468,686 rows, years from 1949")
    den = ("INTL bulk only; other EIA bulk categories not "
           "downloaded; bulk directory listing HTTP 403 so full "
           "catalogue denominator not enumerated")
    gap = ("Annual-frequency values only; monthly/quarterly "
           "catalogued, values not retained; country in series "
           "id/name as published, 249 mapping owed; licence page "
           "HTTP 403 direct, text read via fetched page; no "
           "circumvention")
    lic = ("Public domain (US government EIA, acknowledgment "
           "requested; protected third-party materials excluded)")
    sec = ["energy", "climate", "economy"]
    for name in ("eia_intl_annual_values.csv.gz",
                 "eia_intl_series_catalogue.csv.gz"):
        add_file(entries, out / name, "bulk", "eia_intl", lic, sec,
                 cov, den, gap, rows[name], "wave2 EIA INTL values")
    manifest_copy(entries, base, "bulk", "eia_intl", lic, sec, cov,
                  den, gap, "b")
    # CHIRPS CC0 sampled
    cov = ("67 files sampled (44 annual 1981-2024 + 23 monthly "
           "2025-01..2026-11): country-year annual precip sampled "
           "0.5deg, 7,912 rows, 172 countries with sampled cells "
           "of 242 NE50m; 2026 Jan-Nov PARTIAL")
    den = "67 CHIRPS v2.0 files, 200 sampled centre rows each"
    gap = ("50S-50N only, north-of-50N absent/truncated, small "
           "islands may have zero cells; sampled-row unweighted "
           "cell mean, not area/population-weighted national "
           "rainfall; annual ends 2024, 2025 from monthly, 2026 "
           "partial; v2 CC0 used, v3 CC BY not used")
    lic = "CC0 / public-domain waiver (CHIRPS v2.0, UCSB CHC)"
    sec = ["climate", "water", "food"]
    name = "chirps_country_year_annual_precip_sampled05deg.csv.gz"
    add_file(entries, out / name, "bulk", "chirps", lic, sec, cov,
             den, gap, rows[name], "wave2 CHIRPS sampled aggregate")
    manifest_copy(entries, base, "bulk", "chirps", lic, sec, cov, den,
                  gap, "b")
    return man


def _check_staging_hash(path, expected):
    if expected and sha256(Path(path)) != expected:
        raise SystemExit(f"staging sha256 mismatch: {path}")


def integrate_a(entries):
    base = STAGING["A"]
    man = json.loads((base / "manifest.json").read_text())
    # domain -> (source, bucket, sectors)
    route = {
        "religion": ("religion_cia_factbook", "bulk", ["religion"]),
        "sport": ("sport_olympic", "bulk", ["sport", "culture"]),
        "disasters": ("disasters_reliefweb", "bulk",
                      ["disasters", "climate"]),
        "space": ("space_gcat", "bulk", ["space", "technology"]),
        "cyber (NC)": ("cyber_eurepoc", "quarantine_nc", ["cyber"]),
        "cyber": ("cyber_cisa_kev", "bulk", ["cyber", "technology"]),
    }
    for src in man["sources"]:
        source, bucket, sectors = route[src["domain"]]
        lic = src["licence"]
        if bucket == "quarantine_nc":
            lic += " - NON-COMMERCIAL only, NOT for commercial redistribution"
        cov = (f"{src['source']}; stats {json.dumps(src['stats'], sort_keys=True)}")
        den = f"staging manifest denominator/stats for {src['domain']}"
        gap = "; ".join(src["gaps"])
        for out in src["outputs"]:
            _check_staging_hash(base / out["path"], out["sha256"])
            add_file(entries, base / out["path"], bucket, source, lic,
                     sectors, cov, den, gap,
                     out["data_rows_excl_header"],
                     "wave2A aggregate (licence-segregated)")
        ev = src.get("licence_evidence")
        if ev and (base / ev).is_file():
            add_file(entries, base / ev, bucket, source, lic, sectors,
                     cov, den, gap, None,
                     "wave2A licence evidence",
                     dest_name=Path(ev).name + ".gz")
        manifest_copy(entries, base, bucket, source, lic, sectors,
                      cov, den, gap, "a")
    return man


def integrate_c(entries):
    base = STAGING["C"]
    man = json.loads((base / "manifest.json").read_text())
    outs = {Path(o["path"]).name: o for o in man["outputs"]}
    for o in man["outputs"]:
        _check_staging_hash(o["path"], o["sha256"])
    who, uis, ilo = man["sources"]
    # WHO replaces wave-1 file (both-sex headline 32).
    cov = (f"32 both-sex headline indicators of 3,099 catalogue; "
           f"{who['totals']['rows']:,} rows; {who['totals']['geo_units']} "
           f"geo units; years {who['totals']['year_min']}-"
           f"{who['totals']['year_max']} (values beyond 2026 are "
           f"projections as published, not observations); filter: "
           f"{who['filter']}")
    gap = "; ".join(who["gaps"])
    add_file(entries, base / "out/who_gho_headline32_bothsex.csv.gz",
             "bulk", "who_gho", who["licence"], ["health", "water"],
             cov, "3,099 GHO catalogue indicators; 32 selected", gap,
             outs["who_gho_headline32_bothsex.csv.gz"]
             ["data_rows_excl_header"],
             "wave2C WHO both-sex headline REPLACES wave-1 who_gho.csv.gz "
             "(wave-1 had proxies/zero-country indicators; provenance in "
             "manifest_wave2c)",
             dest_name="who_gho.csv.gz")
    for e in entries:
        if e["source"] == "who_gho" and "manifest_wave_b" in e["path"]:
            e.update(coverage=cov, gap=gap, licence=who["licence"])
    manifest_copy(entries, base, "bulk", "who_gho", who["licence"],
                  ["health", "water"], cov,
                  "3,099 GHO catalogue indicators; 32 selected", gap, "c")
    # UNESCO UIS SA replaces wave-1 file, stays in bulk_sa.
    cov = (f"20 both-sex indicators of 5,556 catalogue; "
           f"{uis['totals']['rows']:,} rows (77,567 NATIONAL / 109,040 "
           f"REGIONAL); {uis['totals']['geo_units']} geo units; years "
           f"{uis['totals']['year_min']}-{uis['totals']['year_max']}; "
           f"data version {uis['data_version']}")
    gap = "; ".join(uis["gaps"])
    add_file(entries, base / "out/unesco_uis_bothsex20_sa.csv.gz",
             "bulk_sa", "unesco_uis", uis["licence"],
             ["education", "technology", "culture"], cov,
             "5,556 UIS catalogue indicators; 20 selected", gap,
             outs["unesco_uis_bothsex20_sa.csv.gz"]
             ["data_rows_excl_header"],
             "wave2C UNESCO UIS both-sex REPLACES wave-1 unesco_uis.csv.gz "
             "in bulk_sa ShareAlike layer (wave-1 skewed male/parity)",
             dest_name="unesco_uis.csv.gz")
    for e in entries:
        if e["source"] == "unesco_uis" and "manifest_wave_b" in e["path"]:
            e.update(coverage=cov, gap=gap, licence=uis["licence"])
    manifest_copy(entries, base, "bulk_sa", "unesco_uis",
                  uis["licence"], ["education", "technology", "culture"],
                  cov, "5,556 UIS catalogue indicators; 20 selected",
                  gap, "c")
    # ILO missing-4 added to wave-1 11 = 15/15 chosen.
    cov = ("15 of 15 chosen ILOSTAT indicators (wave-1 11: 2,291,828 "
           "rows, 321 geo codes, 1946-2026; wave2C missing-4 "
           "ILR_TUMT_NOC_RT_A, ILR_CBCT_NOC_RT_A, EAR_INEE_CUR_NB_A, "
           f"HOW_UEES_SEX_NB_A: {ilo['totals']['rows']:,} rows, "
           f"{ilo['totals']['geo_units']} geo units, "
           f"{ilo['totals']['year_min']}-{ilo['totals']['year_max']})")
    gap = "; ".join(ilo["gaps"])
    add_file(entries, base / "out/ilo_missing4.csv.gz", "bulk",
             "ilo_ilostat", ilo["licence"], ["economy", "education"],
             cov, "15 chosen ILOSTAT indicators", gap,
             outs["ilo_missing4.csv.gz"]["data_rows_excl_header"],
             "wave2C ILO missing-4 added (completes 15/15 chosen)")
    for e in entries:
        if e["source"] == "ilo_ilostat" and "ilo_missing4" not in e["path"] \
                and "manifest_wave2c" not in e["path"]:
            e.update(coverage=cov, denominator="15 chosen ILOSTAT indicators",
                     gap=gap)
    manifest_copy(entries, base, "bulk", "ilo_ilostat", ilo["licence"],
                  ["economy", "education"], cov,
                  "15 chosen ILOSTAT indicators", gap, "c")
    return man


def integrate_d(entries):
    entries[:] = [e for e in entries
                  if not e["source"].startswith("dec2026_records")]
    base = STAGING["D"]
    man = json.loads((base / "manifest.json").read_text())
    for o in man["outputs"]:
        _check_staging_hash(base / o["path"], o["sha256"])
    # Licence clearance doc is a document, not bulk data.
    dest = ROOT / "docs/LICENCE_CLEARANCE.md"
    dest.write_bytes((base / "licence_clearance.md").read_bytes())
    checks = man["dec2026_records_check"]
    routes = {
        "unga_dec_2026_verified_sittings_partial.csv": (
            "quarantine_nc", "dec2026_records_nc", ["law", "treaties"],
            "Copyright United Nations, non-commercial with attribution - "
            "NON-COMMERCIAL only, NOT for commercial redistribution",
            checks["unga"]["verdict"] + "; " + checks["unga"]["dec2026_evidence"],
            checks["unga"]["gap"]),
        "unsc_resolutions_2830_2847_oct_dec_2026.csv": (
            "quarantine_nc", "dec2026_records_nc", ["conflict", "law"],
            "UN Library NC-with-attribution for votes; resolution facts "
            "link-and-summarise - NON-COMMERCIAL only, NOT for commercial "
            "redistribution",
            checks["unsc"]["verdict"] + "; " + checks["unsc"]["evidence"],
            checks["unsc"]["gap"]),
        "ucdp_downloads_listing_2026-12-29.csv": (
            "bulk", "dec2026_records", ["conflict"],
            "CC BY 4.0 (UCDP, cite per-dataset publications)",
            checks["ucdp"]["verdict"] + "; " + checks["ucdp"]["evidence"],
            checks["ucdp"]["gap"]),
        "ember_monthly_2026_rows_by_month.csv": (
            "bulk", "dec2026_records", ["energy", "climate"],
            "CC BY 4.0 (Ember)",
            checks["ember"]["verdict"] + "; " + checks["ember"]["evidence"],
            checks["ember"]["gap"]),
        "wb_tier2_databank_glossary_sample.csv": (
            "bulk", "dec2026_records", ["economy"],
            "World Bank dataset terms (conditional, see "
            "docs/LICENCE_CLEARANCE.md)",
            man["licence_clearance"]["verdicts"]["world_bank_tier2"],
            "Sample-verified only (13/16 programmes); not series-by-series "
            "for all 206 tier-2 series"),
    }
    rows = {Path(o["path"]).name: o["data_rows_excl_header"]
            for o in man["outputs"]}
    for name, (bucket, source, sectors, lic, cov, gap) in routes.items():
        add_file(entries, base / "aggregates" / name, bucket, source,
                 lic, sectors, cov,
                 "Dec-2026 records check 2026-12-29 (wave2D manifest)",
                 gap, rows[name],
                 "wave2D Dec-2026 aggregate (licence-segregated)",
                 dest_name=name + ".gz")
    manifest_copy(entries, base, "bulk", "dec2026_records",
                  "Mixed per file - see each entry licence",
                  ["economy"], "wave2D manifest copy",
                  "Dec-2026 records check", "; ".join(man["honesty"]), "d")
    return man


def main():
    index = load_index()
    entries = index["entries"]
    present = {}
    for k, p in STAGING.items():
        present[k] = p.exists()
        print(f"staging wave2{k}: {'present ' + str(p) if p.exists() else 'MISSING'}")
    if present["B"]:
        integrate_b(entries)
    for k in "ACD":
        if present[k]:
            handler = globals().get(f"integrate_{k.lower()}")
            if handler is None:
                raise SystemExit(
                    f"wave2{k} present but no handler - read its "
                    "manifest and add explicit licence mapping first")
            handler(entries)
    entries.sort(key=lambda e: e["path"])
    totals = {}
    for e in entries:
        t = totals.setdefault(e["bucket"], {"files": 0, "bytes": 0})
        t["files"] += 1
        t["bytes"] += e["bytes"]
    index.update({
        "label": "KP26 World Ledger bulk provenance graph, waves 1+2 "
                 "(value file -> source, licence, hash, retrieved)",
        "integrated": RETRIEVED,
        "wave2_staging_present": present,
        "totals_by_bucket": totals,
        "total_files": len(entries),
        "total_bytes": sum(e["bytes"] for e in entries),
        "sources": sorted({e["source"] for e in entries}),
        "entries": entries,
        "honesty": "Coverage/gap text is from staging manifests "
                   "(wave1 /tmp/wl-wave-{a..f}, wave2 /tmp/wave2{A..D}; "
                   "copies stored per source). Conditional licences "
                   "flagged per entry must be rechecked before frozen "
                   "or commercial redistribution. NC quarantine is "
                   "never commercial; SA stays ShareAlike. Refused "
                   "sources are link-only in docs/REFUSALS.md. "
                   "Missing staging is reported in "
                   "wave2_staging_present, never invented."})
    (ROOT / "data/bulk_index.json").write_text(
        json.dumps(index, indent=1, ensure_ascii=False) + "\n")
    print(f"bulk_index entries={len(entries)} "
          f"bytes={index['total_bytes']} totals={totals} "
          f"sources={len(index['sources'])}")


if __name__ == "__main__":
    main()
