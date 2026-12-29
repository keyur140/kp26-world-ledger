# SPDX-License-Identifier: AGPL-3.0-only
"""Decision-coverage expansion for the 54 unknown: licence-clear tiers B/C.
Protocol sealed first; tier A (195/249) never rewritten; no invented decisions.
Offline recompute from stored inputs in study/decision_coverage_expansion_2026-12-29/
plus inside bulk ReliefWeb/Natural Earth. Fetch provenance in SOURCES.json."""
import collections, csv, gzip, hashlib, json, pathlib, re, struct, textwrap, unicodedata, zipfile
ROOT = pathlib.Path(__file__).resolve().parents[1]
D = ROOT / "study/decision_coverage_expansion_2026-12-29"
seal = (D / "PROTOCOL.sha256").read_text().strip()
assert hashlib.sha256((D / "PROTOCOL.md").read_bytes()).hexdigest() == seal, "protocol seal mismatch"
orig = json.loads((ROOT / "study/decision_coverage_till_2026-12/results.json").read_text())
assert orig["countries_with_any_bulk_decision_like"] == 195 and orig["countries_unknown_none_inside"] == 54
countries = [dict(c) for c in orig["countries"]]
assert len(countries) == 249

def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = s.replace("&ocirc;", "o").replace("&", " and ")
    s = re.sub(r"\(.*?\)", "", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()

# B1 Factbook Government fields (decision-relevant subset only)
GOV_FIELDS = {"Government type", "Dependency status", "Capital", "Administrative divisions",
              "Legal system", "Constitution", "Citizenship", "Suffrage", "Executive branch",
              "Legislative branch", "Legislative branch - lower chamber",
              "Legislative branch - upper chamber", "Judicial branch", "Political parties",
              "Diplomatic representation in the US", "Diplomatic representation from the US",
              "International organization participation",
              "International law organization participation", "Independence", "Dependent areas"}
fact = {}
for r in csv.DictReader(open(D / "factbook_government_fields.csv")):
    fields = [f for f in r["gov_fields"].split(";") if f in GOV_FIELDS]
    for key in {norm(r["summary_name"]), norm(r["short_form"])}:
        if key and key != "none":
            fact.setdefault(key, []).append((r["summary_name"], len(fields)))
ALIAS = {"Britain (UK)": "united kingdom", "Central African Rep.": "central african republic",
         "Congo (Dem. Rep.)": "congo dr", "Congo (Rep.)": "congo",
         "Côte d’Ivoire": "cote d ivoire", "Eswatini (Swaziland)": "eswatini",
         "Korea (North)": "north korea", "Korea (South)": "south korea",
         "Myanmar (Burma)": "burma", "East Timor": "timor leste", "Cape Verde": "cabo verde",
         "Czech Republic": "czechia", "Gambia": "the gambia", "Bahamas": "the bahamas",
         "Dominican Republic": "dominican republic", "Micronesia": "micronesia",
         "St Helena": "saint helena", "French S. Terr.": "french southern and antarctic lands",
         "South Georgia & the South Sandwich Islands": "south georgia and south sandwich islands",
         "Palestine": "west bank", "Svalbard & Jan Mayen": "svalbard",
         "Vatican City": "holy see", "St Barthelemy": "saint barthelemy",
         "St Martin (French)": "saint martin", "St Pierre & Miquelon": "saint pierre and miquelon",
         "Turks & Caicos Is": "turks and caicos islands",
         "Virgin Islands (UK)": "british virgin islands", "Virgin Islands (US)": "virgin islands",
         "Cocos (Keeling) Islands": "cocos islands", "Samoa (American)": "american samoa",
         "Heard Island & McDonald Islands": "heard island and mcdonald islands",
         "Pitcairn": "pitcairn islands", "Wallis & Futuna": "wallis and futuna",
         "Falkland Islands": "falkland islands", "Sao Tome & Principe": "sao tome and principe",
         "St Kitts & Nevis": "saint kitts and nevis", "St Lucia": "saint lucia",
         "St Vincent": "saint vincent and the grenadines",
         "Trinidad & Tobago": "trinidad and tobago", "Antigua & Barbuda": "antigua and barbuda",
         "Bosnia & Herzegovina": "bosnia and herzegovina", "St Maarten (Dutch)": "sint maarten"}
# Svalbard & Jan Mayen = two Factbook entries; sum both
EXTRA = {"Svalbard & Jan Mayen": ["jan mayen"]}
for c in countries:
    hits = fact.get(ALIAS.get(c["name"], norm(c["name"])), [])
    names = [h[0] for h in hits]; total = sum(h[1] for h in hits)
    for k in EXTRA.get(c["name"], []):
        for h in fact.get(k, []):
            names.append(h[0]); total += h[1]
    c["factbook_gov_fields"] = total
    c["factbook_entity"] = "+".join(sorted(set(names))) or None

# B2 Wikidata elections
wd = {r["code_alpha2"]: int(r["wikidata_election_items"])
      for r in csv.DictReader(open(D / "wikidata_elections_by_alpha2.csv"))}
for c in countries:
    c["wikidata_elections"] = wd.get(c["code_alpha2"], 0)

# C1 ReliefWeb affected rows (inside, CC BY) by ISO3
ISO3 = {"YT": "MYT", "RE": "REU", "SH": "SHN", "EH": "ESH", "AQ": "ATA", "BV": "BVT",
        "TF": "ATF", "GS": "SGS", "IO": "IOT", "GG": "GGY", "JE": "JEY", "SJ": "SJM",
        "VA": "VAT", "AX": "ALA", "AI": "AIA", "BQ": "BES", "GP": "GLP", "MQ": "MTQ",
        "MS": "MSR", "BL": "BLM", "MF": "MAF", "PM": "SPM", "CX": "CXR", "CC": "CCK",
        "CK": "COK", "HM": "HMD", "NU": "NIU", "NF": "NFK", "PN": "PCN", "TK": "TKL",
        "UM": "UMI", "WF": "WLF", "FK": "FLK", "GF": "GUF"}
relief = collections.Counter()
for r in csv.DictReader(gzip.open(
        ROOT / "data/bulk/disasters_reliefweb/disasters_reliefweb_affected_country_year_type.csv.gz", "rt")):
    relief[r["affected_country_iso3"]] += int(r["disaster_country_type_count"])
for c in countries:
    iso3 = c.get("iso3") or ISO3.get(c["code_alpha2"])
    c["reliefweb_affected_rows"] = relief.get(iso3, 0) if iso3 else 0

# C2 Natural Earth 50m admin-0 feature presence (inside, public domain): parse DBF
z = zipfile.ZipFile(ROOT / "data/bulk/natural_earth/ne_50m_admin_0_countries.zip")
dbf = z.read("ne_50m_admin_0_countries.dbf")
nrec, hdr = struct.unpack("<I", dbf[4:8])[0], struct.unpack("<H", dbf[8:10])[0]
reclen = struct.unpack("<H", dbf[10:12])[0]
fields, off = [], 32
while dbf[off] != 0x0D:
    fields.append((dbf[off:off + 11].split(b"\0")[0].decode(), dbf[off + 16])); off += 32
ne_iso2, ne_names = set(), set()
for i in range(nrec):
    rec = dbf[hdr + i * reclen:hdr + (i + 1) * reclen]; pos = 1; vals = {}
    for name, ln in fields:
        vals[name] = rec[pos:pos + ln].decode("utf-8", "ignore").strip(); pos += ln
    if vals.get("ISO_A2") and vals["ISO_A2"] != "-99":
        ne_iso2.add(vals["ISO_A2"])
    ne_names.add(norm(vals.get("NAME", "")))
NE_ALIAS = {"Åland Islands": "aland", "Britain (UK)": "united kingdom",
            "Congo (Dem. Rep.)": "dem rep congo", "Congo (Rep.)": "republic of the congo",
            "Central African Rep.": "central african rep", "Czech Republic": "czechia",
            "East Timor": "timor leste", "Eswatini (Swaziland)": "eswatini",
            "Korea (North)": "north korea", "Korea (South)": "south korea",
            "Myanmar (Burma)": "myanmar", "Cape Verde": "cabo verde",
            "St Helena": "saint helena", "French S. Terr.": "fr s antarctic lands",
            "South Georgia & the South Sandwich Islands": "s geo and s sandwich is",
            "Heard Island & McDonald Islands": "heard i and mcdonald is",
            "Svalbard & Jan Mayen": "svalbard", "Vatican City": "vatican",
            "Caribbean NL": "bonaire", "St Barthelemy": "st barthelemy",
            "St Martin (French)": "st martin", "St Pierre & Miquelon": "st pierre and miquelon",
            "Turks & Caicos Is": "turks and caicos is", "Virgin Islands (UK)": "british virgin is",
            "Virgin Islands (US)": "u s virgin is", "Cocos (Keeling) Islands": "cocos is",
            "Samoa (American)": "american samoa", "Pitcairn": "pitcairn is",
            "Wallis & Futuna": "wallis and futuna is", "Falkland Islands": "falkland is",
            "Sao Tome & Principe": "sao tome and principe", "St Kitts & Nevis": "st kitts and nevis",
            "St Lucia": "saint lucia", "St Vincent": "st vin and gren",
            "Trinidad & Tobago": "trinidad and tobago", "Antigua & Barbuda": "antigua and barb",
            "Bosnia & Herzegovina": "bosnia and herz", "St Maarten (Dutch)": "sint maarten",
            "Dominican Republic": "dominican rep", "North Macedonia": "north macedonia"}
for c in countries:
    c["natural_earth_feature"] = bool(c["code_alpha2"] in ne_iso2
                                      or NE_ALIAS.get(c["name"], norm(c["name"])) in ne_names)

for c in countries:
    c["tier_a_decision_like"] = bool(c["any_bulk_decision_like"])
    c["tier_b_gov_election"] = bool(c["factbook_gov_fields"] > 0 or c["wikidata_elections"] > 0)
    c["tier_c_context"] = bool(c["reliefweb_affected_rows"] > 0 or c["natural_earth_feature"])
    c["expansion_status"] = ("A bulk decision-like inside" if c["tier_a_decision_like"] else
                             "B government/election record inside (licence-clear)" if c["tier_b_gov_election"] else
                             "C context record inside only (not a decision)" if c["tier_c_context"] else
                             "UNKNOWN - none inside expanded sources (not 'no decisions happened')")
unk54 = [c for c in countries if not c["tier_a_decision_like"]]
summary = {
    "tier_a": sum(c["tier_a_decision_like"] for c in countries),
    "b_only_of_54": sum(c["tier_b_gov_election"] for c in unk54),
    "c_only_of_54": sum(not c["tier_b_gov_election"] and c["tier_c_context"] for c in unk54),
    "still_unknown": [c["name"] for c in unk54 if not c["tier_b_gov_election"] and not c["tier_c_context"]],
    "factbook_entities_matched": sum(c["factbook_gov_fields"] > 0 for c in countries),
    "factbook_gov_fields_total": sum(c["factbook_gov_fields"] for c in countries),
    "wikidata_election_items_total": sum(c["wikidata_elections"] for c in countries),
    "wikidata_codes_with_elections": sum(c["wikidata_elections"] > 0 for c in countries),
    "reliefweb_codes_with_rows": sum(c["reliefweb_affected_rows"] > 0 for c in countries),
    "natural_earth_features_matched": sum(c["natural_earth_feature"] for c in countries),
}
summary["any_record_inside"] = summary["tier_a"] + summary["b_only_of_54"] + summary["c_only_of_54"]
res = {"run": "decision_coverage_expansion_2026-12-29", "date": "2026-12-29", "exploratory": True,
       "protocol_sha256": seal, "original_protocol_sha256": orig["protocol_sha256"],
       "frame_entries": 249, "summary": summary,
       "sources": json.loads((D / "SOURCES.json").read_text()),
       "honesty": "Tiers never merged: A=original decision-like 195 unchanged; B=licence-clear "
                  "government profile fields (not dated decisions) + Wikidata election items "
                  "(coverage, not complete register); C=disaster/geography context, not decisions. "
                  "Zero = unknown real-world decisions, never none happened. No invented decisions.",
       "countries": countries}
(D / "results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
lines = ["# Decision-Coverage Expansion — 54 Unknown Covered by Licence-Clear Sources (2026-12-29)", "",
         f"Protocol sealed before analysis: `{seal}` · original run `{orig['protocol_sha256']}` · OSF 10.17605/OSF.IO/EJZV4 · Zenodo 10.5281/zenodo.25768573", "",
         "Simple: the 54 entries with no bulk decision-like record were mostly territories. "
         "Licence-clear government/election/context sources now cover almost all — tiers kept separate, never merged into one claim. No decisions invented.", "",
         "## Headline (tiers separate)", "",
         f"- **A bulk decision-like inside (unchanged): {summary['tier_a']}/249** (UNGA/UNSC/WB/IPU, original sealed run)",
         f"- **B government/election inside, of the 54: {summary['b_only_of_54']}** — CIA Factbook Government profile fields (CC0/public domain) and/or Wikidata election items (CC0)",
         f"- **C context only, of the 54: {summary['c_only_of_54']}** — ReliefWeb disaster-affected rows (CC BY, inside) and/or Natural Earth admin-0 feature (public domain, inside); context, NOT decisions",
         f"- **Still UNKNOWN: {len(summary['still_unknown'])}** — {', '.join(summary['still_unknown']) or 'none'} (none inside expanded sources; not 'no decisions happened')",
         f"- Any record inside expanded sources: **{summary['any_record_inside']}/249** (tiered as above)", "",
         "## New sources (licence-clear)", "",
         f"- Factbook Government profiles: {summary['factbook_entities_matched']}/249 frame entries matched, {summary['factbook_gov_fields_total']:,} decision-relevant Government fields (profile evidence, not dated decisions)",
         f"- Wikidata elections: {summary['wikidata_election_items_total']:,} election items across {summary['wikidata_codes_with_elections']} codes (coverage, not a complete register)",
         f"- ReliefWeb affected rows (inside): {summary['reliefweb_codes_with_rows']} codes with rows · Natural Earth 50m features matched: {summary['natural_earth_features_matched']}/249", "",
         "## The 54 expanded", "",
         "| Country | Continent | Factbook gov fields | Wikidata elections | ReliefWeb rows | Natural Earth | Status |",
         "|---|---|---:|---:|---:|---|---|"]
for c in sorted(unk54, key=lambda d: (d["continent"], d["name"])):
    lines.append(f"| {c['name']} | {c['continent']} | {c['factbook_gov_fields']} | {c['wikidata_elections']} | "
                 f"{c['reliefweb_affected_rows']} | {'yes' if c['natural_earth_feature'] else 'no'} | {c['expansion_status']} |")
lines += ["", "## All 249 countries", "",
          "| Country | Continent | Tier A decision-like | Factbook gov fields | Wikidata elections | ReliefWeb rows | Natural Earth | Status |",
          "|---|---|---|---:|---:|---:|---|---|"]
for c in countries:
    lines.append(f"| {c['name']} | {c['continent']} | {'yes' if c['tier_a_decision_like'] else 'no'} | "
                 f"{c['factbook_gov_fields']} | {c['wikidata_elections']} | {c['reliefweb_affected_rows']} | "
                 f"{'yes' if c['natural_earth_feature'] else 'no'} | {c['expansion_status']} |")
lines += ["", "Recompute: `python3 tools/run_decision_coverage_expansion.py` · Full PDF: docs/DECISION_COVERAGE_EXPANSION_2026-12-29.pdf",
          "Deep checked layer remains India+Pakistan only, separate. From 1 Jan 2027 monthly runs fetch fresh/live only and append."]
md = "\n".join(lines) + "\n"
(D / "RESULTS.md").write_text(md)
(ROOT / "docs/DECISION_COVERAGE_EXPANSION_2026-12-29.md").write_text(md)

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
TEAL, GOLD, INK, BG = "#0f766e", "#c9a227", "#14201d", "#f7f3ea"
def page(pdf, title, sub=""):
    fig = plt.figure(figsize=(8.27, 11.69)); fig.patch.set_facecolor(BG)
    fig.text(.06, .955, title, fontsize=16, weight="bold", color=TEAL)
    if sub: fig.text(.06, .925, sub, fontsize=8.5, color=INK)
    fig.text(.06, .03, "KP26 World Ledger · KEYUR SHAILESHKUMAR PATEL · Exploratory · OSF 10.17605/OSF.IO/EJZV4 · Zenodo 10.5281/zenodo.25768573", fontsize=6.5, color="#555")
    return fig
with PdfPages(ROOT / "docs/DECISION_COVERAGE_EXPANSION_2026-12-29.pdf") as pdf:
    fig = page(pdf, "Decision-Coverage Expansion\n54 Unknown, Licence-Clear Sources", "Tiers separate, never merged · sealed protocol · unknown never guessed · 2026-12-29")
    fig.text(.06, .86, textwrap.fill(
        f"Simple: A bulk decision-like {summary['tier_a']}/249 unchanged. Of the 54 unknown, "
        f"B government/election records cover {summary['b_only_of_54']}, C context-only covers "
        f"{summary['c_only_of_54']}, still unknown {len(summary['still_unknown'])} "
        f"({', '.join(summary['still_unknown'])}). Any record inside: {summary['any_record_inside']}/249, tiered.", 95),
        fontsize=11, color=INK)
    fig.text(.06, .74, f"Factbook gov fields {summary['factbook_gov_fields_total']:,} ({summary['factbook_entities_matched']}/249 matched, CC0)\n"
                       f"Wikidata election items {summary['wikidata_election_items_total']:,} ({summary['wikidata_codes_with_elections']} codes, CC0)\n"
                       f"ReliefWeb codes {summary['reliefweb_codes_with_rows']} (CC BY) · Natural Earth features {summary['natural_earth_features_matched']}/249 (public domain)\n"
                       f"Protocol {seal}", fontsize=9, color=INK)
    ax = fig.add_axes([.08, .30, .84, .34])
    labels = ["A decision-like", "B gov/election\n(of 54)", "C context only\n(of 54)", "Still unknown"]
    vals = [summary["tier_a"], summary["b_only_of_54"], summary["c_only_of_54"], len(summary["still_unknown"])]
    ax.bar(labels, vals, color=[TEAL, "#2563eb", GOLD, "#dc2626"])
    ax.set_title("249 frame entries by tier (never merged)", color=TEAL)
    for i, v in enumerate(vals): ax.text(i, v + 4, str(v), ha="center", fontsize=11, weight="bold")
    pdf.savefig(fig); plt.close(fig)
    order = ["Africa", "Asia", "Europe", "North America", "South America", "Oceania", "Antarctica"]
    total = 0
    for cont in order:
        cs = [c for c in countries if c["continent"] == cont]; total += len(cs)
        for i in range(0, len(cs), 30):
            fig = page(pdf, f"{cont} — {len(cs)} countries",
                       "A decision-like · Factbook gov fields (CC0) · Wikidata elections (CC0) · ReliefWeb (CC BY) · Natural Earth (PD)")
            ax = fig.add_axes([.04, .07, .92, .82]); ax.axis("off")
            rows = [["\n".join(textwrap.wrap(c["name"].replace("’", "'"), 24)),
                     "A" if c["tier_a_decision_like"] else ("B" if c["tier_b_gov_election"] else ("C" if c["tier_c_context"] else "UNKNOWN")),
                     str(c["factbook_gov_fields"]), str(c["wikidata_elections"]),
                     str(c["reliefweb_affected_rows"]), "yes" if c["natural_earth_feature"] else "no"]
                    for c in cs[i:i + 30]]
            t = ax.table(cellText=rows, colLabels=["Country", "Tier", "Factbook gov", "Wikidata elect", "ReliefWeb", "NatEarth"],
                         loc="upper center", colWidths=[.38, .14, .14, .14, .11, .11])
            t.auto_set_font_size(False); t.set_fontsize(7); t.scale(1, 1.35)
            for (r, cc), cell in t.get_celld().items():
                cell.set_facecolor(TEAL if r == 0 else ("#e6f0ec" if r % 2 == 0 else "white"))
                cell.set_edgecolor("#ccc")
                if r == 0: cell.set_text_props(color="white", weight="bold")
            pdf.savefig(fig); plt.close(fig)
    assert total == 249
print(json.dumps(summary, indent=1))
