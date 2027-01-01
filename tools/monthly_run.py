# KP26 World Ledger: the monthly data run.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
"""One command per step of the registered monthly schedule.

  python3 tools/monthly_run.py fetch     days 1 to 3: read the sources
  python3 tools/monthly_run.py seal      day 10: completeness, checks, seal
  python3 tools/monthly_run.py status    what this month has so far
  python3 tools/monthly_run.py verify    restore every month and compare

The month is always the month of today (UTC). There is no option for another
one: a missed month is published as a gap and never filled in later.

fetch reads, from the World Bank only (CC BY 4.0, checked per series on every
run): the 12 country-page series from 1960 to this year, the other series of
the app for the last ten years, and the projects with a board date since 2025. It
compares every value with the month before and writes
  data/monthly/YYYY-MM/month.json.kp26   exact pack of everything read
  data/monthly/YYYY-MM/summary.json      counts, changes, gaps
  app/monthly/additions.json             what the app shows on top of its files
Older sealed files (data/world_snapshot.json, app/shards, studies) are inputs
and are never changed.
"""
import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "src"))
import ingest_world_snapshot as wb  # noqa: E402

MONTHLY = ROOT / "data" / "monthly"
ADDITIONS = ROOT / "app" / "monthly" / "additions.json"
SHARDS = ROOT / "app" / "shards"
FIRST_MONTH = "2027-01"
RECENT_YEARS = 10
PROJECTS_API = "https://search.worldbank.org/api/v3/projects"
PROJECTS_SINCE = "2025-01-01"  # the files in app/shards end in 2024
PROJECT_FIELDS = ("id,project_name,boardapprovaldate,status,sector,totalamt,"
                  "curr_total_commitment,countrycode,parentprojid")
LICENCE = "CC BY-4.0"
AGENT = os.environ.get("KP26_AGENT", "KP26-World-Ledger/monthly "
                       "(+https://github.com/keyur140/kp26-world-ledger)")


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def dump(path, value, indent=1):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=indent,
                               separators=None if indent else (",", ":")) + "\n",
                    encoding="utf-8")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def months_between(first, last):
    """Every month from first to last, both included."""
    y, m = map(int, first.split("-"))
    out = []
    while f"{y}-{m:02d}" <= last:
        out.append(f"{y}-{m:02d}")
        y, m = (y, m + 1) if m < 12 else (y + 1, 1)
    return out


def done_months():
    return sorted(p.parent.name for p in MONTHLY.glob("*/summary.json"))


def missed_months(month):
    have = set(done_months())
    return [m for m in months_between(FIRST_MONTH, month)
            if m != month and m not in have]


def frame():
    """World Bank code to frame code, for the 215 joined countries."""
    index = load(ROOT / "data" / "country_index.json")
    return {c["snapshot_iso3"]: c["code_alpha2"]
            for c in index["countries"] if c["snapshot_iso3"]}


# ---- licence ---------------------------------------------------------------

def licence_gate(codes):
    """The World Bank states a licence for every series: read it each run."""
    said = {}
    page = 1
    while True:
        reply = wb.fetch_json(f"{wb.API}/sources/2/series/all/metatypes/"
                              f"License_Type/metadata?format=json"
                              f"&per_page=5000&page={page}")
        for v in reply["source"][0]["concept"][0]["variable"]:
            said[v["id"]] = v["metatype"][0]["value"]
        if page >= int(reply.get("pages", 1)):
            break
        page += 1
    _, rows = wb.fetch_all_pages(f"{wb.API}/source/2/indicator?format=json"
                                 "&per_page=2000")
    origin = {r["id"]: r.get("sourceOrganization", "") for r in rows}
    refused = {}
    for code in codes:
        if code not in origin:
            refused[code] = "no longer in the World Bank's list"
        elif said.get(code) != LICENCE:
            refused[code] = f"licence is now {said.get(code) or 'not stated'}"
        elif not wb.gate_passes(origin[code]):
            refused[code] = "first source is not the World Bank or a country"
    return refused


# ---- reading ---------------------------------------------------------------

def read_series(codes, years, iso2_to_iso3):
    """Several series in one request: code -> iso3 -> year -> value."""
    header, rows = wb.fetch_all_pages(
        f"{wb.API}/country/all/indicator/{';'.join(codes)}?source=2"
        f"&format=json&date={years[0]}:{years[1]}&per_page=30000")
    values = {code: {} for code in codes}
    seen = set()
    for row in rows:
        code = row["indicator"]["id"]
        seen.add(code)
        iso = row.get("countryiso3code") or iso2_to_iso3.get(
            (row.get("country") or {}).get("id", ""), "")
        if iso and row.get("value") is not None:
            values[code].setdefault(iso, {})[
                str(int(row["date"]))] = row["value"]
    if len(rows) != int(header["total"]) or seen != set(codes):
        raise RuntimeError(f"{len(rows)} of {header['total']} rows, without "
                           f"{sorted(set(codes) - seen)}")
    print(f"{codes[0]} to {codes[-1]}: {len(rows)} rows", flush=True)
    return header.get("lastupdated"), {
        code: {iso: dict(sorted(per[iso].items())) for iso in sorted(per)}
        for code, per in values.items()}


def project_row(p):
    """One project in the form of the rows in app/shards."""
    amounts = [int(float(p[k])) for k in ("totalamt", "curr_total_commitment")
               if p.get(k)]
    sectors = {x["sector_name"]: None
               for m in p.get("major_sectors") or []
               for x in m["major_sector"].get("sectors") or []}
    row = {"id": p["id"], "project_name": p["project_name"],
           "boardapprovaldate": p["boardapprovaldate"][:10],
           "status": p["status"],
           "sector": [{"Name": name} for name in sectors],
           "url": "https://projects.worldbank.org/en/projects-operations/"
                  "project-detail/" + p["id"]}
    if amounts:
        row["totalcommamt"] = f"{max(amounts):,}"
    if p.get("parentprojid"):
        row["parent"] = p["parentprojid"]
    return {**row, "countries": p["countrycode"]}


def read_projects(today):
    """Projects with a board date since PROJECTS_SINCE, newest first."""
    found, start, total = {}, 0, 1
    while start < total:
        reply = wb.fetch_json(
            f"{PROJECTS_API}?format=json&fl={PROJECT_FIELDS}&rows=500"
            f"&os={start}&strdate={PROJECTS_SINCE}&enddate={today}")
        total = int(reply["total"])
        found.update(reply["projects"])
        start += 500
    if len(found) != total or not found:
        raise RuntimeError(f"projects: {len(found)} read, {total} announced")
    rows = [project_row(p) for p in found.values()]
    for row in rows:
        if not PROJECTS_SINCE <= row["boardapprovaldate"] <= today:
            raise RuntimeError(f"project {row['id']}: date outside the query")
    return sorted(rows, key=lambda p: (p["boardapprovaldate"], p["id"]),
                  reverse=True)


# ---- comparing -------------------------------------------------------------

def series_view(raw, countries):
    """code -> country -> year -> value, for the countries of the frame."""
    both = {**raw["recent"], **raw["snapshot"]["values"]}
    return {code: {cc: per[iso] for iso, cc in countries.items() if iso in per}
            for code, per in both.items()}


def view_before(countries, month):
    """The month before; for the first month, the files of the app."""
    earlier = [m for m in done_months() if m < month]
    if earlier:
        return earlier[-1], series_view(unpack(earlier[-1]), countries)
    return ("the data the app was published with",
            app_view(countries, "indicators_wdi"))


def app_view(countries, part):
    out = {}
    for cc in countries.values():
        for code, per in load(SHARDS / f"{cc}.json")[part].items():
            out.setdefault(code, {})[cc] = per
    return out


def same(a, b):
    """The World Bank's service writes one number in more than one way
    (3.88566616879113e+16 and 38856661687911300; 14 or 15 digits). Equal to
    12 digits is the same value, not a revision."""
    return a == b or (None not in (a, b)
                      and math.isclose(a, b, rel_tol=1e-12, abs_tol=0.0))


def compare(now, before, first_year):
    """New, revised and withdrawn values. first_year(code): both sides have
    been read from that year on."""
    changes = []
    for code in now:
        start = first_year(code)
        for cc in sorted(set(now[code]) | set(before.get(code, {}))):
            a = before.get(code, {}).get(cc, {})
            b = now[code].get(cc, {})
            for year in sorted(set(a) | set(b)):
                if int(year) >= start and not same(a.get(year), b.get(year)):
                    changes.append([code, cc, int(year),
                                    a.get(year), b.get(year)])
    return changes


def latest_values(now, series):
    out = {}
    for code in series:
        for cc, per in now[code].items():
            if per:
                year = max(per, key=int)
                out.setdefault(cc, {})[code] = {"year": int(year),
                                                "value": per[year]}
    return out


# ---- packing ---------------------------------------------------------------

def pack(raw, retrieved):
    data = json.dumps(raw, ensure_ascii=False,
                      separators=(",", ":")).encode("utf-8")
    blob, header = wb.pack_container(data, retrieved, "month.json")
    if wb.restore_container(blob)[0] != data:
        raise SystemExit("REFUSED: the pack does not restore exactly")
    return blob, header


def unpack(month):
    blob = (MONTHLY / month / "month.json.kp26").read_bytes()
    return json.loads(wb.restore_container(blob)[0])


# ---- steps -----------------------------------------------------------------

def fetch(now_utc):
    month, today = f"{now_utc:%Y-%m}", f"{now_utc:%Y-%m-%d}"
    wb.AGENT = AGENT
    wb.check_registry_gate()
    folder = MONTHLY / month
    if (folder / "summary.json").exists():
        raise SystemExit(f"{month} has been read already "
                         f"({load(folder / 'summary.json')['retrieved']})")
    year = now_utc.year
    catalogue = load(SHARDS / "index.json")["indicator_catalogue"]
    refused = licence_gate(catalogue)
    # A country-page series that fails the gate stops the month: the page
    # would otherwise mix two dates without saying so.
    if set(refused) & set(wb.SERIES):
        raise SystemExit(f"REFUSED: {refused}")
    wb.YEARS = (1960, year)
    snapshot = wb.build_snapshot(today)
    snapshot["status"] = "public"
    iso2 = {e["iso2"]: e["iso3"] for e in snapshot["entities"] if e["iso2"]}
    recent_from = year - RECENT_YEARS + 1
    codes = [c for c in catalogue if c not in wb.SERIES and c not in refused]
    groups = [codes[i:i + 10] for i in range(0, len(codes), 10)]
    with ThreadPoolExecutor(3) as pool:  # three at a time: polite to the API
        read = list(pool.map(
            lambda g: read_series(g, (recent_from, year), iso2), groups))
    updated = sorted({u for u, _ in read if u} | {
        s["api_last_updated"] for s in snapshot["series"].values()})
    raw = {"month": month, "retrieved": today, "snapshot": snapshot,
           "recent_from": recent_from,
           "recent": {c: v for _, part in read for c, v in part.items()}, "projects": []}
    gaps = []
    try:
        raw["projects"] = read_projects(today)
    except Exception as exc:  # stated as a gap, the rest of the month stands
        gaps.append(f"World Bank projects could not be read: {exc}")
        print("GAP", gaps[-1])

    countries = frame()
    now = series_view(raw, countries)
    before_name, before = view_before(countries, month)
    changes = compare(now, before,
                      lambda c: 1960 if c in wb.SERIES else recent_from)
    # What the app adds to its country files. The 12 country-page series
    # stand in two parts of a file, so both are brought to the same values.
    on_top = {}
    for part, codes in (("indicators_wdi", list(now)),
                        ("indicators_snapshot12", list(wb.SERIES))):
        for code, cc, y, _, value in compare(
                {c: now[c] for c in codes}, app_view(countries, part),
                lambda c: 1960 if c in wb.SERIES else recent_from):
            on_top.setdefault(cc, {}).setdefault(code, {})[str(y)] = value
    projects = {}
    for p in raw["projects"]:
        for cc in p["countries"]:
            projects.setdefault(cc, []).append(
                {k: v for k, v in p.items() if k != "countries"})
    known = {c["code_alpha2"] for c in load(
        ROOT / "data" / "country_index.json")["countries"]}
    # New = in the app neither through its country files nor the month before.
    old_ids = {p["id"] for cc in known
               for p in load(SHARDS / f"{cc}.json")["wb_projects"]}
    if before_name in done_months():
        old_ids |= {p["id"] for p in unpack(before_name)["projects"]}

    blob, header = pack(raw, today)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "month.json.kp26").write_bytes(blob)
    dump(ADDITIONS, {
        "month": month, "retrieved": today,
        "source": "World Bank, World Development Indicators and Projects, "
                  "CC BY 4.0", "recent_from": recent_from,
        "series": on_top,
        "projects": {cc: rows for cc, rows in sorted(projects.items())
                     if cc in known}}, indent=None)
    dump(folder / "summary.json", {
        "month": month, "retrieved": today,
        "source": "World Bank (CC BY 4.0, licence read per series)",
        "source_last_updated": updated,
        "compared_with": before_name,
        "series_read": len(now), "series_refused": refused,
        "series_without_recent_value": sorted(
            c for c, v in raw["recent"].items() if not v),
        "values_read": sum(len(per) for c in now.values()
                           for per in c.values()),
        "countries_with_values": len({cc for c in now.values() for cc in c}),
        "new_values": sum(1 for c in changes if c[3] is None),
        "revised_values": sum(1 for c in changes
                              if None not in (c[3], c[4])),
        "withdrawn_values": sum(1 for c in changes if c[4] is None),
        "projects_since": PROJECTS_SINCE,
        "projects_read": len(raw["projects"]),
        "projects_by_status": dict(Counter(
            p["status"] for p in raw["projects"])),
        "projects_on_country_pages": len({
            p["id"] for cc in known for p in projects.get(cc, [])}),
        "projects_new": len({p["id"] for p in raw["projects"]} - old_ids),
        "projects_outside_frame": sorted(set(projects) - known),
        "gaps": gaps, "missed_months": missed_months(month),
        "additions_sha256": sha(ADDITIONS),
        "pack": {"file": "month.json.kp26", "bytes": len(blob),
                 "sha256_restored": header["sha256"],
                 "merkle_root_sha256": header["merkle_root_sha256"]},
        "latest": latest_values(now, wb.SERIES)})
    renew(month)
    # The read changes files that the newest seal names (sw.js, the storage
    # pages). A seal of its own keeps "the newest seal fits the files" true
    # between day 1 and day 10; the seal of day 10 follows it in the chain.
    chain(f"{month}-fetch", [*folder.iterdir(), ADDITIONS],
          f"Monthly read {month}, made {today} by tools/monthly_run.py. "
          f"Data read {today}. The seal of the month follows on day 10.")
    print(f"READ {month}")
    status(month)


def renew(name):
    """Put the new data into the app: new offline version, app data, sums."""
    sw = ROOT / "sw.js"
    text, n = re.subn(
        r"kp26-world-ledger-\d{4}-\d{2}-v(\d+)",
        lambda m: f"kp26-world-ledger-{name}-v{int(m[1]) + 1}",
        sw.read_text(encoding="utf-8"), count=1)
    if n != 1:
        raise SystemExit("sw.js: version not found")
    sw.write_text(text, encoding="utf-8")
    for tool in ("measure_storage.py", "build_app_data.py", "sums.py"):
        subprocess.run([sys.executable, f"tools/{tool}"], cwd=ROOT,
                       check=True, stdout=subprocess.DEVNULL)


def completeness(now_utc):
    """H1: numerator and denominator, whatever the value."""
    records = load(ROOT / "data" / "records.json")["records"]
    since = f"{now_utc.year - 1}-{now_utc:%m-%d}"
    today = f"{now_utc:%Y-%m-%d}"
    # A decision of the period: its own year and the date of its source.
    dated = [r for r in records if r["ledger_kind"] == "decision"
             and r["year_start"] >= now_utc.year - 1
             and since < (r.get("source_date") or "") <= today]
    covered = sorted({c for r in dated for c in r["countries"]})
    frame_n = len(load(ROOT / "data" / "countries.json")["countries"])
    return {"period": [since, today], "countries_with_decision": covered,
            "numerator": len(covered), "denominator": frame_n,
            "share_pct": round(100 * len(covered) / frame_n, 2),
            "decisions": [r["id"] for r in dated]}


def claim_lines():
    """H3: every published checker line resolves to source, label and date."""
    data = load(ROOT / "data" / "records.json")
    sources = {s["id"] for s in data["sources"]}
    ids = {r["id"] for r in data["records"]}
    lines = data["open_checker"]["claim_lines"]
    orphans = [c.get("id") for c in lines if not (
        c.get("id") and c.get("claim_type") and c.get("checked_date")
        and c.get("source_ids") and set(c["source_ids"]) <= sources
        and c.get("record_ids") and set(c["record_ids"]) <= ids)]
    return {"published": len(lines), "resolving": len(lines) - len(orphans),
            "orphans": orphans}


def chain(name, added, note, month=None):
    """The next seal in the chain, for the files as they are now."""
    last = (ROOT / "snapshots" / "LATEST").read_text().strip()
    prev = load(ROOT / "snapshots" / last / "MANIFEST.json")
    if last == name:
        raise SystemExit(f"seal {name} exists already")
    files = set(prev["files"]) | {str(p.relative_to(ROOT)) for p in added}
    manifest = {k: v for k, v in prev.items() if k != "manifest_sha256"}
    manifest.update(
        month=month or name,
        files={f: sha(ROOT / f) for f in sorted(files)},
        previous_seal=last, previous_manifest_sha256=prev["manifest_sha256"],
        note=note)
    manifest["manifest_sha256"] = hashlib.sha256(
        json.dumps(manifest, sort_keys=True).encode()).hexdigest()
    dump(ROOT / "snapshots" / name / "MANIFEST.json", manifest)
    (ROOT / "snapshots" / "LATEST").write_text(name + "\n")
    subprocess.run([sys.executable, "tools/sums.py"], cwd=ROOT, check=True,
                   stdout=subprocess.DEVNULL)
    return manifest["manifest_sha256"]


def seal(now_utc):
    month, today = f"{now_utc:%Y-%m}", f"{now_utc:%Y-%m-%d}"
    folder, out = MONTHLY / month, ROOT / "snapshots" / month
    if (out / "MANIFEST.json").exists():
        raise SystemExit(f"{month} is sealed already")
    have = (folder / "summary.json").exists()
    summary = load(folder / "summary.json") if have else None
    if have:
        verify(month)
    forecasts = load(ROOT / "data" / "forecast_report.json")
    h1, h3 = completeness(now_utc), claim_lines()
    if h3["orphans"]:
        print("PROTOCOL DEVIATION: orphan claim lines", h3["orphans"])
    result = {
        "month": month, "sealed": today, "data_read": have,
        "completeness_h1": h1, "claim_lines_h3": h3,
        "restore_h4": "restored byte for byte" if have else "no data: gap",
        "forecasts": {"sealed": forecasts["sealed_forecasts"],
                      "due": 0, "scored": 0,
                      "note": "None issued: no method has passed the "
                              "readiness gate yet."},
        "missed_months": missed_months(month)}
    text = report_text(summary, result)  # before anything is written
    dump(folder / "seal.json", result)
    report = ROOT / "report" / "monthly" / f"{month}.md"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(text, encoding="utf-8")
    renew(month)

    digest = chain(
        month, [*folder.iterdir(), report] + ([ADDITIONS] if have else []),
        f"Monthly seal {month}, made {today} by tools/monthly_run.py. "
        + ("Data read " + summary["retrieved"] if have
           else "GAP: no data was read this month") + ".")
    print(f"SEALED {month} {digest}")


def report_text(s, r):
    h1, h3, f = r["completeness_h1"], r["claim_lines_h3"], r["forecasts"]
    lines = [f"# World Ledger, month {r['month']}", "",
             "Author: KEYUR SHAILESHKUMAR PATEL · written by "
             f"`tools/monthly_run.py` on {r['sealed']} · CC BY 4.0", "",
             "## What changed", ""]
    if s:
        lines += [
            f"- Read on {s['retrieved']} from the World Bank, which last "
            f"updated its data on {', '.join(s['source_last_updated'])}.",
            f"- {s['values_read']:,} values in {s['series_read']} series for "
            f"{s['countries_with_values']} countries. Compared with "
            f"{s['compared_with']}: {s['new_values']:,} new, "
            f"{s['revised_values']:,} revised, {s['withdrawn_values']:,} "
            "withdrawn.",
            f"- {s['projects_read']:,} World Bank projects with a board date since "
            f"{s['projects_since']}, {s['projects_new']:,} of them new here and "
            f"{s['projects_on_country_pages']:,} on a country page. By status: "
            + ", ".join(f"{k} {v:,}" for k, v in
                        s["projects_by_status"].items()) + ".",
            f"- Series refused by the licence check: "
            f"{len(s['series_refused'])}."]
        lines += [f"- Gap: {g}" for g in s["gaps"]]
    else:
        lines.append("- **Gap.** No data was read this month. It is not "
                     "filled in later.")
    if r["missed_months"]:
        lines.append("- Months without data, left as gaps: "
                     + ", ".join(r["missed_months"]) + ".")
    return "\n".join(lines + [
        "", "## Completeness (H1)", "",
        f"{h1['numerator']} of {h1['denominator']} countries and territories "
        f"({h1['share_pct']}%) have at least one checked decision record "
        f"of the 12 months from {h1['period'][0]} to {h1['period'][1]}. For the others "
        "the ledger does not know: that is not \"no decision\".",
        "", "## Checker lines (H3)", "",
        f"{h3['resolving']} of {h3['published']} published lines lead to a "
        "source, a label and a date.",
        "", "## Seal and exact restore (H4)", "", f"{r['restore_h4']}.",
        "", "## Forecasts (H2)", "",
        f"{f['sealed']} sealed, {f['due']} due, {f['scored']} scored. "
        f"{f['note']}", ""])


def verify(month=None):
    """Restore each month exactly and rebuild what the app shows from it."""
    for m in [month] if month else done_months():
        s = load(MONTHLY / m / "summary.json")
        blob = (MONTHLY / m / "month.json.kp26").read_bytes()
        _, header = wb.restore_container(blob)  # refuses on any difference
        if header["sha256"] != s["pack"]["sha256_restored"]:
            raise SystemExit(f"{m}: pack and summary differ")
        now = series_view(unpack(m), frame())
        if latest_values(now, wb.SERIES) != s["latest"]:
            raise SystemExit(f"{m}: newest values do not follow from the pack")
        if m == done_months()[-1] and sha(ADDITIONS) != s["additions_sha256"]:
            raise SystemExit(f"{m}: app/monthly/additions.json was changed")
        print(f"{m}: restored byte for byte, newest values rebuilt")


def status(month):
    path = MONTHLY / month / "summary.json"
    s = {k: v for k, v in load(path).items() if k != "latest"} \
        if path.exists() else "not read yet"
    print(json.dumps({"month": month, "data": s,
                      "sealed": (ROOT / "snapshots" / month
                                 / "MANIFEST.json").exists(),
                      "missed_months": missed_months(month)},
                     ensure_ascii=False, indent=1))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("step", choices=("fetch", "seal", "status", "verify"))
    step = parser.parse_args(argv).step
    now = datetime.now(timezone.utc)
    if step == "fetch":
        fetch(now)
    elif step == "seal":
        seal(now)
    elif step == "verify":
        verify()
    else:
        status(f"{now:%Y-%m}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
