# KP26 World Ledger: whole-world exploratory study runner.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
"""Run study/PROTOCOL.md exactly; refuse if protocol seal mismatches.

Exploratory only. Writes study/results.json, study/RESULTS.md and
data/world_summary.json (compact UI summary). No imputation, aggregates
excluded from cross-country correlations, n>=30 to report a pair.
"""
import hashlib, json, math, statistics, sys, time
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def pearson(pairs):
    n=len(pairs)
    if n<3: return None
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    sxy=sum((x-mx)*(y-my) for x,y in pairs)
    sxx=sum((x-mx)**2 for x in xs); syy=sum((y-my)**2 for y in ys)
    return None if sxx==0 or syy==0 else sxy/math.sqrt(sxx*syy)

def quantiles(vals):
    if not vals: return None
    s=sorted(vals); q=lambda p: s[min(len(s)-1,int(p*len(s)))]
    return {"n":len(s),"min":round(s[0],4),"q1":round(q(.25),4),
            "median":round(statistics.median(s),4),"q3":round(q(.75),4),
            "max":round(s[-1],4)}

def main():
    proto=(ROOT/"study/PROTOCOL.md").read_bytes()
    seal=(ROOT/"study/PROTOCOL.sha256").read_text().split()[0]
    if hashlib.sha256(proto).hexdigest()!=seal:
        raise SystemExit("REFUSED: study protocol seal mismatch")
    snap=json.loads((ROOT/"data/world_snapshot.json").read_text())
    frame=json.loads((ROOT/"data/countries.json").read_text())["countries"]
    records=json.loads((ROOT/"data/records.json").read_text())
    ents={e["iso3"]:e for e in snap["entities"]}
    economies=[i for i,e in ents.items() if not e["aggregate"]]
    iso2_to_cont={c["code_alpha2"]:c["continent_primary"] for c in frame}
    values=snap["values"]; series=snap["series"]
    # Q1 coverage by continent/decade
    cont_cov=defaultdict(lambda:{"entities":0,"values":0,"possible":0})
    for iso in economies:
        cont=iso2_to_cont.get(ents[iso]["iso2"],"Unjoined")
        cont_cov[cont]["entities"]+=1
        for code in series:
            cont_cov[cont]["possible"]+=65
            cont_cov[cont]["values"]+=len(values[code].get(iso,{}))
    for v in cont_cov.values():
        v["coverage_pct"]=round(100*v["values"]/v["possible"],2) if v["possible"] else None
    decade=Counter()
    for code in series:
        for iso,years in values[code].items():
            if iso in economies:
                for y in years: decade[int(y)//10*10]+=1
    # Q3 correlations: 2024 cross-section + 2000-2024 country means
    def corr_set(getter,label):
        out=[]
        for a,b in combinations(series,2):
            pairs=[]
            for iso in economies:
                va,vb=getter(a,iso),getter(b,iso)
                if va is not None and vb is not None: pairs.append((va,vb))
            r=pearson(pairs)
            if r is not None and len(pairs)>=30:
                out.append({"series_a":a,"series_b":b,"pearson_r":round(r,4),
                    "n_countries":len(pairs),"basis":label,
                    "label":"correlation_not_causation",
                    "note":"Income/trend confounding not modelled; exploratory."})
        return sorted(out,key=lambda x:-abs(x["pearson_r"]))
    corr2024=corr_set(lambda c,i: values[c].get(i,{}).get("2024"),"2024 cross-section")
    def mean0024(c,i):
        vs=[v for y,v in values[c].get(i,{}).items() if 2000<=int(y)<=2024]
        return statistics.mean(vs) if len(vs)>=10 else None
    corrmean=corr_set(mean0024,"2000-2024 country mean (>=10 years each)")
    # Q4 change 2000->2024
    change={}
    for code in series:
        diffs=[]
        for iso in economies:
            y=values[code].get(iso,{})
            if "2000" in y and "2024" in y: diffs.append(y["2024"]-y["2000"])
        change[code]={**(quantiles(diffs) or {"n":0}),
            "share_rising":round(sum(d>0 for d in diffs)/len(diffs),4) if diffs else None}
    # Q5 ledger state
    recs=records["records"]
    ledger={k:dict(Counter(str(r.get(k,"missing")) for r in recs))
            for k in ("universe","sector","signal_type","claim_type","ledger_kind")}
    # Q7 retrieval timing
    t0=time.perf_counter()
    for _ in range(1000):
        _=values["NY.GDP.PCAP.CD"]["IND"]["2024"]
    lookup_us=round((time.perf_counter()-t0)/1000*1e6,3)
    manifest=json.loads((ROOT/"snapshots/world-2026-12-28/MANIFEST.json").read_text())
    results={
      "author":"KEYUR SHAILESHKUMAR PATEL","label":"exploratory_not_confirmatory",
      "protocol_sha256":seal,"snapshot_manifest_sha256":manifest.get("manifest_sha256"),
      "coverage":snap["coverage_summary"],"continent_coverage":dict(cont_cov),
      "values_by_decade_economies":dict(sorted(decade.items())),
      "series_sectors":{c:s.get("sector") for c,s in series.items()},
      "refused_sectors":["health","education","technology","environment","military","population"],
      "correlations_2024":corr2024,"correlations_2000_2024_means":corrmean,
      "change_2000_2024":change,"ledger_state":ledger,
      "retrieval_lookup_microseconds_median_approx":lookup_us,
      "deviations":[],
      "nulls":["Sectors health/education/technology/environment/military/population: no whole-world series loaded (third-party WDI refused).",
               "Poverty/Gini sparse: see per-series missingness in docs/WORLD_SNAPSHOT.md.",
               "No forecast probability issued; scored outcomes = 0."]}
    (ROOT/"study/results.json").write_text(json.dumps(results,indent=2)+"\n")
    # UI summary: latest value per series/entity + continent medians 2024
    latest={c:{iso:(max((int(y),v) for y,v in yrs.items()) if yrs else None)
               for iso,yrs in values[c].items()} for c in series}
    summary={"author":"KEYUR SHAILESHKUMAR PATEL","label":"exploratory_snapshot_summary",
      "retrieved_date":snap["retrieved_date"],"coverage":snap["coverage_summary"],
      "entities":snap["entities"],
      "series":{c:{"name":s.get("name"),"sector":s.get("sector")} for c,s in series.items()},
      "latest":{c:{i:({"year":v[0],"value":v[1]} if v else None) for i,v in d.items()}
                for c,d in latest.items()},
      "continent_coverage":dict(cont_cov),
      "top_correlations_2024":corr2024[:10],
      "refused_sectors":results["refused_sectors"]}
    (ROOT/"data/world_summary.json").write_text(json.dumps(summary,ensure_ascii=False)+"\n")
    top="\n".join(f"| {c['series_a']} | {c['series_b']} | {c['pearson_r']} | {c['n_countries']} |"
                  for c in corr2024[:10])
    cont="\n".join(f"| {k} | {v['entities']} | {v['values']} | {v['coverage_pct']}% |"
                   for k,v in sorted(cont_cov.items()))
    md=f"""# KP26 World Ledger — Whole-World Exploratory Study Results

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent)
**Exploratory, not confirmatory.** Protocol sealed before analysis:
`{seal}`. Snapshot manifest: `{manifest.get('manifest_sha256')}`.

## Coverage (Q1/Q2)
Entities {snap['coverage_summary']['entities']} (217 economies + 79 aggregates),
12 series, 1960–2024, values present {snap['coverage_summary']['values_present']}
of {snap['coverage_summary']['possible_cells']} cells
(missing {snap['coverage_summary']['missing_pct']}%, never imputed).

| Continent (frame join) | Economies | Values | Coverage |
|---|---:|---:|---:|
{cont}

Sectors with whole-world data: economy, trade, energy (electricity access),
development (poverty, Gini — sparse). Refused/unknown sectors: health,
education, technology, environment, military, population (third-party WDI
series refused until own terms verified; see docs/WORLD_SNAPSHOT.md).

## Strongest 2024 cross-country correlations (Q3, exploratory)
Correlation, not causation. Aggregates excluded; n = countries.

| Series A | Series B | Pearson r | n |
|---|---|---:|---:|
{top}

Full pairs (2024 and 2000–2024 means), change distributions 2000→2024,
ledger state and decade counts: `study/results.json` (recomputed by
`tools/run_study.py`, charts data included there).

## Nulls and deviations
""" + "\n".join(f"- {n}" for n in results["nulls"]) + """
- Deviations from protocol: none.
- No forecast probability issued. Scored outcomes: 0.
"""
    (ROOT/"study/RESULTS.md").write_text(md)
    print(f"study OK corr2024={len(corr2024)} corrmean={len(corrmean)} "
          f"continents={len(cont_cov)} lookup_us={lookup_us}")
    return 0

if __name__=="__main__":
    sys.exit(main())
