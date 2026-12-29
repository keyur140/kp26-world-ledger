# SPDX-License-Identifier: AGPL-3.0-only
"""Decision-coverage run origins-Dec2026: counts decision-like records already
inside bulk per 249 frame entries. Protocol sealed first; no invented decisions."""
import collections, csv, gzip, hashlib, io, json, pathlib, textwrap, zipfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
D=ROOT/"study/decision_coverage_till_2026-12"
seal=(D/"PROTOCOL.sha256").read_text().strip()
assert hashlib.sha256((D/"PROTOCOL.md").read_bytes()).hexdigest()==seal, "protocol seal mismatch"
ci=json.loads((ROOT/"data/country_index.json").read_text())["countries"]
assert len(ci)==249
by_iso3={c["snapshot_iso3"]:c for c in ci if c.get("snapshot_iso3")}
by_a2={c["code_alpha2"]:c for c in ci}
cnt={c["name"]:{"name":c["name"],"code_alpha2":c["code_alpha2"],"iso3":c.get("snapshot_iso3"),
 "continent":c["continent_primary"],"tier":c["coverage_tier"],"unga_votes":0,"unsc_votes":0,
 "unsc_q4_2026_votes":0,"wb_projects":0,"ipu_elections":0,"deep_records":0,
 "unga_years":None,"unsc_years":None,"wb_years":None} for c in ci}
def years(d,k,y):
 d[k]=[y,y] if not d[k] else [min(d[k][0],y),max(d[k][1],y)]
unmapped=collections.Counter(); totals=collections.Counter(); ranges={}
for key,path in [("unga_votes","data/quarantine_nc/unga/unga_votes_by_country_year.csv.gz"),
                 ("unsc_votes","data/quarantine_nc/unsc/unsc_votes_by_country_year.csv.gz")]:
 ys=[]
 for r in csv.DictReader(gzip.open(ROOT/path,"rt")):
  y=int(r["year"])
  if y>2026: continue
  ys.append(y); totals[key]+=int(r["vote_rows"])
  c=by_iso3.get(r["country_code"])
  if not c: unmapped[(key,r["country_code"])]+=int(r["vote_rows"]); continue
  d=cnt[c["name"]]; d[key]+=int(r["vote_rows"]); years(d,key.replace("_votes","_years"),y)
 ranges[key]=[min(ys),max(ys)]
# UNSC Q4 2026 PSDH by member name (separate, not added to unsc_votes)
name_map={c["name"].lower():c["name"] for c in ci}
name_map.update({"united states":"United States of America","united kingdom":"United Kingdom of Great Britain and Northern Ireland","russia":"Russian Federation","south korea":"Korea, Republic of"})
for r in csv.DictReader(gzip.open(ROOT/"data/bulk/unsc_psdh/unsc_psdh_2026q4_member_votes_long.csv.gz","rt")):
 totals["unsc_q4_2026_votes"]+=1
 n=name_map.get(r["member"].strip().lower())
 if n and n in cnt: cnt[n]["unsc_q4_2026_votes"]+=1
 else: unmapped[("unsc_q4",r["member"])]+=1
# WB projects alpha2
wb=json.load(gzip.open(ROOT/"data/bulk/world_bank/wb_projects.json.gz","rt"))
ys=[]
for p in wb["projects"]:
 y=int((p.get("boardapprovaldate") or "0")[:4] or 0)
 if y>2026: continue
 if y: ys.append(y)
 codes=p.get("countrycode") or []
 if not codes: unmapped[("wb_no_country","")]+=1
 for code in codes:
  totals["wb_project_country_links"]+=1
  c=by_a2.get(code)
  if not c: unmapped[("wb",code)]+=1; continue
  cnt[c["name"]]["wb_projects"]+=1
  if y: years(cnt[c["name"]],"wb_years",y)
totals["wb_projects_stored"]=len(wb["projects"]); ranges["wb_projects"]=[min(ys),max(ys)]
# IPU elections alpha2
ipu=json.load(gzip.open(ROOT/"data/quarantine_nc/ipu_parline/ipu_elections_2026-12.json.gz","rt"))
for e in ipu["data"].values():
 totals["ipu_elections"]+=1; code=e["country_code"]["value"]
 c=by_a2.get(code)
 if not c: unmapped[("ipu",code)]+=1; continue
 cnt[c["name"]]["ipu_elections"]+=1
# CR-UNSC global resolutions
z=zipfile.ZipFile(ROOT/"data/bulk/cr_unsc/cr_unsc_all_csv_meta.zip")
rows=list(csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]))))
totals["cr_unsc_resolutions"]=len(rows); ranges["cr_unsc"]=[min(int(r["year"]) for r in rows),max(int(r["year"]) for r in rows)]
# Deep records separate
rec=json.loads((ROOT/"data/records.json").read_text())
for r in rec["records"]:
 for n in r.get("countries",[]):
  if n in cnt: cnt[n]["deep_records"]+=1
countries=sorted(cnt.values(),key=lambda d:(d["continent"],d["name"]))
for d in countries:
 d["any_bulk_decision_like"]=any(d[k]>0 for k in ("unga_votes","unsc_votes","unsc_q4_2026_votes","wb_projects","ipu_elections"))
 d["status"]="bulk decision-like inside" if d["any_bulk_decision_like"] else "UNKNOWN - none inside these sources (not 'no decisions happened')"
res={"run":"decision_coverage_till_2026-12","date":"2026-12-29","exploratory":True,
 "protocol_sha256":seal,"frame_entries":249,"totals":dict(totals),"ranges":ranges,
 "countries_with_any_bulk_decision_like":sum(d["any_bulk_decision_like"] for d in countries),
 "countries_unknown_none_inside":sum(not d["any_bulk_decision_like"] for d in countries),
 "deep_records_total":len(rec["records"]),"deep_countries":sorted({n for r in rec["records"] for n in r.get("countries",[])}),
 "unmapped_top":[[str(k),v] for k,v in unmapped.most_common(30)],
 "honesty":"Counts are records inside named sources only. Zero = unknown real-world decisions, never none happened. NC quarantine counts are coverage evidence, not commercial redistribution. Deep India/Pakistan separate. No probability/forecast in this run.",
 "countries":countries}
(D/"results.json").write_text(json.dumps(res,indent=1,ensure_ascii=False))
lines=["# Decision-Coverage Run — Origins to Dec 2026 (exploratory, 2026-12-29)","",
 f"Protocol sealed before analysis: `{seal}` · OSF 10.17605/OSF.IO/EJZV4 · Zenodo 10.5281/zenodo.25768573","",
 "Simple: before live monthly forecasts from 1 Jan 2027, we counted decision-like records already inside for all 249 countries. Unknown means none inside these sources — never that no decisions happened. No decisions invented.","",
 "## Totals inside (by source, licence buckets separate)","",
 f"- UNGA vote rows (NC quarantine): **{totals['unga_votes']:,}**, {ranges['unga_votes'][0]}–{ranges['unga_votes'][1]} (Oct–Dec 2026 gap declared previously)",
 f"- UNSC vote rows (NC quarantine): **{totals['unsc_votes']:,}**, {ranges['unsc_votes'][0]}–{ranges['unsc_votes'][1]}; Q4 2026 PSDH member votes separate: **{totals['unsc_q4_2026_votes']}** (not double-added)",
 f"- World Bank project approvals stored: **{totals['wb_projects_stored']:,}** ({totals['wb_project_country_links']:,} country links), {ranges['wb_projects'][0]}–{ranges['wb_projects'][1]}",
 f"- IPU election records (NC-SA quarantine): **{totals['ipu_elections']}**",
 f"- CR-UNSC resolutions metadata (CC0, global): **{totals['cr_unsc_resolutions']:,}**, {ranges['cr_unsc'][0]}–{ranges['cr_unsc'][1]}",
 f"- Deep checked records separate: **{len(rec['records'])}** ({', '.join(res['deep_countries'])}) — other countries deep layer UNKNOWN, expands monthly",
 f"- Frame: **{res['countries_with_any_bulk_decision_like']}/249** have ≥1 bulk decision-like record inside; **{res['countries_unknown_none_inside']} UNKNOWN** (none inside these sources)","",
 "## All 249 countries","",
 "| Country | Continent | Tier | UNGA votes | UNSC votes | UNSC Q4'26 | WB projects | IPU elections | Deep | Status |",
 "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
for d in countries:
 lines.append(f"| {d['name']} | {d['continent']} | {d['tier']} | {d['unga_votes']:,} | {d['unsc_votes']:,} | {d['unsc_q4_2026_votes']} | {d['wb_projects']} | {d['ipu_elections']} | {d['deep_records']} | {d['status']} |")
lines+=["","Recompute: `python3 tools/run_decision_coverage.py` · Full PDF: docs/DECISION_COVERAGE_2026-12-29.pdf",
 "From 1 Jan 2027 monthly runs fetch fresh/live only and append; this sealed history baseline is the reference. Gaps remain unknown until licence-clear sources fill them."]
md="\n".join(lines)+"\n"
(D/"RESULTS.md").write_text(md); (ROOT/"docs/DECISION_COVERAGE_2026-12-29.md").write_text(md)
# PDF
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
TEAL,GOLD,INK,BG="#0f766e","#c9a227","#14201d","#f7f3ea"
def page(pdf,title,sub=""):
 fig=plt.figure(figsize=(8.27,11.69)); fig.patch.set_facecolor(BG)
 fig.text(.06,.955,title,fontsize=16,weight="bold",color=TEAL)
 if sub: fig.text(.06,.925,sub,fontsize=8.5,color=INK)
 fig.text(.06,.03,"KP26 World Ledger · KEYUR SHAILESHKUMAR PATEL · Exploratory · OSF 10.17605/OSF.IO/EJZV4 · Zenodo 10.5281/zenodo.25768573",fontsize=6.5,color="#555")
 return fig
with PdfPages(ROOT/"docs/DECISION_COVERAGE_2026-12-29.pdf") as pdf:
 fig=page(pdf,"Decision-Coverage Run\nOrigins to Dec 2026","All 249 countries · sealed protocol · unknown never guessed · 2026-12-29")
 fig.text(.06,.86,textwrap.fill(f"Simple: history logged before live monthly from 1 Jan 2027. {res['countries_with_any_bulk_decision_like']}/249 have bulk decision-like records inside; {res['countries_unknown_none_inside']} unknown (none inside these sources, not no decisions). Deep checked layer: India + Pakistan only, separate.",95),fontsize=11,color=INK)
 fig.text(.06,.76,f"UNGA votes {totals['unga_votes']:,} · UNSC votes {totals['unsc_votes']:,} + Q4'26 {totals['unsc_q4_2026_votes']}\nWB projects {totals['wb_projects_stored']:,} · IPU elections {totals['ipu_elections']} · CR-UNSC resolutions {totals['cr_unsc_resolutions']:,}\nProtocol {seal}",fontsize=9,color=INK)
 ax=fig.add_axes([.08,.38,.84,.28]); labels=["UNGA votes","UNSC votes","WB projects","IPU elections","CR-UNSC res."]
 vals=[totals['unga_votes'],totals['unsc_votes'],totals['wb_projects_stored'],totals['ipu_elections'],totals['cr_unsc_resolutions']]
 ax.bar(labels,vals,color=[TEAL,GOLD,"#2563eb","#dc2626","#7c3aed"]); ax.set_yscale("log"); ax.set_title("Decision-like records inside by source (log scale)",color=TEAL)
 for i,v in enumerate(vals): ax.text(i,v*1.15,f"{v:,}",ha="center",fontsize=9,weight="bold")
 ax2=fig.add_axes([.08,.08,.84,.22]); ax2.bar(["≥1 bulk record","UNKNOWN none inside"],[res['countries_with_any_bulk_decision_like'],res['countries_unknown_none_inside']],color=[TEAL,GOLD]); ax2.set_title("249 frame entries",color=TEAL)
 pdf.savefig(fig); plt.close(fig)
 order=["Africa","Asia","Europe","North America","South America","Oceania","Antarctica"]; total=0
 for cont in order:
  cs=[d for d in countries if d["continent"]==cont]; total+=len(cs)
  for i in range(0,len(cs),30):
   fig=page(pdf,f"{cont} — {len(cs)} countries","UNGA/UNSC votes (NC) · WB projects · IPU elections (NC-SA) · Deep separate · 0 = unknown")
   ax=fig.add_axes([.04,.07,.92,.82]); ax.axis("off")
   rows=[["\n".join(textwrap.wrap(d["name"].replace("’","'"),24)),str(d["tier"]),f"{d['unga_votes']:,}",f"{d['unsc_votes']:,}",str(d["unsc_q4_2026_votes"]),str(d["wb_projects"]),str(d["ipu_elections"]),str(d["deep_records"])] for d in cs[i:i+30]]
   t=ax.table(cellText=rows,colLabels=["Country","Tier","UNGA","UNSC","Q4'26","WB proj","IPU elect","Deep"],loc="upper center",colWidths=[.34,.08,.14,.12,.09,.10,.10,.08])
   t.auto_set_font_size(False); t.set_fontsize(7); t.scale(1,1.35)
   for (r,c),cell in t.get_celld().items():
    cell.set_facecolor(TEAL if r==0 else ("#e6f0ec" if r%2==0 else "white")); cell.set_edgecolor("#ccc")
    if r==0: cell.set_text_props(color="white",weight="bold")
   pdf.savefig(fig); plt.close(fig)
 assert total==249
print(json.dumps({k:res[k] for k in ("protocol_sha256","totals","ranges","countries_with_any_bulk_decision_like","countries_unknown_none_inside","deep_records_total")},indent=1))
