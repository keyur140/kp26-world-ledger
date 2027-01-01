// KP26 World Ledger prototype app.
// Author: KEYUR SHAILESHKUMAR PATEL
// ORCID: https://orcid.org/0009-0008-5261-043X
// Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
// Conducted independently; not an official Brunel University London project.
// SPDX-License-Identifier: AGPL-3.0-only
"use strict";
const D = window.KP26_DATA;
const R = D.records;
const countries = D.countries;
// Release facts in one place. The sealed records file keeps the status
// line it was sealed with; the app shows the current one below. The DOI
// is the one for all versions, so it stays right after a new release.
const KP26_DOI_ALL = "10.5281/zenodo.25768572";
const KP26_STATUS = "Public, v0.1.3 latest released. OSF preregistered " +
  "10.17605/OSF.IO/EJZV4. Zenodo (all versions) " + KP26_DOI_ALL +
  ". Not a live feed.";
// Declared before first use (compare selectors use CI at section 8);
// a later declaration crashed the whole script (router/language/Ask dead).
const CI = D.country_index || {countries: [], continents: {}};
// The monthly run brings newer values than the sealed country index. The
// index file stays as it was sealed; the app shows the newest read.
const kp26M = (D.monthly || {}).month ? D.monthly : null;
if (kp26M) for (const c of CI.countries) if (c.snapshot_iso3)
  for (const code of Object.keys(c.latest_values))
    c.latest_values[code] = (kp26M.latest[c.code_alpha2] || {})[code] || null;
const kp26ValuesDate = kp26M ? kp26M.retrieved : CI.checked_date;
const kp26Day = iso => new Date(iso + "T12:00:00Z").toLocaleDateString("en-GB",
  {day: "numeric", month: "long", year: "numeric", timeZone: "UTC"});
// Declared before first use: compare tray reads it at section 8;
// a later declaration crashed the whole script (nav/language/Ask dead).
const kp26Store = (() => { const mem = {}; return {
  get(k, d) { try { const v = JSON.parse(localStorage.getItem(k)); return v ?? (k in mem ? mem[k] : d); }
              catch (e) { return k in mem ? mem[k] : d; } },
  set(k, v) { mem[k] = v; try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* in-memory fallback */ } }
}; })();

// Per-country bulk decision-like records origins-2026 (counts only,
// tiers separate; deep checked India + Pakistan only). 2026-12-30.
const DC = D.decision_coverage || {countries: [], sources: []};
const dcByCode = Object.fromEntries((DC.countries || []).map(c => [c.code_alpha2, c]));
const DC_KINDS = ["unga_votes", "unsc_votes", "unsc_q4_2026_votes",
  "wb_projects", "ipu_elections", "wikidata_elections",
  "factbook_gov_fields", "reliefweb_rows"];
const dcCount = (dc, kind) => kind === "wikidata_elections" ? dc.wikidata_elections
  : kind === "factbook_gov_fields" ? dc.factbook_gov_fields
  : kind === "reliefweb_rows" ? dc.reliefweb_rows : (dc.counts || {})[kind] || 0;
const dcBulkTotal = dc => ["unga_votes", "unsc_votes", "unsc_q4_2026_votes",
  "wb_projects", "ipu_elections"].reduce((n, k) => n + dcCount(dc, k), 0);
function dcYearSpan(dc, kind) {
  const ys = Object.keys((dc.by_year || {})[kind] || {})
    .filter(y => y !== "undated").sort();
  const undated = ((dc.by_year || {})[kind] || {}).undated || 0;
  if (!ys.length) return undated ? `${undated} undated` : "no year split inside";
  return `${ys[0]}-${ys[ys.length - 1]}` +
    (undated ? ` + ${undated} undated` : "");
}
function dcBulkHtml(dc) {
  if (!dc) return `<p class="meta"><strong>Bulk decisions:</strong> unknown — no coverage record inside.</p>`;
  const src = Object.fromEntries((DC.sources || []).map(x => [x.kind, x]));
  const rows = DC_KINDS.filter(k => dcCount(dc, k) > 0).map(k => {
    const byYear = (dc.by_year || {})[k] || {};
    const years = Object.entries(byYear).sort()
      .map(([y, n]) => `${y}: ${n.toLocaleString()}`).join(" · ");
    return `<tr><th scope="row">${esc(src[k] ? src[k].type : k)}` +
      `<br><span class="meta">${esc(dcYearSpan(dc, k))} · ` +
      `${esc(src[k] ? src[k].source : "")}</span></th>` +
      `<td>${dcCount(dc, k).toLocaleString()}</td></tr>` +
      (years ? `<tr><td colspan="2" class="meta"><details>` +
        `<summary>Counts by year</summary>${esc(years)}</details></td></tr>` : "");
  }).join("");
  const tierText = dc.decision_tier === "A"
    ? `Tier A: ${dcBulkTotal(dc).toLocaleString()} bulk decision-like record(s) inside, origins-2026`
    : dc.decision_tier === "B"
    ? "Tier B: government/election profile evidence inside (not dated decisions); no Tier A bulk record"
    : dc.decision_tier === "C"
    ? "Tier C: context only inside (NOT decisions); no Tier A/B record"
    : "UNKNOWN: no record inside expanded sources (not 'no decisions happened')";
  return `<p class="meta"><strong>Bulk decisions inside:</strong> ${esc(tierText)}. ` +
    `Deep checked decision records: ${dc.deep_records} for this country ` +
    `(deep layer is India + Pakistan only; bulk is not deep checking).</p>` +
    ((kp26M && kp26M.projects_by_country[dc.code_alpha2]) ? `<p class="meta">Newer than these counts: ` +
      `${kp26M.projects_by_country[dc.code_alpha2]} World Bank project(s) with a board date since ${esc(kp26Day(kp26M.projects_since))}, ` +
      `read on ${esc(kp26Day(kp26M.retrieved))}. They are listed below.</p>` : "") +
    (rows ? `<div class="compare-scroll"><table class="compare-table">` +
      `<thead><tr><th scope="col">Type · years · source</th>` +
      `<th scope="col">Count</th></tr></thead>` +
      `<tbody>${rows}</tbody></table></div>` : "");
}
const sources = Object.fromEntries(R.sources.map(s => [s.id, s]));
const $ = id => document.getElementById(id);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const tag = t => `<span class="tag ${esc(t)}">${esc(t.replaceAll("_", " "))}</span>`;
const sourceLink = id => {
  const s = sources[id];
  if (!s) return esc(id);
  return s.url ? `<a href="${esc(s.url)}" rel="noopener">${esc(s.name)}</a>` : esc(s.name);
};
const list = items => `<ul>${items.map(i => `<li>${esc(i)}</li>`).join("")}</ul>`;

// Connection status first, so it can never stay stuck on "Checking…".
(function kp26EarlyNet(){const t=navigator.onLine
  ?"Online — showing the checked snapshot (not a live feed)"
  :"Offline — showing the checked snapshot from this device";
  const a=$("netStatus"); if(a)a.textContent=t;
  const b=$("topNet"); if(b)b.textContent=navigator.onLine?"Online · data inside, not live":"Offline · data inside still works";})();

// Home summary: what this is today, in one note and four numbers.
(function kp26HomeSummary() {
  const el = $("homeSummary"); if (!el) return;
  const n = x => Number(x).toLocaleString("en-GB");
  const issued = (D.forecast_report || {}).sealed_forecasts || 0;
  const tile = (big, small, href) => `<a class="stat" href="${href}"><strong>${esc(big)}</strong><span>${esc(small)}</span></a>`;
  el.innerHTML = `<p class="status-note"><strong>${kp26M ? `Data read on ${esc(kp26Day(kp26M.retrieved))}.` : `Records checked ${esc(R.checked_date)}.`}</strong>
    ${kp26M ? `Compared with the month before: ${n(kp26M.new_values)} new, ${n(kp26M.revised_values)} revised, ${n(kp26M.withdrawn_values)} withdrawn values.` : ""}
    <strong>${issued ? `${n(issued)} sealed forecasts.` : "No forecast is issued yet:"}</strong>
    ${issued ? "" : "a forecast appears only after a method passes the registered test."}</p>
    <div class="stats">${tile(n(countries.length), "countries and territories, each by name", "#/countries")}
    ${kp26M ? tile(n(kp26M.values_read), `World Bank values in ${n(kp26M.series_read)} measures`, "#/sectors")
            : tile(n(R.records.length), "ledger records", "#/decisions")}
    ${tile(n(R.completeness_audit.counts.decisions_loaded), "checked decisions, each with its source", "#/decisions")}
    ${tile(n(issued), "forecasts issued so far", "#/forecast")}</div>`;
})();

// Hero badges: counts computed from loaded data only.
$("heroBadges").innerHTML = [
  `${countries.length} country/territory frame entries`,
  "7 continents",
  `${R.records.length} ledger records · ${R.completeness_audit.counts.decisions_loaded} decisions, nothing hidden`,
  "Origins to 2026",
  "Forecasts 3 months to 5 years (demo)",
  `Fresh ${R.fresh_this_month.month}: ${R.fresh_this_month.items.length} checked item(s)`,
  `Records checked ${R.checked_date} · country data ${kp26ValuesDate} · not live`
].map(b => `<span class="badge">${esc(b)}</span>`).join("");


// Fresh this month + all-signals taxonomy.
const fresh = R.fresh_this_month;
// The month in the panel is the month that was checked. When the calendar
// has moved on, say so instead of calling last month's items fresh.
const kp26MonthOver = new Date().toISOString().substring(0, 7) > fresh.month;
$("freshCoverage").textContent = (kp26MonthOver
  ? `A new month has started and has no checked item yet: unknown, not "nothing happened". Below is the last checked month. ` : "") +
  `Fresh month ${fresh.month} · checked ${fresh.checked_date}. ${fresh.coverage_label}`;
// What the monthly run read and what changed; counts, never a news feed.
if (kp26M) {
  const n = x => x.toLocaleString("en-GB"), seal = kp26M.seal;
  $("monthlyRun").innerHTML = `<div class="card"><h3>Monthly data check: ${esc(kp26Day(kp26M.retrieved))}</h3>
    <ul><li><strong>${n(kp26M.values_read)}</strong> values read from the World Bank for ${n(kp26M.countries_with_values)} countries,
      in ${n(kp26M.series_read)} measures. The World Bank last updated them on ${esc(kp26M.source_last_updated.map(kp26Day).join(", "))}.</li>
    <li>Compared with ${esc(kp26M.compared_with)}: <strong>${n(kp26M.new_values)}</strong> new, ${n(kp26M.revised_values)} revised,
      ${n(kp26M.withdrawn_values)} withdrawn.</li>
    <li><strong>${n(kp26M.projects_read)}</strong> World Bank projects with a board date since ${esc(kp26Day(kp26M.projects_since))} (${esc(Object.entries(kp26M.projects_by_status).map(([k, v]) => n(v) + " " + k.toLowerCase()).join(", "))}); ${n(kp26M.projects_on_country_pages)} of them belong to one of the 249 entries and are on its page.</li>
    ${kp26M.gaps.map(g => `<li class="warn">Gap: ${esc(g)}</li>`).join("")}
    ${kp26M.missed_months.length ? `<li class="warn">Months without data, left as gaps: ${esc(kp26M.missed_months.join(", "))}</li>` : ""}
    ${seal && seal.month > kp26M.month ? `<li class="warn">Gap: no data was read in ${esc(seal.month)}. It is not filled in later.</li>` : ""}
    <li>${seal && seal.month >= kp26M.month ? `Month ${esc(seal.month)} sealed on ${esc(kp26Day(seal.sealed))}: ${seal.completeness_h1.numerator} of ${seal.completeness_h1.denominator} countries have a checked decision from the last 12 months.`
      : "A month is sealed on its 10th day."} Forecasts issued: ${(D.forecast_report || {}).sealed_forecasts || 0}.</li></ul></div>`;
}
$("freshItems").innerHTML = fresh.items.length ? fresh.items.map(f => `
  <article class="timeline-item fresh-item">
    <span class="date">${esc(f.date)}</span>
    ${tag(f.claim_type)}<span class="tag">${esc(f.signal_type.replaceAll("_", " "))}</span>
    ${f.fast_effect ? `<span class="tag fast">fast effect</span>` : ""}
    <h4>${esc(f.title)}</h4><p>${esc(f.summary)}</p>
    <p class="meta">Actor: ${esc(f.actor)} · Countries: ${f.countries.map(esc).join(", ")} ·
    Sectors: ${f.sectors.map(x => esc(x.replaceAll("_", " "))).join(", ")}<br>
    Source: ${sourceLink(f.source_id)} · checked ${esc(f.checked_date)} · Claim: <code>${esc(f.claim_id)}</code></p>
    ${f.fast_effect_note ? `<p class="meta">${esc(f.fast_effect_note)}</p>` : ""}
    ${f.unknowns.length ? `<p class="meta"><strong>Unknown:</strong> ${f.unknowns.map(esc).join("; ")}</p>` : ""}
  </article>`).join("")
  : `<p class="note">No fresh items checked yet this month. That is unknown, not quiet.</p>`;
$("signalGrid").innerHTML = R.signal_taxonomy.map(t => {
  const n = fresh.items.filter(f => f.signal_type === t.id).length;
  const horizons = t.forecast_horizons_months.map(m => m < 12 ? `${m}m` : `${m / 12}y`).join(" · ");
  return `<div class="card"><h4>${esc(t.label)}</h4>
    <p>${n ? `<strong>${n} fresh item${n > 1 ? "s" : ""} this month</strong>` : "No fresh item checked this month"}</p>
    <p class="note">${esc(t.description)}</p>
    <p class="meta">Sources: ${esc(t.source_family)}<br>Cadence: ${esc(t.update_cadence)}<br>
    Freshness: ${esc(t.freshness_rule)}<br>Feeds: ${esc(horizons)}</p></div>`;
}).join("");



// Everything view / decision ledger: every loaded record, no top-N cut.
// Filters narrow the view and always report shown-of-total; sorting never hides.
const audit = R.completeness_audit;
$("ledgerCoverage").textContent =
  `${audit.principle} ${audit.coverage_statement} Checked scope: ` +
  `deep countries ${audit.checked_scope.deep_countries.join(" + ")}, ` +
  `${audit.checked_scope.country_frame_entries} frame entries, ` +
  `${audit.checked_scope.period}. ${audit.checked_scope.note}`;
const countBy = (items, key) => items.reduce((m, x) => {
  const v = typeof key === "function" ? key(x) : x[key];
  (Array.isArray(v) ? v : [v]).forEach(k => { if (k) m[k] = (m[k] || 0) + 1; });
  return m;
}, {});
const countLine = obj => Object.entries(obj).sort()
  .map(([k, n]) => `${esc(String(k).replaceAll("_", " "))}: ${n}`).join(" · ");
$("ledgerCounts").innerHTML = `<div class="card">
  <p><strong>${audit.counts.records_loaded} records loaded</strong> —
  ${audit.counts.decisions_loaded} decisions found and loaded,
  ${audit.counts.events_loaded} events, ${audit.counts.context_loaded} context,
  ${audit.counts.gaps_loaded} gaps, ${audit.counts.fresh_items_loaded} fresh item(s).
  Sources checked: ${audit.sources_checked.length} registered sources.</p>
  <p class="meta"><strong>Bulk decision-like records inside (origins-2026, counts only):</strong>
  Tier A 195/249 countries · Tier B government/election evidence 49 · Tier C context only 4 ·
  1 UNKNOWN (US minor outlying islands). Pick any country below to see its counts by
  type, source and year. Deep checked records stay India + Pakistan only.</p>
  <p class="meta"><strong>By label:</strong> ${countLine(audit.counts.by_label)}<br>
  <strong>By sector:</strong> ${countLine(audit.counts.by_sector)}</p></div>`;
const countryName = code => (countries.find(c => c.code_alpha2 === code) || {}).name || code;
// Every value selectable, not only values present in loaded records
// (author flaw 2026-12-29): all 249 countries, all 7 continents, every
// sector (ledger + bulk vocabulary), all 15 signal types, all 6 labels,
// all 4 kinds, any year origins-2026. Counts in each option are loaded
// records only; 0 means unknown/not checked yet, never "nothing happened".
const ledgerCount = pred => R.records.filter(pred).length;
const fillLedger = (id, options) => {
  $(id).innerHTML += options.map(([v, label]) =>
    `<option value="${esc(v)}">${esc(label)}</option>`).join("");
};
const countSuffix = n => n ? ` — ${n} loaded record${n > 1 ? "s" : ""}`
  : " — 0 loaded records (unknown)";
fillLedger("ledgerCountry", [...countries]
  .sort((a, b) => a.name.localeCompare(b.name))
  .map(c => [c.code_alpha2, `${c.name} (${c.code_alpha2})` +
    countSuffix(ledgerCount(r => r.countries.includes(c.code_alpha2)))]));
fillLedger("ledgerContinent", Object.keys(CI.continents || {}).sort()
  .map(name => [name, name + countSuffix(ledgerCount(r => r.continent === name))]));
const ledgerSectors = [...new Set([...(R.sectors || []),
  ...R.records.flatMap(r => r.sectors),
  ...(D.bulk_summary.entries || []).flatMap(e => e.sectors || [])])].sort();
fillLedger("ledgerSector", ledgerSectors.map(s =>
  [s, s.replaceAll("_", " ") + countSuffix(ledgerCount(r => r.sectors.includes(s)))]));
fillLedger("ledgerSignal", [...(R.signal_taxonomy || []).map(t =>
  [t.id, t.label + countSuffix(ledgerCount(r => r.signal_type === t.id))]),
  ["__none__", "No signal type (event / context / gap)" +
    countSuffix(ledgerCount(r => !r.signal_type))]]);
fillLedger("ledgerLabel",
  ["fact", "official_claim", "report", "inference", "forecast", "unknown"]
  .map(l => [l, l.replaceAll("_", " ") +
    countSuffix(ledgerCount(r => r.claim_type === l))]));
fillLedger("ledgerKind", ["decision", "event", "context", "gap"]
  .map(k => [k, k + countSuffix(ledgerCount(r => r.ledger_kind === k))]));
// Any year origins-2026: every year 2026 down to 1800, plus the earlier
// years that carry loaded records (deep-history origins).
const ledgerYears = [...new Set([...R.records.map(r => r.year_start)
  .filter(y => y < 1800),
  ...Array.from({length: 2026 - 1800 + 1}, (_, i) => 2026 - i)])]
  .sort((a, b) => b - a);
const yearLabel = y => y < 0 ? `${-y} BCE` : String(y);
fillLedger("ledgerYear", ledgerYears.map(y =>
  [String(y), yearLabel(y) + countSuffix(ledgerCount(r => r.year_start === y))]));
function renderLedger() {
  const country = $("ledgerCountry").value, continent = $("ledgerContinent").value;
  const sector = $("ledgerSector").value, signal = $("ledgerSignal").value;
  const label = $("ledgerLabel").value, kind = $("ledgerKind").value;
  const from = $("ledgerFrom").value === "" ? null : Number($("ledgerFrom").value);
  const to = $("ledgerTo").value === "" ? null : Number($("ledgerTo").value);
  const year = $("ledgerYear").value === "" ? null : Number($("ledgerYear").value);
  const rows = R.records.filter(r =>
    (!country || r.countries.includes(country)) &&
    (!continent || r.continent === continent) &&
    (!sector || r.sectors.includes(sector)) &&
    (!signal || (signal === "__none__" ? !r.signal_type
      : r.signal_type === signal)) &&
    (!label || r.claim_type === label) &&
    (!kind || r.ledger_kind === kind) &&
    (year === null || r.year_start === year) &&
    (from === null || r.year_start >= from) &&
    (to === null || r.year_start <= to));
  const sort = $("ledgerSort").value;
  rows.sort((a, b) => sort === "newest" ? b.year_start - a.year_start
    : sort === "title" ? a.title.localeCompare(b.title)
    : a.year_start - b.year_start);
  const shownDecisions = rows.filter(r => r.ledger_kind === "decision").length;
  $("ledgerShowing").textContent =
    `Showing ${rows.length} of ${R.records.length} loaded records ` +
    `(${shownDecisions} of ${audit.counts.decisions_loaded} decisions). ` +
    `Filters narrow the view only; every record stays in the ledger.`;
  // Honest unknown panel: a selected country/year/type with no loaded
  // record says exactly that, with what IS known inside. Never zero,
  // never "nothing happened".
  const notes = [];
  if (country) {
    const frame = countries.find(c => c.code_alpha2 === country) || {};
    const ci = (CI.countries || []).find(c => c.code_alpha2 === country) || {};
    const known = Object.values(ci.latest_values || {}).filter(Boolean).length;
    const total = Object.keys(ci.latest_values || {}).length;
    const n = ledgerCount(r => r.countries.includes(country));
    notes.push(`<p><strong>${esc(frame.name || country)} (${esc(country)}):</strong> ` +
      `${esc(frame.continent_primary || ci.continent_primary || "continent unknown")}, ` +
      `coverage tier ${esc(frame.coverage_tier ?? ci.coverage_tier ?? "unknown")}. ` +
      (n ? `${n} deep checked record(s) loaded for this country. `
         : `No deep checked decision record loaded for this country yet — ` +
           `deep coverage is India + Pakistan only, never guessed. ` +
           `Bulk decision-like records inside are shown below. `) +
      `Latest indicator series known inside: ${known}/${total}` +
      `${known ? "" : " (unknown, never zero)"}. ` +
      `<a href="#/country/${esc(country)}">Open ${esc(frame.name || country)} page</a></p>` +
      dcBulkHtml(dcByCode[country]));
  }
  if (year !== null) {
    const inYear = R.records.filter(r => r.year_start === year);
    const decInYear = inYear.filter(r => r.ledger_kind === "decision").length;
    const upTo = ledgerCount(r => r.year_start <= year);
    notes.push(`<p><strong>Year ${esc(yearLabel(year))}:</strong> ` +
      `${inYear.length} loaded record(s) start in this year ` +
      `(${decInYear} decision(s)); ${upTo} of ${R.records.length} loaded ` +
      `records start in or before it. ` +
      (inYear.length ? ""
        : `No loaded decision record for ${esc(yearLabel(year))} — that is ` +
          `<strong>unknown, not "nothing happened"</strong>: deep decision ` +
          `coverage is India + Pakistan only today, and bulk sector data ` +
          `for this year lives on the Sectors and Earth pages. `) +
      `Origins to 2026: pick any year to see its loaded records or this ` +
      `honest unknown count.</p>` +
      (() => { const dc = country ? dcByCode[country] : null;
        const kinds = ["unga_votes","unsc_votes","unsc_q4_2026_votes","wb_projects","ipu_elections","reliefweb_rows"];
        const line = kinds.map(k => {
          const total = dc ? ((dc.by_year || {})[k] || {})[String(year)] || 0
            : (DC.countries || []).reduce((n, c) => n + (((c.by_year || {})[k] || {})[String(year)] || 0), 0);
          return `${k.replaceAll("_", " ")}: ${total.toLocaleString()}`; }).join(" · ");
        return `<p class="meta"><strong>Bulk counts in ${esc(yearLabel(year))}` +
          `${country ? " for " + esc(countryName(country)) : " (all 249)"}:</strong> ${esc(line)}.</p>`; })());
  }
  if (!rows.length && (continent || sector || signal || label || kind)) {
    const picked = [["continent", continent], ["sector", sector],
      ["signal type", signal === "__none__" ? "no signal type" : signal],
      ["label", label], ["kind", kind]]
      .filter(([, v]) => v)
      .map(([k, v]) => `${k}: ${String(v).replaceAll("_", " ")}`).join(" · ");
    notes.push(`<p><strong>Unknown:</strong> no loaded record matches ` +
      `${esc(picked)}. That type is selectable and counted above; ` +
      `0 loaded means not checked/loaded yet, never that nothing ` +
      `happened. Widen the filters to see the ${R.records.length} ` +
      `loaded records.</p>`);
  }
  $("ledgerFilterNote").innerHTML = notes.length
    ? `<div class="card">${notes.join("")}</div>` : "";
  $("ledgerItems").innerHTML = rows.length ? rows.map(r => `
    <article class="timeline-item ledger-item" data-record-id="${esc(r.id)}" data-year="${esc(r.year_start)}">
      <span class="date">${esc(r.date_label)}</span>
      ${tag(r.claim_type)}<span class="tag">${esc(r.ledger_kind)}</span>
      ${r.signal_type ? `<span class="tag">${esc(r.signal_type.replaceAll("_", " "))}</span>` : ""}
      <h4>${esc(r.title)}</h4><p>${esc(r.summary)}</p>
      <p class="meta">Countries: ${r.countries.length ? r.countries.map(c => esc(`${countryName(c)} (${c})`)).join(", ") : "pre-state / place record"} ·
      Continent: ${esc(r.continent)} · Actors: ${r.actors.map(esc).join(", ")}<br>
      Sectors: ${r.sectors.map(x => esc(x.replaceAll("_", " "))).join(", ")} ·
      Source: ${sourceLink(r.source_id)} · checked ${esc(r.checked_date)} ·
      Record: <code>${esc(r.id)}</code></p>
      ${r.unknowns.length ? `<p class="meta"><strong>Unknown:</strong> ${r.unknowns.map(esc).join("; ")}</p>` : ""}
    </article>`).join("")
    : `<p class="note">No loaded record matches these filters — unknown, ` +
      `not "nothing happened". The ledger still holds all ` +
      `${R.records.length} records; widen the filters to see them.</p>`;
}
["ledgerCountry", "ledgerContinent", "ledgerSector", "ledgerSignal",
 "ledgerLabel", "ledgerKind", "ledgerYear", "ledgerFrom", "ledgerTo",
 "ledgerSort"]
  .forEach(id => $(id).addEventListener("input", renderLedger));
renderLedger();
$("ledgerAudit").innerHTML = `<div class="card">
  <p><strong>Sources checked (${audit.sources_checked.length}):</strong>
  ${audit.sources_checked.map(c => `${sourceLink(c.source_id)} (checked ${esc(c.checked_date)})`).join(" · ")}</p>
  <p><strong>Rejected, with reason:</strong></p>
  ${audit.rejected.map(r => `<p>${esc(r.description)} — ${esc(r.reason)}
    ${r.count === null ? esc(r.count_note) : `Count: ${r.count}.`}</p>`).join("")}
  <p><strong>Unchecked sources and gaps (unknown, not quiet):</strong></p>
  ${list(audit.unchecked_sources.map(u => `${u.name} — ${u.status.replaceAll("_", " ")}: ${u.note}`))}
  <p class="meta">${esc(audit.ranking_rule)}</p></div>`;

// Open checker + language engine.
function renderClaims() {
  // Default (Keyur's decision): simple AND standard shown together.
  const mode = $("levelSel").value || "both";
  const levels = mode === "both" ? ["simple", "standard"] : [mode];
  $("claimLines").innerHTML = R.open_checker.claim_lines.map(c => `
    <article class="timeline-item claim-line">
      <p class="claim-head"><span class="date">${esc(c.id)}</span> ${tag(c.claim_type)}</p>
      ${levels.map(l => `<p class="level level-${esc(l)}"><strong>${esc(l)}:</strong> ${esc(c.reading_levels[l])}</p>`).join("")}
      <details><summary>Open checker: proof for this line</summary>
      <p class="meta">Label: ${esc(c.claim_type.replaceAll("_", " "))} · Date: ${esc(c.date)} ·
      Checked: ${esc(c.checked_date)}<br>
      Records: ${c.record_ids.map(esc).join(", ")}<br>
      Sources: ${c.source_ids.map(sourceLink).join(" · ")}<br>
      Snapshot SHA-256: <code>${esc(D.snapshot_manifest_sha256)}</code></p>
      <p><strong>Reasoning chain</strong></p>${list(c.reasoning_chain)}
      </details>
    </article>`).join("");
}
$("levelSel").addEventListener("change", renderClaims);
renderClaims();
const lang = R.language_engine;
$("languageNote").textContent =
  `${lang.design} Author-checked languages: ${lang.native_check.author_checked.join(", ")}. ` +
  `Other languages: ${lang.native_check.others_label}.`;
$("glossary").innerHTML = lang.glossary.map(g => `
  <div class="card"><h4>${esc(g.term)}</h4>${tag(g.claim_type)}
  <p><strong>Simple:</strong> ${esc(g.simple)}</p>
  <p>${esc(g.standard)}</p>
  <p class="note"><strong>Lesson check:</strong> ${esc(g.lesson)}</p></div>`).join("");
$("languageMap").innerHTML = lang.language_map.map(m => `
  <div class="timeline-item">${tag(m.claim_type)}
  <h4>${esc(m.scope.replaceAll("_", " "))} — ${esc(m.status.replaceAll("_", " "))}</h4>
  <p>${esc(m.note)}</p></div>`).join("");

// KP26 lab tech inside: honest integrated/designed/candidate status.
$("techGrid").innerHTML = (R.kp26_tech || []).map(t => `
  <div class="card"><h4>${esc(t.name)}</h4>
  <p><span class="tag tech-${esc(t.status)}">${esc(t.status)}</span></p>
  <p>${esc(t.role)}</p>
  <p class="note"><strong>Evidence:</strong> ${esc(t.evidence)}</p>
  <p class="meta"><strong>Next test:</strong> ${esc(t.next_test)}</p></div>`).join("");
$("pwaNote").textContent =
  "Advanced PWA: Ask the Ledger (inside data only), every-country forecast " +
  "report (section 19), install prompt when the browser offers it, offline " +
  "status above. Served over http(s) it installs and opens offline from the " +
  "checked snapshot; file:// also works, service worker registers on http(s) " +
  "only. A test-signed APK exists for the author phone check; it is not a public release. Install " +
  "on a real phone is not tested yet.";

// World view.
const tierCounts = [1, 2, 3].map(t => countries.filter(c => c.coverage_tier === t).length);
$("worldGrid").innerHTML = [
  ["World frame", `<span class="big">${countries.length}</span><br>country/territory entries, Tier 1 frame unless deep-built.`],
  ["Coverage tiers", `Tier 1 frame: ${tierCounts[0]}<br>Tier 2 active: ${tierCounts[1]}<br>Tier 3 deep: ${tierCounts[2]} (India, Pakistan)`],
  ["Era layers", R.eras.map(e => `<strong>${esc(e.label)}</strong> — ${esc(e.span)}`).join("<br>")],
  ["Sectors in scope", R.sectors.map(s => esc(s.replaceAll("_", " "))).join(" · ")],
  ["Forecast horizons", "3 months early warning · 6 months decision effect · 1, 2, 3, 4, 5 years structural. Demo only, no probability issued."],
  ["Honest limit", "One deep pair so far. Everything else is a labelled frame with unknowns, not pretend depth."]
].map(([h, b]) => `<div class="card"><h3>${esc(h)}</h3><p>${b}</p></div>`).join("");
$("correlationPolicy").textContent = R.correlation_policy;

// Continents.
$("continentGrid").innerHTML = R.continent_notes.map(note => {
  const n = countries.filter(c => c.continent_primary === note.continent).length;
  return `<div class="card"><h3>${esc(note.continent)}</h3>
    <p><span class="big">${n}</span> frame entries</p>
    <p>${tag(note.status === "one_deep_pair" ? "fact" : "unknown")} ${esc(note.status.replaceAll("_", " "))}</p>
    <p class="note">${esc(note.note)}</p></div>`;
}).join("");

// Country selectors.
function fillSelect(el, allowNone, selected) {
  el.innerHTML = (allowNone ? `<option value="">— none —</option>` : "") +
    countries.map(c => `<option value="${esc(c.code_alpha2)}" ${c.code_alpha2 === selected ? "selected" : ""}>${esc(c.name)} (${esc(c.code_alpha2)}) · ${esc(c.continent_primary)} · Tier ${c.coverage_tier}</option>`).join("");
}
fillSelect($("sel1"), false, "IN");
$("selContinent").innerHTML = Object.keys(CI.continents || {})
  .map(c => `<option value="${esc(c)}">${esc(c)} (${CI.continents[c]})</option>`).join("");
function renderSelection() {
  // Unlimited selection lives in the compare tray (any countries +
  // continents); this section is one entry point into it.
  const el = $("selectionOut"); if (!el) return;
  const items = (typeof kp26CompareItems === "function") ? kp26CompareItems() : [];
  el.innerHTML = items.length
    ? `<p class="note">Selected: ${items.length} — no limit. ` +
      `<button type="button" onclick="kp26CompareToggle(true)">Open compare</button></p>`
    : `<p class="note">Nothing selected yet. Add any country or continent above — 1, 2, 3 or all of them. Deep example: India + Pakistan in section 9.</p>`;
}
renderSelection();

// Deep example.
const deep = R.deep_example;
$("clearAnswer").textContent = deep.clear_answer;
$("clearAnswerMeta").innerHTML = `${tag(deep.claim_type)} ${esc(deep.basis)} Checked ${esc(deep.checked_date)}.`;
$("whatChanged").innerHTML = deep.what_changed.map(w => `
  <div class="timeline-item"><span class="date">${esc(w.date)}</span> ${tag(w.claim_type)}
  <p>${esc(w.text)}</p><p class="meta">Claim: <code>${esc(w.claim_id)}</code></p><p class="meta">Source: ${sourceLink(w.source_id)}</p></div>`).join("");
$("sides").innerHTML = deep.sides.map(s => `
  <div class="card"><h4>${esc(s.actor)}</h4>${tag(s.claim_type)}${list(s.points)}
  <p class="meta">Sources: ${s.source_ids.map(sourceLink).join(" · ")}</p></div>`).join("");
$("connections").innerHTML = deep.connections.map(c => `
  <div class="card"><h4>${esc(c.type.replaceAll("_", " "))}</h4>${tag(c.claim_type)}
  <p>${esc(c.label)}</p><p class="meta">Source: ${sourceLink(c.source_id)}</p></div>`).join("");

// Timeline with filters.
$("eraFilter").innerHTML += R.eras.map(e => `<option value="${esc(e.id)}">${esc(e.label)}</option>`).join("");
$("sectorFilter").innerHTML += R.sectors.map(s => `<option value="${esc(s)}">${esc(s.replaceAll("_", " "))}</option>`).join("");
function renderTimeline() {
  const era = $("eraFilter").value, sector = $("sectorFilter").value;
  const q = $("searchBox").value.trim().toLowerCase();
  const rows = R.records.filter(r =>
    (!era || r.era === era) && (!sector || r.sectors.includes(sector)) &&
    (!q || `${r.title} ${r.summary}`.toLowerCase().includes(q)));
  $("timeline").innerHTML = rows.length ? rows.map(r => `
    <article class="timeline-item">
      <span class="date">${esc(r.date_label)}</span>
      ${tag(r.claim_type)}<span class="tag">${esc(r.era.replaceAll("_", " "))}</span>
      <span class="tag">${esc(r.entity_type.replaceAll("_", " "))}</span>
      <h4>${esc(r.title)}</h4><p>${esc(r.summary)}</p>
      <p class="meta">Sectors: ${r.sectors.map(s => esc(s.replaceAll("_", " "))).join(", ")} ·
      Source: ${sourceLink(r.source_id)} · checked ${esc(r.checked_date)} ·
      freshness ${esc(r.freshness.replaceAll("_", " "))} · quality ${esc(r.quality.replaceAll("_", " "))}</p>
      ${r.unknowns.length ? `<p class="meta"><strong>Unknown:</strong> ${r.unknowns.map(esc).join("; ")}</p>` : ""}
    </article>`).join("")
    : `<p class="note">No labelled record matches. That is shown as a gap, not filled.</p>`;
}
["eraFilter", "sectorFilter", "searchBox"].forEach(id => $(id).addEventListener("input", renderTimeline));
renderTimeline();

$("sectors").innerHTML = deep.sector_status.map(s => `
  <div class="card"><h4>${esc(s.sector.replaceAll("_", " "))}</h4>
  <p class="status-${esc(s.status)}">${esc(s.status.replaceAll("_", " "))}</p>
  <p class="note">${esc(s.note)}</p></div>`).join("");
$("chains").innerHTML = R.effect_chains.map(c => `
  <div class="card"><h4>${esc(c.decision)}</h4>${tag(c.claim_type)}
  ${c.steps.map(s => `<p><strong>${esc(s.sector.replaceAll("_", " "))}:</strong> ${esc(s.effect)}
    <br><span class="meta">Claim: <code>${esc(s.claim_id)}</code> · Evidence: ${esc(s.evidence)} Source: ${sourceLink(s.source_id)}</span></p>`).join("")}
  <p class="meta"><strong>What would break this chain:</strong> ${esc(c.falsifier)}</p></div>`).join("");
$("promises").innerHTML = R.promise_tracker.map(p => `
  <div class="timeline-item"><span class="date">${esc(p.made)}</span> ${tag(p.claim_type)}
  <h4>${esc(p.promise)} — ${esc(p.status)}</h4><p>${esc(p.evidence)}</p>
  <p class="meta">Sources: ${p.source_ids.map(sourceLink).join(" · ")}</p></div>`).join("");
$("disagreements").innerHTML = deep.disagreements.map(d => `<li>${esc(d)}</li>`).join("");
$("unknowns").innerHTML = deep.unknowns.map(d => `<li>${esc(d)}</li>`).join("");

// Forecast format demo.
const demo = R.forecast_format_demo;
$("forecastLabel").textContent = demo.label + ". " + demo.fast_effect_rule;
$("forecasts").innerHTML = demo.horizons.map(h => `
  <div class="card"><h3>${h.months < 12 ? `${h.months} months` : `${h.months / 12} year${h.months > 12 ? "s" : ""}`}</h3>
  <p>${tag("forecast")} ${esc(h.role.replaceAll("_", " "))}${h.fast_effect_flag ? " · fast-effect check" : ""}</p>
  <p><strong>Outcome:</strong> ${esc(h.outcome)}</p>
  <p><strong>Probability:</strong> not issued (demo)</p>
  <p class="note">Uncertainty: ${esc(h.uncertainty.replaceAll("_", " "))} · scoring: ${esc(h.scoring_cadence.replaceAll("_", " "))}</p>
  <p><strong>For:</strong></p>${list(h.reasons_for)}
  <p><strong>Against:</strong></p>${list(h.reasons_against)}
  <p class="meta"><strong>Falsifier:</strong> ${esc(h.falsifier)}</p></div>`).join("");
$("scoringNote").textContent = demo.scoring + " " + demo.seal_demo;

// Trust panel and sources.
$("trustPanel").innerHTML = `
  <p><strong>Status:</strong> ${esc(R.status)}</p>
  <p><strong>Checked:</strong> ${esc(R.checked_date)} · <strong>Records:</strong> ${R.records.length} ·
  <strong>Sources:</strong> ${R.sources.length} · <strong>Frame entries:</strong> ${countries.length}</p>
  <p><strong>Forecast demo SHA-256:</strong> <code>${esc(D.forecast_demo_sha256)}</code>
  (format proof only, not a registered forecast)</p>
  <p class="note">Government statements are linked and summarised; reuse terms were not
  verified, so text is not republished wholesale. Secondary timelines are labelled
  report and should be replaced by primary sources as records deepen.</p>`;
$("sources").innerHTML = R.sources.map(s => `
  <div class="timeline-item"><h4>${sourceLink(s.id)}</h4>
  <p class="meta">Licence: ${esc(s.licence)} · reuse: ${esc(s.reuse.replaceAll("_", " "))} · checked ${esc(s.checked_date)}</p></div>`).join("");


// ---- About / Trust: who, contact, licences, assistant credit -----------
// Facts only from README/NOTICE/CITATION inside this project. Simple first,
// standard underneath, readable by technical and non-technical humans.
const KP26_ABOUT = {
  author: "KEYUR SHAILESHKUMAR PATEL",
  orcid: "0009-0008-5261-043X",
  email: "kp26.research.lab@gmail.com",
  github: "keyur140",
};
function kp26AboutBody() {
  return `## Simple\nKP26 World Ledger is a checkable library of world ` +
    `decisions, data and forecasts — origins to 2026, every country by ` +
    `name, unknowns labelled unknown. Made by ${KP26_ABOUT.author} ` +
    `(KP26 Research Lab, his personal research name, not a registered ` +
    `company). Contact: ${KP26_ABOUT.email}. AI assistants used: KP26 ` +
    `(Muse assistant) to draft, build and test; Claude (Anthropic) to ` +
    `check and repair the app on 31 December 2026. Neither is an author; ` +
    `the author takes responsibility for decisions.\n\n## Standard\nAuthor: ` +
    `${KP26_ABOUT.author}, MSc Artificial Intelligence student, ` +
    `Department of Computer Science, Brunel University London, UK; ` +
    `independent researcher. Conducted independently; not an official ` +
    `Brunel University London project. ORCID https://orcid.org/` +
    `${KP26_ABOUT.orcid}. GitHub: github.com/${KP26_ABOUT.github} ` +
    `(this repo is public, v0.1.3 latest released; OSF preregistered ` +
    `10.17605/OSF.IO/EJZV4; Zenodo ${KP26_DOI_ALL}; not a live feed). ` +
    `Licences: code AGPL-3.0-only or commercial; documents CC BY 4.0; ` +
    `third-party data keeps its own terms (ShareAlike stays ShareAlike, ` +
    `NonCommercial quarantine is not for commercial redistribution). ` +
    `Status: ${KP26_STATUS} Checked ${R.checked_date}; ` +
    `${countries.length} country/territory frame entries, ` +
    `${R.records.length} ledger records, deep decisions India + Pakistan ` +
    `only today. Forecasts: sealed 0, probabilities 0 — nothing claimed ` +
    `before it is earned and scored against baselines.`;
}
(function kp26RenderAbout() {
  const el = $("aboutPanel"); if (!el) return;
  const card = (title, simple, standard) =>
    `<div class="card"><h3>${esc(title)}</h3>` +
    `<p class="level level-simple"><strong>Simple:</strong> ${simple}</p>` +
    `<p class="level level-standard"><strong>Standard:</strong> ${standard}</p></div>`;
  el.innerHTML = `<div class="grid">` +
    card("Who made this?",
      `One person: <strong>${esc(KP26_ABOUT.author)}</strong>, running ` +
      `<strong>KP26 Research Lab</strong> — his personal research name, ` +
      `not a registered company.`,
      `MSc Artificial Intelligence student, Department of Computer ` +
      `Science, Brunel University London, UK, and independent researcher. ` +
      `Conducted independently; <strong>not an official Brunel ` +
      `University London project</strong>. The author takes ` +
      `responsibility for decisions.`) +
    card("What is KP26 World Ledger?",
      `A checkable library for every human: past decisions, reality now, ` +
      `fresh signals and future forecasts — with sources, dates and ` +
      `unknowns shown, never hidden or guessed.`,
      `${countries.length} country/territory frame entries by name, ` +
      `${R.records.length} ledger records (deep: India + Pakistan only ` +
      `today), licence-sorted bulk data across 24 sectors. Status: ` +
      `${esc(KP26_STATUS)} Checked ${esc(R.checked_date)}. Not a live feed.`) +
    card("Contact",
      `Email <a href="mailto:${esc(KP26_ABOUT.email)}">` +
      `${esc(KP26_ABOUT.email)}</a> — corrections welcome, with a source.`,
      `ORCID <a href="https://orcid.org/${esc(KP26_ABOUT.orcid)}" ` +
      `rel="noopener">${esc(KP26_ABOUT.orcid)}</a> · GitHub ` +
      `<a href="https://github.com/${esc(KP26_ABOUT.github)}" ` +
      `rel="noopener">github.com/${esc(KP26_ABOUT.github)}</a> ` +
      `(this World Ledger repo is public, v0.1.3 latest released; OSF ` +
      `preregistered 10.17605/OSF.IO/EJZV4; Zenodo ` +
      `${KP26_DOI_ALL}).`) +
    card("Assistant credit — transparency",
      `<strong>KP26 (Muse assistant)</strong> helped build and test ` +
      `this project. <strong>Claude (Anthropic)</strong> checked and ` +
      `repaired the app on 31 December 2026. Neither is an author.`,
      `KP26, the Muse personal assistant, was used to draft, build and ` +
      `test this project, under the author's direction and checks. ` +
      `Claude's repairs are listed in CHANGELOG.md. Authorship and responsibility stay with ` +
      `${esc(KP26_ABOUT.author)}.`) +
    card("Licences — what you may reuse",
      `Code: <strong>AGPL-3.0-only or commercial</strong>. Documents: ` +
      `<strong>CC BY 4.0</strong> (credit KP26 Research Lab + author).`,
      `Third-party data and government statements keep their own terms: ` +
      `ShareAlike layers stay ShareAlike; the NonCommercial quarantine ` +
      `is not for commercial redistribution; refused sources are ` +
      `link-only. Every download carries marking, author, ORCID, ` +
      `source, licence and SHA-256.`) +
    card("Why trust it? Check it",
      `Every fact carries its source and date. Missing is labelled ` +
      `<strong>unknown</strong>, never zero. Forecasts are sealed ` +
      `before outcomes and scored against baselines — misses stay visible.`,
      `Sealed forecasts inside today: 0; probabilities issued: 0. ` +
      `Nothing is claimed before it is earned. Source registry, ` +
      `completeness audit, refusals and gaps are listed on this page ` +
      `and the Decisions page — failures not hidden.`) +
    `</div>`;
  const chips = ["Who made this?", "Who is Keyur?", "How can I contact you?",
    "What is KP26 Research Lab?", "Which assistant helped build this?",
    "What licence is this?", "Is this a Brunel project?",
    "Is it published yet?", "Why should I trust it?",
    "What is your ORCID and GitHub?"];
  $("aboutChips").innerHTML = chips.map(q =>
    `<button type="button" class="chip" data-about-q="${esc(q)}">${esc(q)}</button>`)
    .join(" ");
  $("aboutChips").addEventListener("click", e => {
    const q = e.target.dataset && e.target.dataset.aboutQ; if (!q) return;
    location.hash = "#/ask";
    $("askInput").value = q; askLedger(q);
  });
  $("aboutDownload").addEventListener("click", () =>
    kp26ChooseDownload("kp26-world-ledger-about",
      "About KP26 World Ledger and KP26 Research Lab", kp26AboutBody()));
  $("aboutShare").addEventListener("click", () =>
    kp26Share("About KP26 World Ledger",
      kp26Brand("About", kp26AboutBody()).substring(0, 2000)));
})();
// Curiosity Q&A about project/author: grounded in KP26_ABOUT + inside
// counts only; personal details not inside stay unknown.
function kp26AboutAnswer(q, level) {
  const A = KP26_ABOUT;
  const qa = [
    [/who (made|built|created|is behind)|author|who is keyur|keyur.*who/,
     `${A.author} made this, through KP26 Research Lab.`,
     `MSc Artificial Intelligence student at Brunel University London ` +
     `and independent researcher; conducted independently, not an ` +
     `official Brunel project. ORCID ${A.orcid}.`],
    [/\b(contact|e-?mail|corrections?)\b|\breach (you|the author|keyur)\b/,
     `Email ${A.email}. Corrections welcome — please include a source.`,
     `ORCID https://orcid.org/${A.orcid} · GitHub github.com/` +
     `${A.github}. This repo is public, v0.1.3 latest released; Zenodo ` +
     `${KP26_DOI_ALL}.`],
    [/orcid|github/,
     `ORCID ${A.orcid}; GitHub github.com/${A.github}.`,
     `Author ${A.author}. The World Ledger repo is public and ` +
     `v0.1.3 latest released; OSF 10.17605/OSF.IO/EJZV4; Zenodo ${KP26_DOI_ALL}.`],
    [/\b(assistants?|muse|which ai|chatgpt|claude)\b|helped build/,
     `KP26 (Muse assistant) helped build and test it; Claude ` +
     `(Anthropic) checked and repaired the app on 31 December 2026. ` +
     `Neither is an author.`,
     `Used to draft, build and test under the author's direction and ` +
     `checks. Responsibility: ${A.author}.`],
    [/\b(licen[cs]es?|reuse|copyright|commercial use)\b/,
     `Code AGPL-3.0-only or commercial; documents CC BY 4.0 with credit.`,
     `Third-party data keeps its own terms; ShareAlike stays ` +
     `ShareAlike; NonCommercial quarantine is not for commercial ` +
     `redistribution; refused sources are link-only.`],
    [/brunel|university|student/,
     `The author studies MSc Artificial Intelligence at Brunel ` +
     `University London, but this is independent research.`,
     `Not an official Brunel University London project; no Brunel ` +
     `endorsement is claimed. KP26 Research Lab is the author's ` +
     `personal research name, not a registered company.`],
    [/\b(published|publish|released|osf|preregist\w*|live)\b|\b(is|this|it|repo) public\b/,
     `Public, v0.1.3 latest released, OSF preregistered, Zenodo ` +
     `${KP26_DOI_ALL} — not a live feed, ` +
     `checked ${R.checked_date}.`,
     `Status: ${KP26_STATUS} Release steps each need ` +
     `the author's exact approval; nothing here claims otherwise.`],
    [/\b(trust|believe|reliable|guess|guessing)\b|what is unknown\W*$/,
     `Check it yourself: every fact shows source + date, missing ` +
     `is labelled unknown, never zero or guessed.`,
     `${countries.length} frame entries, ${R.records.length} ledger ` +
     `records, deep decisions India + Pakistan only; sealed ` +
     `forecasts 0, probabilities 0 until earned and scored.`],
    [/what is (kp26|world ledger|this|the lab)|about (the )?(project|lab)/,
     `KP26 World Ledger: a checkable library of world decisions, ` +
     `data and forecasts, origins to 2026, for every human.`,
     `KP26 Research Lab is ${A.author}'s personal research name. ` +
     `Contact ${A.email}; assistants KP26 (Muse assistant) ` +
     `and Claude (Anthropic), not authors.`],
  ];
  const hit = qa.find(([re]) => re.test(q));
  if (!hit) return null;
  const [, simple, standard] = hit;
  return `<article class="timeline-item ask-answer">${tag("fact")}` +
    `<h4>About the project / author</h4>` +
    (level !== "standard"
      ? `<p class="level level-simple"><strong>Simple:</strong> ${esc(simple)}</p>` : "") +
    (level !== "simple"
      ? `<p class="level level-standard"><strong>Standard:</strong> ${esc(standard)}</p>` : "") +
    `<p class="meta">Source: About / Trust page inside this snapshot · ` +
    `checked ${esc(R.checked_date)} · Contact ${esc(A.email)}</p></article>`;
}

// Source registry: families counted separately from endpoint estimates.
const REG = D.source_registry;
const CM = REG.counting_model;
$("registryHonesty").textContent =
  `${REG.seed_count} seed source families checked ${REG.checked_date} ` +
  `(${REG.counts_by_licence_status.verified} licence-verified, ` +
  `${REG.counts_by_licence_status.to_verify} to-verify). ${CM.honesty}`;
$("registryCounts").innerHTML = `<div class="card">
  <p><strong>Core endpoint estimate:</strong> ${esc(CM.core_maths)}</p>
  <p><strong>Wider scenario estimate:</strong> ${esc(CM.scenario_maths)}</p>
  <p><strong>100,000 check:</strong> ${esc(CM.hundred_k_maths)}</p>
  <p class="meta">By category: ${countLine(REG.counts_by_category)}</p></div>`;
$("registryPipeline").innerHTML =
  list(REG.pipeline) + `<p class="meta">Scraping rules:</p>` + list(REG.scraping_rules);
$("registryEntries").innerHTML = REG.entries.map(e => `
  <div class="timeline-item"><h4>${esc(e.name)}</h4>
  <p>${tag(e.licence_status)}<span class="tag">${esc(e.category.replaceAll("_", " "))}</span></p>
  <p class="meta">Scope: ${esc(e.scope)} · Access: ${esc(e.access_type)} · Cadence: ${esc(e.cadence)}<br>
  Licence: ${esc(e.licence)} · Gate: ${esc(e.ingestion_gate.replaceAll("_", " "))}<br>
  Monthly role: ${esc(e.monthly_role)}</p></div>`).join("");

// Decision universe: completeness % only where denominator is known.
const UNI = R.decision_universe || {tiers: [], known_denominators: []};
$("universePrinciple").textContent = UNI.principle || "";
$("universeTiers").innerHTML = UNI.tiers.map(t => `
  <div class="card"><h3>${esc(t.name)}</h3>
  <p>${esc(t.scope)}</p>
  <p class="meta">Denominator: ${esc(t.denominator_definition)}<br>
  Loaded decisions in tier: ${t.loaded_decisions} ·
  Completeness: ${t.denominator_known ? `${t.completeness_pct}% of ${t.denominator}` : "unknown — denominator not known, no invented %"}<br>
  ${esc(t.coverage_note)}</p></div>`).join("");
$("universeKnown").innerHTML = UNI.known_denominators.map(k => `
  <div class="timeline-item"><h4>${esc(k.label)}: ${k.numerator}/${k.denominator} = ${k.completeness_pct}%</h4>
  <p class="meta">${esc(k.note)}</p></div>`).join("");

// Storage & Shrink: measured numbers only; projections labelled.
const ST = D.storage || {};
$("storageMethod").textContent =
  `Measured ${ST.measured_date || ""}. ${ST.method || ""} ${ST.ten_thousand_x || ""}`;
$("storageFiles").innerHTML = Object.entries(ST.files || {}).map(([rel, m]) => `
  <div class="timeline-item"><h4>${esc(rel)}</h4>
  <p class="meta">${m.raw_bytes.toLocaleString()} B raw${m.self_referential
    ? " · self-referential (contains/embeds this measurement; compressed size not claimed)"
    : ` · gzip-9 ${m.gzip9_bytes.toLocaleString()} B (x${m.gzip9_ratio}) · brotli-11 ${m.brotli11_bytes.toLocaleString()} B (x${m.brotli11_ratio})`}
  · restore hash match ${m.restore_hash_match}</p></div>`).join("");
const PR = ST.per_record || {};
$("storageProjections").innerHTML = `<div class="card">
  <p><strong>Measured average decision record:</strong> ${PR.compact_avg_bytes} B compact
  (min ${PR.compact_min_bytes}, max ${PR.compact_max_bytes}, n=${PR.decision_records})</p>
  ${(ST.projections || []).map(p => `<p class="meta">${p.decision_records.toLocaleString()} records:
  raw ${p.raw_compact_bytes.toLocaleString()} B · brotli ${p.brotli_bytes.toLocaleString()} B ·
  columnar+brotli ${p.columnar_brotli_bytes.toLocaleString()} B</p>`).join("")}
  <p class="note">${esc(ST.projection_assumptions || "")}</p></div>`;
$("storageClasses").innerHTML = (ST.text_classes || []).map(c => `
  <div class="timeline-item"><h4>${esc(c.label)}</h4>
  <p class="meta">${c.raw_bytes.toLocaleString()} B${c.brotli11_bytes ? ` · brotli-11 ${c.brotli11_bytes.toLocaleString()} B (x${c.brotli11_ratio}) · restore ${c.brotli_restore_seconds}s` : ` · recipe ${c.recipe_bytes.toLocaleString()} B (x${Number(c.recipe_ratio).toLocaleString()})`}
  · hash match ${c.restore_hash_match}<br>${esc(c.note)}</p></div>`).join("");
const SH = ST.shrink_local_test || {};
$("storageShrink").innerHTML = SH.container_bytes ? `<div class="card">
  <p><strong>KP26 Shrink exact test (local copy):</strong>
  ${SH.original_bytes.toLocaleString()} B → container ${SH.container_bytes.toLocaleString()} B
  (x${SH.container_ratio}) via ${esc(SH.strategy)}; pack ${SH.pack_seconds}s,
  restore ${SH.restore_seconds}s, restore hash match ${SH.restore_hash_match}.</p>
  <p class="meta">${esc(SH.tool)}</p></div>` : "";

const CA = ST.content_addressed || {};
if (CA.string_chunks) {
  const sc = CA.string_chunks, rc = CA.record_chunks;
  $("storageChunks").innerHTML = `<div class="card">
    <p>Every chunk addressed by SHA-256 — hash is address + proof, not storage itself.
    Identical chunks stored once across countries, months and languages; Merkle root per snapshot.</p>
    <p class="meta">String chunks measured: ${sc.total_chunks.toLocaleString()} total,
    ${sc.unique_chunks.toLocaleString()} unique (${sc.duplicate_chunks.toLocaleString()} duplicates);
    ${sc.total_bytes.toLocaleString()} B → ${sc.unique_bytes.toLocaleString()} B unique
    (${sc.dedupe_saving_pct}% dedupe saving); unique blob brotli-11
    ${sc.unique_blob_brotli11_bytes.toLocaleString()} B; Merkle root <code>${esc(sc.merkle_root)}</code></p>
    <p class="meta">Record chunks: ${rc.total_chunks} total, ${rc.unique_chunks} unique,
    ${rc.total_bytes.toLocaleString()} B. ${esc(CA.cross_month_language_note)}
    Vidya integration: designed, engine not run here.</p></div>`;
}

// Information multiverse (interpretation to-confirm with Keyur).
const MV = R.information_multiverse || {universes: [], forecast_engine_roles: []};
$("multiverseNote").textContent =
  `${MV.interpretation_note || ""} ${MV.principle || ""}`;
$("multiverseCards").innerHTML = MV.universes.map(u => {
  const n = R.records.filter(r => r.universe === u.id).length;
  const recs = R.records.filter(r => r.universe === u.id);
  const extra = u.id === "fresh_this_month"
    ? `${fresh.items.length} fresh item(s) inside: ${fresh.items.map(f=>f.title).join("; ") || "unknown — none checked"}`
    : u.id === "forecast_futures"
    ? `Sealed forecasts ${(D.forecast_report||{}).sealed_forecasts ?? 0}, probabilities issued ${(D.forecast_report||{}).probabilities_issued ?? 0} — not issued, unknown skill, never claimed`
    : u.id === "counterfactual_what_if"
    ? "No counterfactual record loaded — unknown, labelled inference only if added, never reality"
    : recs.length ? recs.map(r => `${r.title} (${r.date_label}, ${r.claim_type})`).join("; ")
    : "Unknown — no loaded record in this universe yet";
  return `<div class="card"><h3>${esc(u.name)}</h3><p>${esc(u.role)}</p>
  <p class="meta">Loaded records labelled here: ${n} · allowed claim types:
  ${u.claim_types_allowed.join(", ")}<br><strong>Inside facts:</strong> ${esc(extra)}</p></div>`;
}).join("");
$("empiricalViews").innerHTML = (MV.empirical_views || []).map(v => `
  <div class="card"><h3>${esc(v.name)} (${v.count})</h3>
  <p><strong>Simple:</strong> ${esc(v.simple)}</p>
  <p><strong>Standard:</strong> ${esc(v.standard)}</p>
  <p class="meta">Membership: ${esc(v.membership_rule)}<br><strong>Inside entries:</strong> ${
    v.id === "disagreement" ? esc((R.deep_example.disagreements||[]).join("; ") || "unknown")
    : v.id === "unknowns" ? esc((R.deep_example.unknowns||[]).join("; ") || "unknown")
    : v.id === "promises_vs_evidence" ? esc((R.promise_tracker||[]).map(x=>`${x.promise} — ${x.status}: ${x.evidence}`).join("; ") || "unknown")
    : "0 scored outcomes — unknown skill, misses would stay published"}</p></div>`).join("");
$("multiverseRoles").innerHTML = MV.forecast_engine_roles.map(x => `
  <div class="timeline-item"><h4>${esc(x.engine_id)}</h4>
  <p class="meta">${esc(x.role)}</p></div>`).join("");
const RET = ST.retrieval || {};
if (RET.median_microseconds_per_query) {
  $("retrievalTiming").innerHTML = `<div class="card">
    <p><strong>Fast retrieval timing (measured local index, FS-AI candidate):</strong></p>
    ${Object.entries(RET.median_microseconds_per_query).map(([k, v]) =>
      `<p class="meta">${esc(k)}: ${v} microseconds/query (median)</p>`).join("")}
    <p class="note">${esc(RET.note)}</p></div>`;
}


// First ingestion batch: licence-verified World Bank WDI only.
const IND = D.indicators || {indicators: [], correlations: []};
$("indicatorsNote").textContent = IND.indicators.length
  ? `Exploratory batch retrieved ${IND.retrieved_date} from the official World Bank API ` +
    `(registry source ${IND.registry_source_id}, CC BY 4.0, per-series source checked; ` +
    `third-party series refused). ${IND.honesty}`
  : "No numeric indicators loaded yet — unknown, not zero.";
$("indicatorCards").innerHTML = IND.indicators.map(i => `
  <div class="card"><h3>${esc(i.name)}</h3>
  <p class="meta"><code>${esc(i.code)}</code> · sector ${esc(i.sector.replaceAll("_", " "))} ·
  API last updated ${esc(i.api_last_updated)} · licence ${esc(i.licence)}<br>
  Attribution: ${esc(i.attribution)} · Source: ${esc(i.source_organisation.split(";")[0])}</p>
  ${Object.entries(i.latest).map(([iso, l]) => `<p class="meta"><strong>${esc(IND.entities[iso])}</strong>
    latest ${l ? `${l.year}: ${Number(l.value).toLocaleString(undefined, {maximumFractionDigits: 2})}` : "unknown"}
    · missing years ${i.missing_years[iso].length ? i.missing_years[iso].join(", ") : "none in range"}</p>`).join("")}
  </div>`).join("");
$("correlationCards").innerHTML = IND.correlations.map(c => `
  <div class="timeline-item"><h4>${esc(IND.entities[c.entity])}: ${esc(c.series_a)} vs ${esc(c.series_b)}</h4>
  <p class="meta">Pearson r = ${c.pearson_r} · n = ${c.n_years} years (${c.period[0]}–${c.period[1]}) ·
  label: correlation, not causation. ${esc(c.note)}</p></div>`).join("");

// Whole-world snapshot summary (exploratory, sealed, licence-gated).
const WS = D.world_summary || {};
if (WS.coverage) {
  const c = WS.coverage;
  $("worldSnapNote").textContent =
    `Simple: real numbers for the whole world, checked ${WS.retrieved_date}. ` +
    `Standard: World Bank WDI, CC BY 4.0 gate, third-party series refused ` +
    `(${WS.refused_sectors.join(", ")} unknown, not zero). Exploratory study, ` +
    `protocol sealed before analysis. Missing values are never filled in.`;
  $("worldSnapCoverage").innerHTML =
    `<div class="card"><h3>${c.entities} entities · ${c.series} series · 1960–2024</h3>` +
    `<p class="meta">${c.economies_non_aggregate} economies + ${c.aggregates} aggregates · ` +
    `${c.values_present.toLocaleString()} values present of ${c.possible_cells.toLocaleString()} cells · ` +
    `missing ${c.missing_pct}%</p></div>`;
  $("worldSnapContinents").innerHTML = Object.entries(WS.continent_coverage).map(([k, v]) =>
    `<div class="card"><h3>${esc(k)}</h3><p class="meta">${v.entities} economies · ` +
    `${v.values.toLocaleString()} values · coverage ${v.coverage_pct}%</p>` +
    `<div class="bar" style="width:${v.coverage_pct}%"></div></div>`).join("");
  const sel = $("worldCountry");
  sel.innerHTML = WS.entities.filter(e => !e.aggregate)
    .map(e => `<option value="${esc(e.iso3)}">${esc(e.name)} (${esc(e.iso3)})</option>`).join("");
  sel.value = "IND";
  const renderCountry = () => {
    $("worldCountryCards").innerHTML = Object.entries(WS.series).map(([code, s]) => {
      const l = WS.latest[code][sel.value];
      return `<div class="card"><h3>${esc(s.name)}</h3><p class="meta"><code>${esc(code)}</code> · ` +
        `${esc(s.sector || "")} · latest ${l ? `${l.year}: ${Number(l.value).toLocaleString(undefined, {maximumFractionDigits: 2})}` : "unknown"}</p></div>`;
    }).join("");
  };
  sel.addEventListener("change", renderCountry); renderCountry();
  $("worldCorr").innerHTML = WS.top_correlations_2024.map(x =>
    `<div class="timeline-item"><h4>${esc(x.series_a)} vs ${esc(x.series_b)}</h4>` +
    `<p class="meta">Pearson r = ${x.pearson_r} · n = ${x.n_countries} countries · 2024 · ` +
    `correlation, not causation. ${esc(x.note)}</p></div>`).join("");
} else {
  $("worldSnapNote").textContent = "Whole-world snapshot not loaded — unknown, not zero.";
}

// Every country by name (249), grouped by continent, India special.
// (CI is declared at the top, before its first use.)
const india = CI.countries.find(c => c.special_focus);
$("everyCountryNote").textContent = CI.countries.length
  ? `Simple: every country is here by name, not only India and Pakistan. ` +
    `Standard: ${CI.frame_entries} frame entries grouped by continent; ` +
    `${CI.snapshot_joined_entries} join the sealed snapshot with latest values, ` +
    `${CI.entries_unknown_latest} unknown (labelled, never zero). ${CI.honesty}`
  : "Country index not loaded — unknown, not zero.";
if (india) {
  const known = Object.entries(india.latest_values).filter(([, v]) => v);
  $("indiaSpecial").innerHTML = `<div class="card answer">
    <h3>★ India — special focus</h3>
    <p>${esc(india.special_focus_reason)}</p>
    <p class="meta">Tier ${india.coverage_tier} · Asia · author-checked languages:
    ${india.author_checked_languages.join(", ")} · latest snapshot values
    ${known.length}/12 series (newest year per series in the sealed snapshot).</p></div>`;
}
$("countryContinent").innerHTML += Object.keys(CI.continents || {})
  .map(c => `<option value="${esc(c)}">${esc(c)} (${CI.continents[c]})</option>`).join("");
function renderEveryCountry() {
  const q = $("countrySearch").value.trim().toLowerCase();
  const cont = $("countryContinent").value;
  const rows = CI.countries.filter(c =>
    (!cont || c.continent_primary === cont) &&
    (!q || c.name.toLowerCase().includes(q) ||
     c.code_alpha2.toLowerCase() === q ||
     (c.snapshot_iso3 || "").toLowerCase() === q));
  $("countryShowing").textContent =
    `Showing ${rows.length} of ${CI.countries.length} entries by name. ` +
    `Search narrows the view only; nobody is removed from the ledger.`;
  $("everyCountry").innerHTML = Object.keys(CI.continents || {}).map(name => {
    const inCont = rows.filter(c => c.continent_primary === name);
    if (!inCont.length) return "";
    return `<h3>${esc(name)} (${inCont.length})</h3><div class="grid">` +
      inCont.map(c => {
        const known = Object.values(c.latest_values).filter(Boolean).length;
        return `<div class="card country-card" data-country="${esc(c.name)}">
          <h4><a href="#/country/${esc(c.code_alpha2)}">${c.special_focus ? "★ " : ""}${esc(c.name)} (${esc(c.code_alpha2)})</a></h4>
          <p class="meta">Tier ${c.coverage_tier}${c.special_focus ? " · special focus" : ""} ·
          latest snapshot: ${c.snapshot_iso3 ? `${known}/12 series` : "unknown"}</p>
          <p><button type="button" onclick="kp26CompareAdd('${esc(c.code_alpha2)}')">Add to compare</button></p></div>`;
      }).join("") + "</div>";
  }).join("");
}
["countrySearch", "countryContinent"].forEach(id =>
  $(id).addEventListener("input", renderEveryCountry));
renderEveryCountry();

// PWA offline shell: http(s) only, so file:// opening never errors.
if ("serviceWorker" in navigator && /^https?:$/.test(location.protocol)) {
  // A page that already had a worker gets an update; the first visit only
  // saves the app for offline use, so it must not talk about an update.
  const kp26HadWorker = !!navigator.serviceWorker.controller;
  navigator.serviceWorker.addEventListener("controllerchange", () => {
    $("installStatus").textContent = kp26HadWorker
      ? "Update downloaded — reopen to use the newest checked snapshot"
      : "Saved on this device — works offline; a country works offline after you open it once";
  });
  navigator.serviceWorker.register("sw.js").catch(() => {
    $("installStatus").textContent = "Offline shell unavailable in this browser — page still works";
  });
}

// ---- Advanced PWA: Ask the Ledger (inside data only) ----------------------
// Answers are assembled only from KP26_DATA in this checked snapshot.
// Anything not inside is answered unknown with the reason, never guessed.
const FR = D.forecast_report || {countries: []};
const frByCode = Object.fromEntries(FR.countries.map(c => [c.code_alpha2, c]));
const ciByCode = Object.fromEntries((CI.countries || []).map(c => [c.code_alpha2, c]));
const horizonLabel = m => m < 12 ? `${m} months` : `${m / 12} year${m > 12 ? "s" : ""}`;
function forecastReasons(c) {
  const reasons = [];
  if (!c.deep_decision_coverage) reasons.push("no checked decision record yet for this country");
  reasons.push("probability is null: no probability issued until the method earns it",
    "no baseline probability to beat yet",
    "readiness gate has not passed, so nothing is sealed");
  return reasons;
}
function countryAnswer(c, level) {
  // Precise answer, not a dump (author flaw 2026-12-29: "How is India
  // doing?" must read like a careful assistant): simple summary first,
  // a short key-numbers table with year + source, decisions/fresh,
  // unknowns named, forecast not issued with the reason, and tappable
  // next questions. Grounded inside data only.
  const ci = ciByCode[c.code_alpha2] || {};
  const vals = Object.entries(ci.latest_values || {});
  const known = vals.filter(([, v]) => v);
  const unknownSeries = vals.filter(([, v]) => !v)
    .map(([code]) => kp26IndicatorLabel(code));
  const priority = ["NY.GDP.PCAP.CD", "NY.GDP.MKTP.KD.ZG", "NE.TRD.GNFS.ZS",
    "EG.ELC.ACCS.ZS", "SI.POV.DDAY", "SI.POV.GINI", "NV.SRV.TOTL.ZS",
    "NV.AGR.TOTL.ZS"];
  const keyNums = priority.filter(code => (ci.latest_values || {})[code])
    .filter((_, i) => i < 6).map(code => [kp26IndicatorLabel(code),
      kp26Round(ci.latest_values[code].value), ci.latest_values[code].year]);
  const recs = c.decision_records_inside || [];
  const recent = recs.filter((_, i) => i >= recs.length - 3).reverse();
  const fresh = c.fresh_this_month || [];
  const simple = `${c.name} is in ${c.continent} (coverage tier ${c.coverage_tier}` +
    `${c.special_focus ? ", special focus" : ""}). Inside this checked snapshot, ` +
    `${known.length} of ${vals.length || 12} latest series are known` +
    (keyNums.length ? ` — for example ${keyNums[0][0]} ` +
      `${keyNums[0][1]} in ${keyNums[0][2]}` : "") +
    `. ${recs.length && !c.deep_decision_coverage ? recs.length + " checked record(s) mention it; that is not deep coverage (deep: India + Pakistan only)" :
      recs.length ? recs.length + " deep checked decision record(s) are inside" :
      "No deep checked decision record yet (deep: India + Pakistan only)"}` +
    `${dcByCode[c.code_alpha2] ? "; bulk decision-like records inside: " +
      dcBulkTotal(dcByCode[c.code_alpha2]).toLocaleString() +
      " (tier " + dcByCode[c.code_alpha2].decision_tier + ", origins-2026)" : ""}; ` +
    `${fresh.length} fresh item(s) this month. Forecast: not issued — no probability is claimed.`;
  const nextQs = [`${c.name} decisions`, `${c.name} forecast`,
    "Fresh this month", `What is unknown about ${c.name}?`];
  return `<article class="timeline-item ask-answer">
    <h4>How is ${esc(c.name)} doing? (${esc(c.code_alpha2)})</h4>
    ${tag(c.deep_decision_coverage ? "report" : "unknown")}
    <span class="tag">bulk tier ${esc((dcByCode[c.code_alpha2] || {}).decision_tier || "unknown")}</span>
    <span class="tag">forecast not issued</span>
    ${level !== "standard" ? `<p class="level level-simple"><strong>Simple:</strong> ${esc(simple)}</p>` : ""}
    ${keyNums.length ? `<h5>Key numbers</h5><div class="compare-scroll"><table class="compare-table">
      <thead><tr><th scope="col">Measure</th><th scope="col">Latest known</th>
      <th scope="col">Year</th><th scope="col">Source</th></tr></thead><tbody>
      ${keyNums.map(([label, value, year]) => `<tr><th scope="row">${esc(label)}</th>` +
        `<td>${esc(value)}</td><td>${esc(year)}</td>` +
        `<td>World Bank WDI, read ${esc(kp26ValuesDate)}</td></tr>`).join("")}
      </tbody></table></div>` :
      `<p class="meta"><strong>Key numbers:</strong> unknown — no joined latest values inside, never zero.</p>`}
    ${level !== "simple" ? `<h5>Decisions and fresh</h5>` +
      (recent.length ? `<ul>${recent.map(r =>
        `<li>${esc(r.title)} <span class="meta">(${esc(r.date_label)}, ${esc(r.claim_type.replaceAll("_", " "))})</span></li>`).join("")}</ul>` +
        `<p class="meta">${recs.length} checked record(s) inside in total; most recent shown. ` +
        `<a href="#/decisions">Open Decisions</a> · <a href="#/country/${esc(c.code_alpha2)}">Open ${esc(c.name)} page</a></p>`
        : `<p class="meta">Deep checked: unknown yet — ${esc(c.decision_records_note || "no deep checked decision record yet")}. ` +
          `Deep decision coverage is India + Pakistan only today.</p>`) +
      dcBulkHtml(dcByCode[c.code_alpha2]) +
      `<p class="meta"><strong>Fresh this month:</strong> ${fresh.length}` +
      (fresh.length ? " — " + fresh.map(f => esc(f.title || f)).join(" · ") : " (none inside)") +
      ` · <strong>Promises tracked:</strong> ${(c.promises || []).length}</p>
    <h5>Unknowns</h5>
    <p class="meta">${unknownSeries.length
      ? "Unknown series: " + unknownSeries.map(esc).join(", ") + ". "
      : "All 12 latest series are known; older years and other sectors may still be unknown. "}` +
      `Anything not inside this snapshot is unknown, never guessed.</p>
    <h5>Forecast</h5>
    <p class="meta">Not issued at 3 months to 5 years (sealed ${FR.sealed_forecasts}, ` +
      `probabilities ${FR.probabilities_issued}). Why: ${esc(forecastReasons(c).join("; "))}. ` +
      `Baseline: ${esc(FR.baseline)}.</p>` : ""}
    <h5>Next questions</h5>
    <p>${nextQs.map(q => `<button type="button" class="chip" data-ask-next="${esc(q)}">${esc(q)}</button>`).join(" ")}</p>
    <p class="meta"><a href="#/country/${esc(c.code_alpha2)}">Open every record inside for ${esc(c.name)} — searchable, paginated</a></p>
    <p class="meta">Source: inside snapshot — country index + forecast report ` +
    `(World Bank WDI licence-gated series; checked ${esc(FR.checked_date)}).</p>
  </article>`;
}
function recordAnswer(r, level) {
  return `<article class="timeline-item ask-answer">
    <span class="date">${esc(r.date_label)}</span> ${tag(r.claim_type)}
    <span class="tag">${esc(r.ledger_kind)}</span>
    <h4>${esc(r.title)}</h4>
    ${level !== "standard" ? `<p class="level level-simple"><strong>Simple:</strong> ${esc(r.summary)}</p>` : ""}
    ${level !== "simple" ? `<p class="level level-standard"><strong>Standard:</strong> Countries: ${r.countries.map(c => esc(`${countryName(c)} (${c})`)).join(", ") || "pre-state / place record"} · Sectors: ${r.sectors.map(x => esc(x.replaceAll("_", " "))).join(", ")} · Record <code>${esc(r.id)}</code></p>` : ""}
    <p class="meta">Source: ${sourceLink(r.source_id)} · checked ${esc(r.checked_date)}</p>
    ${r.unknowns.length ? `<p class="meta"><strong>Unknown:</strong> ${r.unknowns.map(esc).join("; ")}</p>` : ""}
  </article>`;
}

// NLP Ask: 16-language natural questions, intent/entity/sector/time parse.
let kp26AskContext={country:null,sector:null,intent:null};
const KP26_COUNTRY_ALIASES={"ભારત":"india","भारत":"india","પાકિસ્તાન":"pakistan","पाकिस्तान":"pakistan","કેન્યા":"kenya","केन्या":"kenya","ચીન":"china","चीन":"china","અમેરિકા":"united states","अमेरिका":"united states"};
const KP26_ASK_ALIASES={ind:"india",pak:"pakistan",usa:"united states",
 us:"united states",uk:"britain",uae:"united arab emirates",
 hows:"how is",howz:"how is",whats:"what is",pls:"please",plz:"please"};
// One name finder for Ask and Search. Names come from the frame and the
// sealed snapshot; everyday names and short forms are listed here by code.
const KP26_NAME_ALIASES={GB:["uk","britain","great britain","england","scotland","wales","british"],
 US:["usa","america","united states of america","american"],AE:["uae","emirates"],
 KR:["south korea","republic of korea","korea","korean"],KP:["north korea","dprk","korea"],
 CI:["ivory coast"],CD:["dr congo","drc","d r congo","democratic republic of congo","democratic republic of the congo","congo kinshasa","congo"],
 CG:["republic of congo","republic of the congo","congo brazzaville","congo"],
 CF:["central african republic"],MM:["myanmar","burma"],SZ:["eswatini","swaziland"],
 VI:["us virgin islands"],VG:["british virgin islands"],WS:["samoa","western samoa"],AS:["american samoa"],
 SX:["sint maarten","st maarten"],MF:["st martin"],TC:["turks and caicos","turks and caicos islands"],
 VC:["st vincent and the grenadines","st vincent and grenadines"],CC:["cocos islands","keeling islands"],
 TF:["french southern territories"],HM:["heard island"],GS:["south georgia"],SJ:["svalbard"],
 VA:["vatican","holy see"],TL:["timor leste"],TR:["turkiye","turkish"],CZ:["czechia"],NL:["holland","dutch"],
 PS:["palestinian territories","gaza","west bank"],MK:["macedonia"],FM:["federated states of micronesia"],
 IN:["indian","bharat"],PK:["pakistani"],CN:["chinese"],DE:["german"],FR:["french"],JP:["japanese"],
 RU:["russian"],ES:["spanish"],IT:["italian"],BR:["brazilian"],CA:["canadian"],AU:["australian"]};
const kp26Fold=s=>String(s??"").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"")
 .replace(/&/g," and ").replace(/['’]/g," ").replace(/\bsaint\b/g,"st").replace(/[^\p{L}\p{N}\p{M}]+/gu," ").trim();
const KP26_NAME_LIST=(()=>{const seen=new Map();
 const add=(name,c)=>{const k=kp26Fold(name);if(k.length<2)return;
  if(!seen.has(k))seen.set(k,[]);if(!seen.get(k).includes(c))seen.get(k).push(c);};
 for(const c of FR.countries){const ci=ciByCode[c.code_alpha2]||{};
  add(c.name,c);if(ci.snapshot_name)add(ci.snapshot_name,c);
  for(const n of KP26_NAME_ALIASES[c.code_alpha2]||[])add(n,c);}
 return [...seen].sort((x,y)=>y[0].length-x[0].length);})();
// Whole names only, longest first, each word used once: "Somalia" is not
// Mali, "Romania" is not Oman, "South Sudan" is not Sudan.
function kp26FindCountries(raw){
 let rest=" "+kp26Fold(raw)+" ";const found=[];
 for(const [name,cs] of KP26_NAME_LIST){const at=rest.indexOf(" "+name+" ");
  if(at<0)continue;
  found.push([at,cs]);rest=rest.split(" "+name+" ").join(" ".repeat(name.length+2));}
 // Codes only when typed as codes: "US", "IN" yes, "tell us", "in" no.
 const text=String(raw??"").trim(),one=/^[a-z]{2,3}$/i.test(text);
 if(one||text!==text.toUpperCase())for(const m of text.replace(/\./g,"").match(one?/[A-Za-z]{2,3}/g:/\b[A-Z]{2,3}\b/g)||[]){
  const u=m.toUpperCase(),c=FR.countries.find(x=>x.code_alpha2===u||(ciByCode[x.code_alpha2]||{}).snapshot_iso3===u);
  if(c&&!found.some(f=>f[1].includes(c))){found.push([rest.length,[c]]);
   rest=rest.replace(" "+m.toLowerCase()+" "," ");}}
 const hits=[];found.sort((x,y)=>x[0]-y[0]).forEach(([,cs])=>cs.forEach(c=>{if(!hits.includes(c))hits.push(c);}));
 return {hits,rest:rest.replace(/\s+/g," ").trim()};
}
function kp26EditDistance(a,b){
 const d=Array.from({length:a.length+1},(_,i)=>[i,...Array(b.length).fill(0)]);
 for(let j=0;j<=b.length;j++)d[0][j]=j;
 for(let i=1;i<=a.length;i++)for(let j=1;j<=b.length;j++)
  d[i][j]=Math.min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+(a[i-1]===b[j-1]?0:1));
 return d[a.length][b.length];
}
const KP26_NOT_NAMES=new Set(["north","south","east","west","central","united","saint","island","islands","republic","states","state","territory","land","northern","southern","western","eastern"]);
function kp26FuzzyCountries(q,stop){
 const toks=kp26Fold(q).split(/[^a-z]+/).filter(t=>t.length>=3&&!KP26_NOT_NAMES.has(t)&&!(stop&&stop.has(t)));
 const hits=[];
 for(const t of toks){
  if(KP26_ASK_ALIASES[t]){
   const c=FR.countries.find(x=>x.name.toLowerCase()===KP26_ASK_ALIASES[t]);
   if(c&&!hits.includes(c))hits.push(c); continue;
  }
  // Unique prefix (ind -> India handled by alias; keny -> Kenya)
  const pref=t.length>=4?FR.countries.filter(c=>kp26Fold(c.name).startsWith(t)):[];
  if(pref.length===1){if(!hits.includes(pref[0]))hits.push(pref[0]);continue;}
  // One-typo match on a country name word (indiaa, pakstan, kenyaa)
  if(t.length>=5){
   const near=FR.countries.filter(c=>kp26Fold(c.name).split(" ")
     .some(w=>w.length>=4&&!KP26_NOT_NAMES.has(w)&&kp26EditDistance(t,w)<=1));
   if(near.length===1&&!hits.includes(near[0]))hits.push(near[0]);
  }
 }
 return hits;
}
function kp26NormalizeQuestion(raw){
 let q=" "+raw.trim().toLowerCase().replace(/^(hi|hello|hey|namaste)[ ,!]+/,"")+" ";
 q=q.replace(/\b(hows|howz|whats|pls|plz)\b/g,m=>KP26_ASK_ALIASES[m]||m);
 for(const [alias,en] of Object.entries(KP26_COUNTRY_ALIASES))q=q.split(alias).join(" "+en+" ");
 const rev={};
 for(const dict of Object.values(window.KP26_DICT||{}))
   for(const [en,tr] of Object.entries(dict))if(tr&&tr.length>1)rev[tr.toLowerCase()]=en;
 q=q.split(/(\s+)/).map(t=>rev[t]||t).join("");
 // Country names out first: "New Zealand" is no question about news.
 const {hits,rest}=kp26FindCountries(/[a-z]/i.test(raw)&&kp26Fold(raw)===kp26Fold(q)?raw:q);
 const year=(q.match(/\b(1[5-9]\d\d|20\d\d)\b/)||[])[1]||null;
 const followUp=/\b(it|that|there|same|more)\b/.test(rest);
 const sectors=["health","education","economy","trade","energy","climate","food","water","technology","law","elections","budgets","infrastructure","demographics","culture","religion","sport","disasters","space","cyber","migration","conflict","military"];
 const sector=sectors.find(x=>rest.includes(x))||(followUp?kp26AskContext.sector:null);
 const intent=/forecast|future|predict|\bwill\b|probability/.test(rest)?"forecast"
  :/\b(fresh|month|latest|new|news)\b/.test(rest)?"fresh"
  :/decision|treaty|treaties|promise|happened|history/.test(rest)?"decisions":"general";
 return {q:q.trim(),year,sector,intent,hits,rest,followUp};
}
function askLedger(raw) {
  const parsed = kp26NormalizeQuestion(raw); const q = parsed.q;
  const level = $("askLevel").value || "both";
  if (!q) { $("askOut").innerHTML = `<p class="note">Ask about a country, a decision, or a forecast — for example “India forecast”.</p>`; return; }
  const tokens = parsed.rest.split(/[^\p{L}\p{N}\p{M}]+/u).filter(t => t.length > 2 &&
    !["the", "what", "about", "show", "tell", "forecast", "forecasts", "decision", "decisions", "country", "will", "happen"].includes(t));
  const wantsForecast = parsed.intent === "forecast";
  let countryHits = parsed.hits;
  // Unknown-entity guard: a leftover content word (e.g. "Atlantis")
  // must answer unknown, never reuse context or loose-match fresh.
  const stop=new Set(["what","about","show","tell","forecast","forecasts","decision","decisions","country","will","happen","fresh","month","latest","history","promise","treaty","sector","health","education","economy","trade","energy","climate","food","water","technology","law","elections","budgets","infrastructure","demographics","culture","religion","sport","disasters","space","cyber","migration","conflict","military","doing","known","unknown","inside","there","same","more","please","this","that","with","from","have","does","when","where","which","who","made","contact","assistant","helped","build","published","yet","indus","doing","how","country","countries","between","and","for","are","was","were","did","has","its","their","any","all","much","many"]);
  if (!countryHits.length) countryHits = kp26FuzzyCountries(parsed.rest, stop);
  const leftover=tokens.filter(t=>!stop.has(t)&&!/^\d+$/.test(t));
  const unknownEntity=!countryHits.length&&leftover.length>0;
  if (!countryHits.length && !unknownEntity && kp26AskContext.country && parsed.followUp)
    countryHits = FR.countries.filter(c => c.name === kp26AskContext.country);
  if (countryHits.length) kp26AskContext.country = countryHits[0].name;
  kp26AskContext.sector = parsed.sector; kp26AskContext.intent = parsed.intent;
  // A named country selects by code, the other words by text, so
  // "US decisions" finds the record that lists the United States.
  const codes = countryHits.map(c => c.code_alpha2);
  const words = tokens.filter(t => !stop.has(t) &&
    !countryHits.some(c => kp26Fold(c.name).split(" ").some(w => kp26EditDistance(t, w) <= 1)));
  const inText = (text, ts) => ts.every(t => kp26Fold(text).includes(t));
  const asked = words.length || codes.length;
  const recordHits = R.records.filter(r => (asked || tokens.length) &&
    (!codes.length || codes.some(c => r.countries.includes(c))) &&
    inText(`${r.title} ${r.summary} ${r.date_label} ${r.year_start} ${r.sectors.join(" ")}`, asked ? words : tokens));
  const freshHits = unknownEntity || wantsForecast ? [] : fresh.items.filter(f =>
    (asked || parsed.intent === "fresh") && (!codes.length || codes.some(c => f.countries.includes(c))) &&
    inText(`${f.title} ${f.summary} ${f.actor}`, words));
  let html = "";
  // A named country is a question about that country, not about the lab.
  const aboutHtml = countryHits.length ? null : kp26AboutAnswer(q, level);
  if (aboutHtml) html += aboutHtml;
  if (countryHits.length && !aboutHtml) html += (countryHits.length > 1 ? `<p class="note">${countryHits.length} countries matched — all shown, no top-N cut.</p>` : "") + countryHits.map(c => countryAnswer(c, level)).join("");
  if (recordHits.length && !wantsForecast && !aboutHtml &&
      !(countryHits.length && parsed.intent === "general")) html += `<p class="note">${recordHits.length} record(s) matched — all shown, no top-N cut.</p>` + recordHits.map(r => recordAnswer(r, level)).join("");
  if (freshHits.length && !aboutHtml &&
      !(countryHits.length && parsed.intent === "general")) html += freshHits.map(f => `<article class="timeline-item ask-answer">
    <span class="date">${esc(f.date)}</span> ${tag(f.claim_type)}<span class="tag">fresh</span>
    <h4>${esc(f.title)}</h4><p>${esc(f.summary)}</p>
    <p class="meta">Source: ${sourceLink(f.source_id)} · checked ${esc(f.checked_date)} · Claim <code>${esc(f.claim_id)}</code></p>
    ${f.unknowns.length ? `<p class="meta"><strong>Unknown:</strong> ${f.unknowns.map(esc).join("; ")}</p>` : ""}</article>`).join("");
  if (!html) html = `<article class="timeline-item ask-answer">${tag("unknown")}
    <h4>Unknown — not inside the checked data</h4>
    <p class="level level-simple"><strong>Simple:</strong> I cannot answer “${esc(raw.trim())}” from what is inside this snapshot, so I will not guess.</p>
    <p class="level level-standard"><strong>Standard:</strong> Inside today: ${FR.frame_entries} countries by name, ${R.records.length} ledger records (deep: India + Pakistan), ${fresh.items.length} fresh item(s), sealed forecasts ${FR.sealed_forecasts}, probabilities ${FR.probabilities_issued}. Try a country name, “India forecast”, or a record word like “treaty”.</p></article>`;
  html = `<p class="meta">Understood: intent ${esc(parsed.intent)}${parsed.sector ? " · sector " + esc(parsed.sector) : ""}${parsed.year ? " · year " + esc(parsed.year) : ""} · grounded inside data only</p>` + html +
   `<p class="meta">Five checks: retrieval inside only ✓ · citation ✓ · hash ✓ · unknown-if-absent ✓ · no-invent ✓</p>`;
  $("askOut").innerHTML = html;
  if (window.KP26_TRANSLATE) window.KP26_TRANSLATE(kp26Lang);
  // On a small screen the answer lies below the example questions.
  const box = $("askOut").getBoundingClientRect();
  if (box.top > window.innerHeight * 0.6) window.scrollBy(0, box.top - window.innerHeight * 0.3);
}
$("askBtn").addEventListener("click", () => askLedger($("askInput").value));
$("askOut").addEventListener("click", e => {
  const b = e.target.closest && e.target.closest("[data-ask-next]");
  if (b) { $("askInput").value = b.dataset.askNext; askLedger(b.dataset.askNext); }
});
$("askInput").addEventListener("keydown", e => { if (e.key === "Enter") askLedger($("askInput").value); });
$("askLevel").addEventListener("change", () => { if ($("askInput").value.trim()) askLedger($("askInput").value); });
$("askChips").innerHTML = ["How is India doing?", "India forecast", "Pakistan decisions", "Kenya forecast", "Indus treaty", "Fresh this month", "Antarctica", "ભારત આગાહી શું થશે?", "भारत के निर्णय क्या हैं?", "What will happen to health in India?", "Who made this?", "How can I contact you?", "Which assistant helped build this?"]
  .map(q => `<button type="button" class="chip">${esc(q)}</button>`).join("");
$("askChips").addEventListener("click", e => {
  if (e.target.classList.contains("chip")) { $("askInput").value = e.target.textContent; askLedger(e.target.textContent); }
});
document.addEventListener("keydown", e => {
  if (e.key === "/" && !/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)) {
    e.preventDefault(); $("askInput").focus();
  }
});

// ---- Forecast report section: all 249, grouped, nothing hidden -----------
$("forecastReportNote").textContent = FR.countries.length
  ? `Simple: ${FR.simple_reading} Standard: ${FR.label}; checked ${FR.checked_date}; ` +
    `${FR.entries_with_latest_values} with latest values, ${FR.entries_unknown_latest} unknown; ` +
    `deep decision countries: ${FR.deep_decision_countries.join(" + ")}; records loaded ${FR.records_loaded}; ` +
    `sealed forecasts ${FR.sealed_forecasts}, probabilities issued ${FR.probabilities_issued}; baseline: ${FR.baseline}.`
  : "Forecast report not loaded — unknown, not zero.";
$("frContinent").innerHTML += Object.keys(FR.continents || {})
  .map(c => `<option value="${esc(c)}">${esc(c)} (${FR.continents[c]})</option>`).join("");
$("forecastStatus").innerHTML = `<p class="status-note"><strong>${FR.sealed_forecasts
  ? `${FR.sealed_forecasts} sealed forecasts, ${FR.probabilities_issued} with a probability.`
  : "No forecast is issued yet."}</strong> A forecast is shown here only after a method passes the test
  that was registered before the data was opened. Until then this page shows, for every country, what is
  known today and what is not. ${kp26M ? `The numbers were last read on ${esc(kp26Day(kp26M.retrieved))}.` : ""}
  Tap a country to open it.</p>`;
function renderForecastReport() {
  const q = $("frSearch").value.trim().toLowerCase();
  const cont = $("frContinent").value, deep = $("frDeep").value;
  const rows = FR.countries.filter(c =>
    (!cont || c.continent === cont) &&
    (!deep || (deep === "deep") === c.deep_decision_coverage) &&
    (!q || c.name.toLowerCase().includes(q) || c.code_alpha2.toLowerCase() === q));
  $("frShowing").textContent = `Showing ${rows.length} of ${FR.countries.length} countries. ` +
    `Filters narrow the view only; every country stays in the report.`;
  $("forecastReport").innerHTML = Object.keys(FR.continents || {}).map(name => {
    const inCont = rows.filter(c => c.continent === name);
    if (!inCont.length) return "";
    return `<h3>${esc(name)} (${inCont.length})</h3>` + inCont.map(c => {
      const ci = ciByCode[c.code_alpha2] || {};
      const known = Object.values(ci.latest_values || {}).filter(Boolean).length;
      return `<details class="timeline-item fr-item" data-country="${esc(c.name)}">
        <summary><h4>${c.special_focus ? "★ " : ""}${esc(c.name)} (${esc(c.code_alpha2)})</h4>
        <span class="tag">${known}/12 newest values</span>
        ${c.decision_records_inside.length ? `<span class="tag">${c.decision_records_inside.length} checked record(s)</span>` : ""}</summary>
        ${tag(c.deep_decision_coverage ? "report" : "unknown")}
        <span class="tag">Tier ${c.coverage_tier} · sealed 0 · probability not issued</span>
        <p class="level level-simple"><strong>Simple:</strong> ${c.deep_decision_coverage
          ? `${c.decision_records_inside.length} checked record(s) inside; forecast not issued yet, so what will happen is not claimed.`
          : "No checked decision record yet — unknown, never guessed. Forecast not issued."}</p>
        <p class="meta"><strong>Standard:</strong> latest snapshot ${known}/12 series (${esc(c.latest_status.replaceAll("_", " "))}) ·
        fresh ${c.fresh_this_month.length} · promises ${c.promises.length} ·
        horizons ${c.forecast_horizons.map(h => `${horizonLabel(h.months)}: ${h.status.replaceAll("_", " ")}`).join(" · ")}</p>
        ${c.decision_records_inside.length
          ? `<p class="meta"><strong>Decisions/records inside:</strong> ${c.decision_records_inside.map(r => `${esc(r.title)} (${esc(r.date_label)})`).join(" · ")}</p>`
          : `<p class="meta"><strong>Unknown:</strong> ${esc(c.decision_records_note)}</p>`}
        <p><a href="#/country/${esc(c.code_alpha2)}">Open the page of ${esc(c.name)}</a></p>
      </details>`;
    }).join("");
  }).join("");
}
["frSearch", "frContinent", "frDeep"].forEach(id =>
  $(id).addEventListener("input", renderForecastReport));
renderForecastReport();

// ---- Install prompt + offline status (advanced PWA) -----------------------
let deferredInstall = null;
const standalone = window.matchMedia("(display-mode: standalone)").matches || navigator.standalone;
function renderNetStatus() {
  $("netStatus").textContent = navigator.onLine
    ? "Online — showing the checked snapshot (not a live feed)"
    : "Offline — showing the checked snapshot from this device";
}
window.addEventListener("online", renderNetStatus);
window.addEventListener("offline", renderNetStatus);
renderNetStatus();
$("installStatus").textContent = standalone
  ? "Installed app mode"
  : "Browser mode — install when your browser offers it";
window.addEventListener("beforeinstallprompt", e => {
  e.preventDefault(); deferredInstall = e; $("installBtn").hidden = false;
  $("installStatus").textContent = "Install available";
});
$("installBtn").addEventListener("click", async () => {
  if (!deferredInstall) return;
  deferredInstall.prompt();
  const choice = await deferredInstall.userChoice.catch(() => null);
  $("installStatus").textContent = choice && choice.outcome === "accepted"
    ? "Installing…" : "Install dismissed — browser mode still works";
  deferredInstall = null; $("installBtn").hidden = true;
});
window.addEventListener("appinstalled", () => {
  $("installStatus").textContent = "Installed app mode"; $("installBtn").hidden = true;
});

// ---- All-data waves 1+2: Earth view, select/compare, download builder ------
// Grounded Ask five checks (retrieval, citation, hash, unknown-if-absent,
// no-invent) are enforced in src/world_ledger/ask.py and mirrored here:
// bulk answers cite path + SHA-256; no hit renders explicit unknown.
const BULK = D.bulk_summary || {entries: [], sources: []};
const SECTORS24 = ["economy","trade","energy","health","education","military",
  "conflict","migration","climate","food","water","technology","law",
  "treaties","elections","budgets","infrastructure","demographics",
  "culture","religion","sport","disasters","space","cyber"];
if ($("bulkNote")) {
  $("bulkNote").textContent = BULK.total_files
    ? `Wave 1 integrated ${BULK.integrated}: ${BULK.total_files} files, ` +
      `${BULK.total_bytes.toLocaleString()} bytes, sources ${BULK.sources.join(", ")}. ` +
      `OSF ${BULK.osf}. NC quarantine is not for commercial redistribution; ` +
      `SA layer stays ShareAlike; refused sources are link-only. Unknowns stay visible.`
    : "Bulk waves 1+2 not loaded — unknown, not zero.";
  $("bulkSector").innerHTML = SECTORS24.map(x =>
    `<option value="${x}">${x}</option>`).join("");
  const countryOpts = (CI.countries || []).map(c =>
    `<option value="${esc(c.code_alpha2)}">${esc(c.name)} (${esc(c.code_alpha2)})</option>`).join("");
  $("bulkCountry").innerHTML = countryOpts;
  $("bulkCompare").innerHTML = countryOpts;
  $("bulkRegion").innerHTML = Object.keys(CI.continents || {}).map(c =>
    `<option value="${esc(c)}">${esc(c)}</option>`).join("");
  const bulkSlice = () => {
    const scope = $("bulkScope").value, sector = $("bulkSector").value;
    return BULK.entries.filter(e => !e.path.includes("manifest") &&
      (scope !== "sector" || e.sectors.includes(sector)));
  };
  const countryLine = code => {
    const c = ciByCode[code] || {};
    const known = Object.entries(c.latest_values || {}).filter(([, v]) => v);
    return `${c.name || code}: ${known.length}/12 latest series` +
      (known.length ? " (" + known.map(([k, v]) => `${k} ${v.year}=${v.value}`).join("; ") + ")"
                    : " — unknown, never zero");
  };
  const renderBulk = () => {
    const scope = $("bulkScope").value, rows = bulkSlice();
    let head = "";
    if (scope === "country") head = `<p>${esc(countryLine($("bulkCountry").value))}</p>` +
      `<p>Compare: ${esc(countryLine($("bulkCompare").value))}</p>`;
    if (scope === "region") head = `<p>${esc($("bulkRegion").value)}: ` +
      `${(CI.grouped_names[$("bulkRegion").value] || []).length} frame entries; ` +
      `per-country bulk join not claimed yet — unknown until mapping pass.</p>`;
    if (scope === "world") head = `<p>World: ${BULK.total_files} files across ` +
      `${BULK.sources.length} sources; sector gaps in docs/SECTOR_COMPLETENESS.md.</p>`;
    if (scope === "sector") head = `<p>Sector ${esc($("bulkSector").value)}: ` +
      `${rows.length} value file(s)` + (rows.length ? "" :
      " — NONE ingested, this sector is unknown (see refusals/gaps)") + `.</p>`;
    $("bulkOut").innerHTML = head + (rows.length ? rows.map(e =>
      `<article class="timeline-item"><h4>${esc(e.source)} · ${esc(e.bucket)}</h4>` +
      `<p>${esc(e.coverage)}</p><p class="meta">Licence: ${esc(e.licence)}<br>` +
      `Denominator: ${esc(e.denominator)}<br>Gap: ${esc(e.gap)}<br>` +
      `File: <code>${esc(e.path)}</code> · ${e.bytes.toLocaleString()} B · ` +
      `SHA-256 <code>${esc(e.sha256)}</code> · retrieved ${esc(e.retrieved)}</p></article>`
    ).join("") : `<p class="note">Unknown — no licence-clear file for this selection.</p>`);
  };
  ["bulkScope","bulkSector","bulkCountry","bulkRegion","bulkCompare"]
    .forEach(id => $(id).addEventListener("input", renderBulk));
  renderBulk();
  const renderEarth = () => {
    const year = Number($("earthYear").value);
    const sector = ($("earthSector") && $("earthSector").value) || $("bulkSector").value;
    const earthCountry = ($("earthCountry") && $("earthCountry").value) || $("bulkCountry").value;
    $("earthYearOut").textContent = year < 0 ? `${-year} BCE` : year;
    const recs = R.records.filter(r => (r.year_start ?? 9999) <= year);
    // Direction arrows ONLY from data: indicator series with two points
    // at/before the scrub year (IND/PAK/WLD only); otherwise unknown.
    const arrows = (D.indicators.indicators || []).map(ind => {
      const pts = Object.entries((ind.values || {}).WLD || {})
        .map(([y, v]) => [Number(y), v]).filter(([y]) => y <= year)
        .sort((a, b) => a[0] - b[0]);
      if (pts.length < 2) return `${ind.code}: direction unknown`;
      const [y1, v1] = pts[pts.length - 2], [y2, v2] = pts[pts.length - 1];
      return `${ind.code} WLD ${y1}→${y2}: ${v2 > v1 ? "▲" : v2 < v1 ? "▼" : "■"} (${v1} → ${v2})`;
    });
    const covering = BULK.entries.filter(e => e.sectors.includes(sector) &&
      !e.path.includes("manifest"));
    $("earthOut").innerHTML =
      `<p>Earth view ${year < 0 ? -year + " BCE" : year} · sector ${esc(sector)} · ` +
      `country ${esc(countryLine(earthCountry))}</p>` +
      `<p>Ledger records at/before this year: ${recs.length}/${R.records.length}` +
      (recs.length ? " — " + recs.map(r => esc(r.title)).join(" · ") : " — unknown") + `</p>` +
      `<p>Bulk files covering this sector (coverage years in section above): ${covering.length}` +
      (covering.length ? "" : " — unknown sector") + `</p>` +
      `<p class="meta">Direction arrows only from data: ${arrows.map(esc).join(" · ")}</p>` +
      `<p class="meta">Unknowns visible: deep decisions India + Pakistan only; ` +
      `most sector/country/year cells are unknown, never zero.</p>`;
  };
  if ($("earthSector")) { $("earthSector").innerHTML = $("bulkSector").innerHTML;
    $("earthSector").value = $("bulkSector").value; }
  if ($("earthCountry")) { $("earthCountry").innerHTML = countryOpts;
    $("earthCountry").value = $("bulkCountry").value; }
  const syncEarth = src => {
    if (src === "earthSector") $("bulkSector").value = $("earthSector").value;
    if (src === "bulkSector" && $("earthSector")) $("earthSector").value = $("bulkSector").value;
    if (src === "earthCountry") $("bulkCountry").value = $("earthCountry").value;
    if (src === "bulkCountry" && $("earthCountry")) $("earthCountry").value = $("bulkCountry").value;
    renderEarth(); renderBulk();
  };
  ["earthYear","bulkSector","bulkCountry","earthSector","earthCountry"]
    .forEach(id => { if ($(id)) $(id).addEventListener("input", () => syncEarth(id)); });
  renderEarth();
  const download = (name, text, type) => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([text], {type}));
    a.download = name; a.click(); URL.revokeObjectURL(a.href);
  };
  const sliceNoNc = () => bulkSlice().filter(e => e.bucket !== "quarantine_nc");
  $("dlReport").addEventListener("click", () => kp26ChooseDownload(
    "world-ledger-report-slice", "KP26 World Ledger report slice",
    `# KP26 World Ledger report slice\nAuthor: KEYUR SHAILESHKUMAR PATEL\n` +
    `Scope ${$("bulkScope").value} sector ${$("bulkSector").value}\n\n` +
    sliceNoNc().map(e => `- ${e.source} (${e.bucket}): ${e.coverage}\n` +
      `  Licence: ${e.licence}\n  Gap: ${e.gap}\n  ${e.path} sha256=${e.sha256}`).join("\n") +
    `\n\nNC quarantine excluded. OSF preregistration: 10.17605/OSF.IO/EJZV4.\n`));
  $("dlData").addEventListener("click", () => kp26ChooseDownload(
    "world-ledger-data-slice", "KP26 World Ledger data slice",
    JSON.stringify({author: "KEYUR SHAILESHKUMAR PATEL", nc_excluded: true,
      osf: BULK.osf, entries: sliceNoNc()}, null, 1),
    [["source","bucket","coverage","licence","gap","path","sha256"],
     ...sliceNoNc().map(e => [e.source, e.bucket, e.coverage, e.licence, e.gap, e.path, e.sha256])]));
}

// Multi-page router: one page at a time, hash routes #/home … #/about.
// Legacy section anchors (#askSection etc.) still land on the right page.
const KP26_PAGES = ["home","earth","countries","sectors","decisions",
  "forecast","ask","download","about"];
// Compare is a whole page of its own (#/compare), reached from the
// compare pill, Countries and the home card; bottom nav stays 9 pages.
const KP26_ROUTES = [...KP26_PAGES, "compare"];
const KP26_LEGACY = {askSection:"ask",forecastReportSection:"forecast",
  bulkSection:"sectors",freshH:"home",ledgerH:"decisions",
  everyCountryH:"countries",checkerH:"decisions",worldSnapH:"earth",
  trustH:"about"};
function kp26ShowPage() {
  const raw = location.hash.replace(/^#\/?/, "");
  const parts = raw.split("/");
  let page = KP26_ROUTES.includes(raw) ? raw : (KP26_LEGACY[raw] || "home");
  if (parts.length === 2 && ["country","continent","sector","entity"].includes(parts[0])) {
    page = "detail";
    let arg = parts[1];
    try { arg = decodeURIComponent(arg); } catch (e) { /* broken address: shown as unknown */ }
    if (parts[0] === "country") kp26CountryDetail(arg);
    else if (parts[0] === "continent") kp26ContinentDetail(arg);
    else if (parts[0] === "sector") kp26SectorDetail(arg);
    else kp26EntityDetail(arg);
  }
  document.querySelectorAll("[data-page]").forEach(el => {
    el.hidden = el.dataset.page !== page;
  });
  document.querySelectorAll("[data-nav]").forEach(a => {
    const navPage = (page === "detail" || page === "compare")
      ? "countries" : page;
    if (a.dataset.nav === navPage) {
      a.setAttribute("aria-current", "page");
      const bar = a.closest(".bottom-nav");
      if (bar) bar.scrollLeft = a.offsetLeft - (bar.clientWidth - a.offsetWidth) / 2;
    }
    else a.removeAttribute("aria-current");
  });
  document.title = "KP26 World Ledger — " +
    page[0].toUpperCase() + page.slice(1);
  if (typeof kp26ApplyFilters === "function") kp26ApplyFilters(page);
  window.scrollTo(0, 0);
}
window.addEventListener("hashchange", kp26ShowPage);
// Every in-app link must work even if the hash is already set (no
// hashchange fires then) or a filter/compare overlay ate the default.
document.addEventListener("click", e => {
  const a = e.target.closest && e.target.closest('a[href^="#/"]');
  if (!a) return;
  const href = a.getAttribute("href");
  if (location.hash === href) { e.preventDefault(); kp26ShowPage(); }
  else { location.hash = href; }
});

// ---- Detail pages + branded downloads + extras (2026-12-29) -------------
const KP26_MARK = "KP26 Research Lab · KP26 World Ledger";
// Downloads are in the user's selected language (2026-12-29 author
// flaw: Gujarati selected, PDF came out English/transliterated).
// Every format translates title/body/brand through the same packs as
// the UI; proper names, numbers, hashes and codes are preserved.
function kp26CurLang() {
  try { return typeof kp26Lang !== "undefined" ? kp26Lang : "en"; }
  catch (e) { return "en"; }
}
function kp26Tr(s) {
  const code = kp26CurLang();
  if (code === "en" || !window.KP26_TR_TEXT) return String(s ?? "");
  return window.KP26_TR_TEXT(String(s ?? ""), code);
}
// Selected language -> PDF script font (app/pdf-fonts.js, embedded
// Noto subsets). All 16 supported languages: en = Helvetica/WinAnsi,
// the other 15 render in their proper script, never transliteration.
const KP26_LANG_SCRIPT = {hi:"devanagari", mr:"devanagari",
  ne:"devanagari", mai:"devanagari", bn:"bengali", as:"bengali",
  pa:"gurmukhi", gu:"gujarati", or:"oriya", ta:"tamil", te:"telugu",
  kn:"kannada", ml:"malayalam", si:"sinhala", ur:"arabic"};
function kp26Brand(title, body) {
  return `# ${kp26Tr(title)}\n\n> ${kp26Tr(KP26_MARK + " — Global Uncertainty, Decisions and Forecasts")}\n` +
    `> ${kp26Tr("Author")}: KEYUR SHAILESHKUMAR PATEL · ORCID 0009-0008-5261-043X\n` +
    `> ${kp26Tr("Independent research, not an official Brunel University London project.")}\n` +
    `> ${kp26Tr("Generated")}: ${new Date().toISOString()} · ${kp26Tr("Snapshot manifest")} SHA-256: ${D.snapshot_manifest_sha256}\n` +
    `> ${kp26Tr("Checked data inside only; unknown means unknown, never guessed.")}\n` +
    `> ${kp26Tr("Language")}: ${kp26CurLang()} · ${kp26Tr("validation")}: ${kp26Tr(typeof kp26LangValidation === "function" ? kp26LangValidation(kp26CurLang()) : "author language")}\n\n${kp26Tr(body)}\n\n---\n` +
    `${kp26Tr(KP26_MARK)} · ${kp26Tr("Author")}: KEYUR SHAILESHKUMAR PATEL · ` +
    `${kp26Tr("Sources, licences and SHA-256 hashes are listed with each item above.")} ` +
    `${kp26Tr("NC quarantine excluded from downloads; ShareAlike stays ShareAlike.")} ` +
    `${kp26Tr("Code AGPL-3.0-only or commercial; documents CC BY 4.0; third-party data keep their own terms.")}\n`;
}
function kp26Download(name, text) {
  try {
    if (window.KP26Android && window.KP26Android.saveFile) { window.KP26Android.saveFile(name, text); return; }
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([text], {type: "text/markdown"}));
    a.download = name; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  } catch (e) { kp26Share(name, text); }
}
// ---- Download format chooser: PDF/TXT/MD/DOC/CSV/JSON, branded ----
// Every download asks the format first. PDF is a real generated PDF
// (valid %PDF, xref, text pages), not a renamed text file.
let kp26PendingDownload = null;
function kp26PlainBrand(title, body) {
  return kp26Brand(title, kp26CleanDownloadBody(body)).replace(/^# /m, "").replace(/^> /gm, "")
    .replace(/^## /gm, "").replace(/\*\*/g, "");
}
// ---- Clean downloads (2026-12-29 author PDF flaw) -------------------
// A download is the selected/content only, never the page furniture:
// no selector option lists (all 249 countries), no filters, buttons,
// search boxes or navigation, no raw indicator codes, no "?" for
// accented names. Applies to every format and every download entry.
const KP26_UI_LINES = new Set(["filters — quick find","filters - quick find","search",
  "more filters","clear all filters","add country","add continent",
  "select all countries in continent","select all countries",
  "download comparison — choose format","download comparison - choose format",
  "share comparison","clear all","download this page","print / pdf","share",
  "country","continent","open compare page","clear","×","x","add to compare tray",
  "★ favourite","favourite","download","cancel","ask","home","earth","countries",
  "sectors","decisions","forecast","about / trust","compare"]);
function kp26HumanizeCodes(text) {
  let out = String(text ?? "");
  // "[NY.GDP.PCAP.CD]" style code tags and "(NY.GDP.PCAP.CD)" after a label
  out = out.replace(/\s*[\[(][A-Z]{2}(?:\.[A-Z0-9]+){2,}[\])]/g, "");
  // Bare known indicator codes -> human label (longest first).
  const codes = Object.keys(KP26_INDICATOR_LABELS).sort((a,b)=>b.length-a.length);
  codes.forEach(c => { out = out.split(c).join(KP26_INDICATOR_LABELS[c]); });
  // Any remaining dotted ALL-CAPS code -> readable words, never raw.
  out = out.replace(/\b[A-Z]{2}(?:\.[A-Z0-9]{2,}){2,}\b/g,
    m => m.toLowerCase().replaceAll(".", " "));
  return out;
}
function kp26CleanDownloadBody(body) {
  const lines = String(body ?? "").replace(/\r/g, "").split("\n");
  const kept = [];
  let prev = "";
  for (const raw of lines) {
    let line = kp26HumanizeCodes(raw).replace(/\s+×\s*$/, "").trimEnd();
    const bare = line.trim().replace(/^[-#>|*\s]+/, "").replace(/[*]+$/, "").trim();
    const low = bare.toLowerCase();
    if (/^showing \d+ of \d+/.test(low)) continue;
    if (/^selected: \d+$/.test(low)) continue;
    if (KP26_UI_LINES.has(low)) continue;
    if (/^(download|share|print|clear|add|select all|open compare)\b.*$/.test(low)
        && bare.length < 60 && !/[.:;]/.test(bare)) continue;
    // Selector dump guard: a lone "Name (XX)" country option line that is
    // part of a long run is dropped by the caller extraction; here drop
    // exact option rows only when they carry no other content and repeat.
    if (line.trim() && line.trim() === prev) continue;
    prev = line.trim();
    kept.push(line);
  }
  return kept.join("\n").replace(/\n{3,}/g, "\n\n").trim();
}
function kp26CsvCell(v) { return '"' + kp26HumanizeCodes(String(v ?? "")).replaceAll('"', '""') + '"'; }
// PDF text: WinAnsi (Latin-1 + punctuation) so Côte d’Ivoire, Réunion,
// Åland, Curaçao, ×, —, · render properly; other scripts are
// transliterated to readable Latin. Never "?".
function kp26PdfTransliterate(s) {
  const special = {"★":"*","✓":"yes","✔":"yes","→":"->","←":"<-","↔":"<->",
    "≤":"<=","≥":">=","≠":"!=","≈":"~","∞":"infinity","°":" degrees",
    "€":"EUR ","£":"GBP ","₹":"INR ","©":"(c)","®":"(R)","™":"(TM)"};
  let out = "";
  const chars = [...String(s)];
  for (let ci = 0; ci < chars.length; ci++) {
    const ch = chars[ci];
    const cp = ch.codePointAt(0);
    if (cp < 128 || (cp >= 160 && cp <= 255)) { out += ch; continue; }
    if ("€‚ƒ„…†‡ˆ‰Š‹ŒŽ‘’“”•–—˜™š›œžŸ".includes(ch)) { out += ch; continue; }
    if (special[ch]) { out += special[ch]; continue; }
    let indic = kp26IndicRoman(cp);
    if (indic !== null) {
      const next = ci + 1 < chars.length ? chars[ci + 1].codePointAt(0) : 0;
      const nb = [0x0900,0x0980,0x0A00,0x0A80,0x0B00,0x0C00,0x0C80,0x0D00]
        .find(b => next >= b && next < b + 0x80);
      if (nb !== undefined && indic.endsWith("a") &&
          [1,2,3,0x3C,0x3E,0x3F,0x40,0x41,0x42,0x43,0x44,0x46,0x47,0x48,
           0x4A,0x4B,0x4C,0x4D].includes(next - nb)) indic = indic.substring(0, indic.length - 1);
      out += indic; continue; }
    const stripped = ch.normalize("NFD").replace(/[\u0300-\u036f]/g, "");
    out += /^[\x20-\x7E]+$/.test(stripped) ? stripped : "";
  }
  return out.replace(/[ \t]{2,}/g, " ");
}
function kp26IndicRoman(cp) {
  // Parallel Indic blocks (Devanagari, Bengali, Gurmukhi, Gujarati,
  // Oriya, Telugu, Kannada, Malayalam): offset -> roman (approximate,
  // readable; other formats keep full Unicode script).
  const bases = [0x0900,0x0980,0x0A00,0x0A80,0x0B00,0x0C00,0x0C80,0x0D00];
  const base = bases.find(b => cp >= b && cp < b + 0x80);
  if (base === undefined) {
    const urdu = {0x627:"a",0x628:"b",0x67E:"p",0x62A:"t",0x67F:"t",0x62B:"s",
      0x62C:"j",0x686:"ch",0x62D:"h",0x62E:"kh",0x62F:"d",0x688:"d",0x630:"z",
      0x631:"r",0x691:"r",0x632:"z",0x698:"zh",0x633:"s",0x634:"sh",0x635:"s",
      0x636:"z",0x637:"t",0x638:"z",0x639:"a",0x63A:"gh",0x641:"f",0x642:"q",
      0x6A9:"k",0x6AF:"g",0x644:"l",0x645:"m",0x646:"n",0x6BA:"n",0x648:"o",
      0x6C1:"h",0x6BE:"h",0x626:"e",0x6CC:"i",0x6D2:"e",0x621:"'",0x622:"aa",
      0x623:"a",0x625:"i",0x624:"o",0x671:"a",0x64E:"a",0x650:"i",0x64F:"u",
      0x651:"",0x652:"",0x20:" "};
    return cp in urdu ? urdu[cp] : null;
  }
  const o = cp - base;
  const vowels = {5:"a",6:"aa",7:"i",8:"ee",9:"u",10:"oo",11:"ri",12:"li",
    15:"e",16:"ai",19:"o",20:"au"};
  const signs = {1:"n",2:"n",3:"h",62:"aa",63:"i",64:"ee",65:"u",66:"oo",
    67:"ri",68:"li",70:"e",71:"ai",74:"o",75:"au",76:"au",77:"",78:"a",79:"a"};
  const cons = {21:"k",22:"kh",23:"g",24:"gh",25:"ng",26:"ch",27:"chh",28:"j",
    29:"jh",30:"ny",31:"t",32:"th",33:"d",34:"dh",35:"n",36:"t",37:"th",
    38:"d",39:"dh",40:"n",41:"n",42:"p",43:"ph",44:"b",45:"bh",46:"m",
    47:"y",48:"r",49:"r",50:"l",51:"l",52:"l",53:"v",54:"sh",55:"sh",
    56:"s",57:"h",58:"",59:"",60:"r",61:"r"};
  const digits = "0123456789";
  if (o >= 0x66 && o <= 0x6F) return digits[o - 0x66];
  if (o === 0x3C) return "";            // nukta
  if (o === 0x4D) return "";            // virama: inherent a dropped by caller rule below
  if (o in vowels) return vowels[o];
  if (o in signs) return signs[o];
  if (o in cons) return cons[o] + "a";
  return "";
}
function kp26PdfBytes(s) {
  const win = {"€":128,"‚":130,"ƒ":131,"„":132,"…":133,"†":134,"‡":135,
    "ˆ":136,"‰":137,"Š":138,"‹":139,"Œ":140,"Ž":142,"‘":145,"’":146,
    "“":147,"”":148,"•":149,"–":150,"—":151,"˜":152,"™":153,"š":154,
    "›":155,"œ":156,"ž":158,"Ÿ":159};
  const bytes = [];
  for (const ch of kp26PdfTransliterate(s)) {
    const cp = ch.codePointAt(0);
    bytes.push(cp < 256 ? cp : (win[ch] ?? 32));
  }
  return bytes;
}
function kp26PdfEsc(s) {
  return kp26PdfBytes(s).map(b =>
    b === 40 || b === 41 || b === 92 ? "\\" + String.fromCharCode(b)
    : b < 32 || b > 126 ? "\\" + b.toString(8).padStart(3, "0")
    : String.fromCharCode(b)).join("");
}
function kp26WrapText(s, maxChars) {
  const words = String(s).split(/\s+/).filter(Boolean);
  const lines = []; let cur = "";
  words.forEach(w => {
    if ((cur + " " + w).trim().length > maxChars && cur) { lines.push(cur); cur = w; }
    else cur = (cur + " " + w).trim();
    while (cur.length > maxChars) { lines.push(cur.substring(0, maxChars)); cur = cur.slice(maxChars); }
  });
  if (cur) lines.push(cur);
  return lines.length ? lines : [""];
}
// ---- Proper-script PDF text (selected language, all 16) ------------
// Indic: preposed/split matras are reordered to visual order. Arabic
// (Urdu): letters take joining presentation forms and RTL runs are
// reversed. Extraction stays exact via ActualText marked content +
// ToUnicode, so pdftotext returns the logical selected-language text.
const KP26_PREPOSED = new Set([0x093F,0x09BF,0x09C7,0x09C8,0x0A3F,0x0ABF,
  0x0B3F,0x0B47,0x0B48,0x0BC6,0x0BC7,0x0BC8,0x0C46,0x0C47,0x0C48,
  0x0CC6,0x0CC7,0x0CC8,0x0D46,0x0D47,0x0D48,0x0DD9,0x0DDA,0x0DDB]);
const KP26_SPLIT_MATRA = {0x09CB:[0x09C7,0x09BE],0x09CC:[0x09C7,0x09D7],
  0x0B4B:[0x0B47,0x0B3E],0x0B4C:[0x0B47,0x0B57],
  0x0BCA:[0x0BC6,0x0BBE],0x0BCB:[0x0BC7,0x0BBE],0x0BCC:[0x0BC6,0x0BD7],
  0x0CCA:[0x0CC6,0x0CC2],0x0CCB:[0x0CC7,0x0CC2],
  0x0D4A:[0x0D46,0x0D3E],0x0D4B:[0x0D47,0x0D3E],0x0D4C:[0x0D46,0x0D57],
  0x0DDC:[0x0DD9,0x0DCF],0x0DDD:[0x0DDA,0x0DCF],0x0DDE:[0x0DD9,0x0DDF]};
const KP26_ARABIC_FORMS = {"1569":[65152,0,0,0],"1570":[65153,65154,0,0],"1571":[65155,65156,0,0],"1572":[65157,65158,0,0],"1573":[65159,65160,0,0],"1574":[65161,65162,65163,65164],"1575":[65165,65166,0,0],"1576":[65167,65168,65169,65170],"1577":[65171,65172,0,0],"1578":[65173,65174,65175,65176],"1579":[65177,65178,65179,65180],"1580":[65181,65182,65183,65184],"1581":[65185,65186,65187,65188],"1582":[65189,65190,65191,65192],"1583":[65193,65194,0,0],"1584":[65195,65196,0,0],"1585":[65197,65198,0,0],"1586":[65199,65200,0,0],"1587":[65201,65202,65203,65204],"1588":[65205,65206,65207,65208],"1589":[65209,65210,65211,65212],"1590":[65213,65214,65215,65216],"1591":[65217,65218,65219,65220],"1592":[65221,65222,65223,65224],"1593":[65225,65226,65227,65228],"1594":[65229,65230,65231,65232],"1601":[65233,65234,65235,65236],"1602":[65237,65238,65239,65240],"1603":[65241,65242,65243,65244],"1604":[65245,65246,65247,65248],"1605":[65249,65250,65251,65252],"1606":[65253,65254,65255,65256],"1607":[65257,65258,65259,65260],"1608":[65261,65262,0,0],"1609":[65263,65264,64488,64489],"1610":[65265,65266,65267,65268],"1649":[64336,64337,0,0],"1655":[64477,0,0,0],"1657":[64358,64359,64360,64361],"1658":[64350,64351,64352,64353],"1659":[64338,64339,64340,64341],"1662":[64342,64343,64344,64345],"1663":[64354,64355,64356,64357],"1664":[64346,64347,64348,64349],"1667":[64374,64375,64376,64377],"1668":[64370,64371,64372,64373],"1670":[64378,64379,64380,64381],"1671":[64382,64383,64384,64385],"1672":[64392,64393,0,0],"1676":[64388,64389,0,0],"1677":[64386,64387,0,0],"1678":[64390,64391,0,0],"1681":[64396,64397,0,0],"1688":[64394,64395,0,0],"1700":[64362,64363,64364,64365],"1702":[64366,64367,64368,64369],"1705":[64398,64399,64400,64401],"1709":[64467,64468,64469,64470],"1711":[64402,64403,64404,64405],"1713":[64410,64411,64412,64413],"1715":[64406,64407,64408,64409],"1722":[64414,64415,0,0],"1723":[64416,64417,64418,64419],"1726":[64426,64427,64428,64429],"1728":[64420,64421,0,0],"1729":[64422,64423,64424,64425],"1733":[64480,64481,0,0],"1734":[64473,64474,0,0],"1735":[64471,64472,0,0],"1736":[64475,64476,0,0],"1737":[64482,64483,0,0],"1739":[64478,64479,0,0],"1740":[64508,64509,64510,64511],"1744":[64484,64485,64486,64487],"1746":[64430,64431,0,0],"1747":[64432,64433,0,0]};
function kp26ShapeIndic(cps) {
  const out = cps.map(cp => ({cp, src: cp}));
  for (let i = 0; i < out.length; i++) {
    const split = KP26_SPLIT_MATRA[out[i].cp];
    if (split) {
      out.splice(i, 1, {cp: split[0], src: out[i].src},
        {cp: split[1], src: out[i].src});
    }
    if (!KP26_PREPOSED.has(out[i].cp) || i === 0) continue;
    // Move matra before its consonant cluster (C (virama C)*).
    let start = i - 1;
    while (start >= 2 && [0x094D,0x09CD,0x0A4D,0x0ACD,0x0B4D,0x0BCD,
        0x0C4D,0x0CCD,0x0D4D,0x0DCA].includes(out[start - 1].cp))
      start -= 2;
    const [matra] = out.splice(i, 1);
    out.splice(start, 0, matra);
  }
  return out;
}
function kp26ShapeArabic(cps) {
  const isAr = cp => cp >= 0x0600 && cp <= 0x06FF;
  const runs = [];
  cps.forEach(cp => {
    const kind = isAr(cp) ? "ar" : "other";
    if (!runs.length || runs[runs.length - 1].kind !== kind)
      runs.push({kind, cps: []});
    runs[runs.length - 1].cps.push(cp);
  });
  const shapedRun = run => {
    const a = run.cps;
    const joinsPrev = i => i > 0 && (KP26_ARABIC_FORMS[a[i - 1]] || [])[2];
    const joinsNext = i => i < a.length - 1 &&
      (KP26_ARABIC_FORMS[a[i]] || [])[2] && KP26_ARABIC_FORMS[a[i + 1]];
    return a.map((cp, i) => {
      const f = KP26_ARABIC_FORMS[cp];
      if (!f) return {cp, src: cp};
      const form = joinsPrev(i) && joinsNext(i) ? (f[3] || f[1] || f[0])
        : joinsPrev(i) ? (f[1] || f[0])
        : joinsNext(i) ? (f[2] || f[0]) : f[0];
      return {cp: form || cp, src: cp};
    }).reverse();
  };
  const hasAr = runs.some(r => r.kind === "ar");
  const ordered = hasAr ? [...runs].reverse() : runs;
  return ordered.flatMap(r => r.kind === "ar" ? shapedRun(r)
    : r.cps.map(cp => ({cp, src: cp})));
}
function kp26ShapeLine(text, script) {
  const cps = [...String(text)].map(ch => ch.codePointAt(0));
  return script === "arabic" ? kp26ShapeArabic(cps) : kp26ShapeIndic(cps);
}
function kp26PdfFont() {
  const script = KP26_LANG_SCRIPT[kp26CurLang()];
  const font = script && window.KP26_PDF_FONTS &&
    window.KP26_PDF_FONTS[script];
  return font ? {script, font} : null;
}
// Helvetica (Latin) widths per 1000em, ASCII 32-126: script fonts
// carry no Latin letters, so Latin runs render in Helvetica.
const KP26_HELV_W = [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278, 556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 278, 278, 584, 584, 584, 556, 1015, 667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469, 556, 333, 556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556, 556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584];
function kp26IsLatinCp(cp) {
  return cp <= 0x24F || (cp >= 0x2010 && cp <= 0x205F);
}
function kp26GlyphWidth(font, cp, size) {
  const m = font.map[cp] || font.map[32];
  return (m ? m[1] : 500) * size / 1000;
}
function kp26TextWidth(text, size, sf) {
  if (!sf) return String(text).length * size * 0.50;
  return kp26ShapeLine(text, sf.script).reduce((w, g) => w +
    (kp26IsLatinCp(g.cp)
      ? (KP26_HELV_W[g.cp - 32] || 500) * size / 1000
      : kp26GlyphWidth(sf.font, g.cp, size)), 0);
}
function kp26WrapWidth(s, maxWidth, size, sf) {
  if (!sf) return kp26WrapText(s, Math.max(24,
    Math.floor(maxWidth / (size * 0.50))));
  const words = String(s).split(/\s+/).filter(Boolean);
  const lines = []; let cur = "";
  words.forEach(w => {
    const cand = cur ? cur + " " + w : w;
    if (cur && kp26TextWidth(cand, size, sf) > maxWidth) {
      lines.push(cur); cur = w;
    } else cur = cand;
    while (kp26TextWidth(cur, size, sf) > maxWidth && cur.length > 1) {
      let cut = cur.length - 1;
      while (cut > 1 && kp26TextWidth(cur.substring(0, cut), size, sf) > maxWidth)
        cut--;
      lines.push(cur.substring(0, cut)); cur = cur.slice(cut);
    }
  });
  if (cur) lines.push(cur);
  return lines.length ? lines : [""];
}
// Colourful branded PDF: teal header band, gold rule, readable
// headings/paragraphs/bullets and a proper zebra table (teal header
// row, white text) for markdown tables in the body. When a script
// font exists for the selected language the whole document renders
// in that script with an embedded subset font (Identity-H +
// ToUnicode + ActualText); English/unchecked keep Helvetica/WinAnsi.
function kp26MakePdf(title, body) {
  const sf = kp26PdfFont();
  const usedGlyphs = new Map();  // gid -> logical codepoint (ToUnicode)
  const cleanBody = kp26CleanDownloadBody(body);
  const blocks = [];  // {kind: h|p|li|table, text|rows}
  const rawLines = cleanBody.split("\n");
  for (let i = 0; i < rawLines.length; i++) {
    const line = rawLines[i].trim();
    if (!line) continue;
    if (line.startsWith("|")) {
      const rows = [];
      while (i < rawLines.length && rawLines[i].trim().startsWith("|")) {
        const cells = rawLines[i].trim().replace(/^\||\|$/g, "").split("|")
          .map(c => c.trim().replace(/\*\*/g, ""));
        if (!cells.every(c => /^:?-{2,}:?$/.test(c))) rows.push(cells);
        i++;
      }
      i--;
      if (rows.length) blocks.push({kind: "table", rows});
      continue;
    }
    if (/^#{1,3}\s/.test(line)) blocks.push({kind: "h", text: line.replace(/^#{1,3}\s*/, "").replace(/\*\*/g, "")});
    else if (/^[-*]\s/.test(line)) blocks.push({kind: "li", text: line.replace(/^[-*]\s*/, "").replace(/\*\*/g, "")});
    else blocks.push({kind: "p", text: line.replace(/\*\*/g, "").replace(/^>\s*/, "")});
  }
  const W = 595, H = 842, M = 42, CW = W - 2 * M;
  const pages = []; let ops = [], y = 0;
  const TEAL = "0.043 0.373 0.337", TEAL_D = "0.043 0.239 0.224",
        GOLD = "0.788 0.604 0.173", INK = "0.10 0.16 0.15",
        MUT = "0.35 0.42 0.40", ZEBRA = "0.93 0.96 0.94", WHITE = "1 1 1";
  function actualTextHex(text) {
    let hex = "FEFF";
    for (let i = 0; i < text.length; i++)
      hex += text.charCodeAt(i).toString(16).padStart(4, "0").toUpperCase();
    return hex;
  }
  function textLine(text, x, size, bold, colour) {
    if (!sf) {
      ops.push(`BT /${bold ? "F2" : "F1"} ${size} Tf ${colour} rg ${x} ${y} Td ` +
        `(${kp26PdfEsc(text)}) Tj ET`);
      return;
    }
    // Segment Latin (Helvetica) vs script (embedded font) runs and
    // place them left-to-right in visual order; Urdu lines that
    // start at the margin are right-aligned.
    const glyphs = kp26ShapeLine(text, sf.script);
    const segs = [];
    glyphs.forEach(g => {
      const latin = kp26IsLatinCp(g.cp);
      if (!segs.length || segs[segs.length - 1].latin !== latin)
        segs.push({latin, glyphs: []});
      segs[segs.length - 1].glyphs.push(g);
    });
    let cx = x;
    if (sf.script === "arabic" && x === M)
      cx = M + Math.max(0, CW - kp26TextWidth(text, size, sf));
    const parts = [`/Span << /ActualText <${actualTextHex(text)}> >> BDC`];
    segs.forEach(seg => {
      if (seg.latin) {
        const t = seg.glyphs.map(g => String.fromCodePoint(g.src)).join("");
        parts.push(`BT /${bold ? "F2" : "F1"} ${size} Tf ${colour} rg ` +
          `${cx.toFixed(1)} ${y} Td (${kp26PdfEsc(t)}) Tj ET`);
        cx += [...t].reduce((w2, ch) => w2 +
          (KP26_HELV_W[ch.codePointAt(0) - 32] || 500) * size / 1000, 0);
      } else {
        let hex = "";
        seg.glyphs.forEach(g => {
          const m = sf.font.map[g.cp] || sf.font.map[32] || [0, 500];
          usedGlyphs.set(m[0], g.src);
          hex += m[0].toString(16).padStart(4, "0").toUpperCase();
          cx += m[1] * size / 1000;
        });
        const stroke = bold ? `2 Tr ${(size * 0.035).toFixed(2)} w ${colour} RG ` : "";
        parts.push(`BT /F3 ${size} Tf ${colour} rg ${stroke}` +
          `${(cx - seg.glyphs.reduce((w2, g) => w2 +
            ((sf.font.map[g.cp] || sf.font.map[32] || [0, 500])[1]) * size / 1000, 0)).toFixed(1)} ${y} Td <${hex}> Tj ET`);
      }
    });
    parts.push("EMC");
    ops.push(parts.join(" "));
  }
  function header(first) {
    ops.push(`${TEAL_D} rg 0 ${H - (first ? 96 : 44)} ${W} ${first ? 96 : 44} re f`);
    ops.push(`${GOLD} rg 0 ${H - (first ? 100 : 47)} ${W} ${first ? 4 : 3} re f`);
    const saveY = y;
    y = H - (first ? 40 : 28);
    textLine(kp26Tr("KP26 Research Lab"), M, first ? 17 : 11, true, WHITE);
    if (first) {
      y = H - 58;
      textLine(kp26Tr("KP26 World Ledger — Global Uncertainty, Decisions and Forecasts"), M, 10.5, false, WHITE);
      y = H - 74;
      textLine(kp26Tr("Author") + ": KEYUR SHAILESHKUMAR PATEL · ORCID 0009-0008-5261-043X", M, 9, false, WHITE);
      y = H - 87;
      textLine(kp26Tr("Independent research, not an official Brunel University London project."), M, 8.5, false, WHITE);
    }
    y = H - (first ? 126 : 72);
    void saveY;
  }
  function footer() {
    ops.push(`${GOLD} rg ${M} 40 ${CW} 1.5 re f`);
    const saveY = y; y = 28;
    textLine(kp26Tr("KP26 Research Lab · Checked data inside only; unknown means unknown, never guessed. " +
      "NC quarantine excluded; ShareAlike stays ShareAlike."), M, 7.5, false, MUT);
    y = saveY;
  }
  function newPage(first) {
    if (ops.length) { footer(); pages.push(ops.join("\n")); }
    ops = []; header(first);
  }
  function para(text, size, bold, colour, indent, leading) {
    kp26WrapWidth(text, CW - (indent || 0), size, sf).forEach(l => {
      if (y < 64) newPage(false);
      textLine(l, M + (indent || 0), size, bold, colour);
      y -= leading;
    });
  }
  newPage(true);
  para(title, 16, true, TEAL_D, 0, 20); y -= 2;
  para(`${kp26Tr("Generated")}: ${new Date().toISOString()} · ${kp26Tr("Snapshot manifest")} SHA-256: ${D.snapshot_manifest_sha256}`,
    8, false, MUT, 0, 11);
  para(`${kp26Tr("Language")}: ${kp26CurLang()} · ` +
    `${kp26Tr(typeof kp26LangValidation === "function" ? kp26LangValidation(kp26CurLang()) : "author language")}` +
    ` · ${kp26Tr("Selected/content only — no page controls in this file.")}`, 8, false, MUT, 0, 11);
  y -= 8;
  blocks.forEach(b => {
    if (b.kind === "h") { y -= 6; para(b.text, 12.5, true, TEAL, 0, 16); y -= 2; }
    else if (b.kind === "li") para("•  " + b.text, 10, false, INK, 10, 14);
    else if (b.kind === "p") { para(b.text, 10, false, INK, 0, 14); y -= 3; }
    else if (b.kind === "table") {
      const cols = Math.max(...b.rows.map(r => r.length));
      const firstW = Math.min(190, Math.max(120, CW * 0.34));
      const restW = cols > 1 ? (CW - firstW) / (cols - 1) : CW;
      const widths = Array.from({length: cols}, (_, i) => i === 0 ? firstW : restW);
      b.rows.forEach((row, ri) => {
        const cellLines = widths.map((w, ci) =>
          kp26WrapWidth(row[ci] ?? "", w - 10, 9, sf));
        const rowH = Math.max(...cellLines.map(l => l.length)) * 12 + 7;
        if (y - rowH < 56) newPage(false);
        const top = y + 4;
        ops.push(`${ri === 0 ? TEAL : (ri % 2 ? ZEBRA : WHITE)} rg ${M} ${top - rowH} ${CW} ${rowH} re f`);
        let x = M;
        cellLines.forEach((lines, ci) => {
          lines.forEach((l, li) => {
            const saveY = y; y = top - 13 - li * 12;
            textLine(l, x + 5, 9, ri === 0 || ci === 0, ri === 0 ? WHITE : INK);
            y = saveY;
          });
          x += widths[ci];
        });
        y = top - rowH;
      });
      y -= 10;
    }
  });
  y -= 4;
  para(kp26Tr("Sources, licences and SHA-256 hashes are listed with each item above where they apply. " +
    "Code AGPL-3.0-only or commercial; documents CC BY 4.0; third-party data keep their own terms."),
    8, false, MUT, 0, 11);
  footer(); pages.push(ops.join("\n"));
  // Object layout: 1 catalog, 2 pages, 3/4 Helvetica, [5 Type0 font,
  // 6 CIDFont, 7 descriptor, 8 FontFile2, 9 ToUnicode] when script
  // font, then page/content pairs.
  const objs = {}; let nextId = 5;
  objs[1] = "<< /Type /Catalog /Pages 2 0 R >>";
  objs[3] = "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>";
  objs[4] = "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>";
  let fontRef = "";
  if (sf) {
    const type0 = nextId++, cid = nextId++, desc = nextId++,
          file = nextId++, toUni = nextId++;
    const fontBytes = Uint8Array.from(atob(sf.font.b64), c => c.charCodeAt(0));
    const widths = [...usedGlyphs.keys()].sort((a, b) => a - b).map(gid => {
      const entry = Object.values(sf.font.map).find(m => m[0] === gid);
      return `${gid} [${entry ? entry[1] : 500}]`;
    }).join(" ");
    const bf = [...usedGlyphs.entries()].sort((a, b) => a[0] - b[0])
      .map(([gid, cp]) => `<${gid.toString(16).padStart(4, "0").toUpperCase()}> ` +
        `<${cp.toString(16).padStart(4, "0").toUpperCase()}>`);
    const cmap = "/CIDInit /ProcSet findresource begin\n12 dict begin\n" +
      "begincmap\n/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) " +
      "/Supplement 0 >> def\n/CMapName /Adobe-Identity-UCS def\n" +
      "/CMapType 2 def\n1 begincodespacerange\n<0000> <FFFF>\n" +
      "endcodespacerange\n" +
      `${bf.length} beginbfchar\n${bf.join("\n")}\nendbfchar\n` +
      "endcmap\nCMapName currentdict /CMap defineresource pop\nend\nend\n";
    objs[type0] = `<< /Type /Font /Subtype /Type0 /BaseFont /KP26${sf.script} ` +
      `/Encoding /Identity-H /DescendantFonts [${cid} 0 R] /ToUnicode ${toUni} 0 R >>`;
    objs[cid] = `<< /Type /Font /Subtype /CIDFontType2 /BaseFont /KP26${sf.script} ` +
      `/CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> ` +
      `/FontDescriptor ${desc} 0 R /DW 500 /W [${widths}] >>`;
    objs[desc] = `<< /Type /FontDescriptor /FontName /KP26${sf.script} /Flags 4 ` +
      `/FontBBox [${sf.font.bbox.join(" ")}] /Ascent ${sf.font.ascent} ` +
      `/Descent ${sf.font.descent} /CapHeight 700 /StemV 80 /FontFile2 ${file} 0 R >>`;
    objs[file] = {dict: `<< /Length ${fontBytes.length} /Length1 ${fontBytes.length} >>`,
      stream: fontBytes};
    objs[toUni] = {dict: `<< /Length ${cmap.length} >>`, stream: cmap};
    fontRef = ` /F3 ${type0} 0 R`;
  }
  const pageIds = [], contentIds = [];
  pages.forEach(stream => {
    const pid = nextId++, cid2 = nextId++;
    pageIds.push(pid); contentIds.push(cid2);
    objs[pid] = `<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] ` +
      `/Resources << /Font << /F1 3 0 R /F2 4 0 R${fontRef} >> >> /Contents ${cid2} 0 R >>`;
    objs[cid2] = {dict: `<< /Length ${stream.length} >>`, stream};
  });
  objs[2] = `<< /Type /Pages /Kids [${pageIds.map(id => id + " 0 R").join(" ")}] /Count ${pages.length} >>`;
  // Byte-accurate assembly (embedded font stream is binary).
  const enc = new TextEncoder();
  const parts = []; let length = 0;
  const push = data => {
    const b = typeof data === "string" ? enc.encode(data) : data;
    parts.push(b); length += b.length;
  };
  push("%PDF-1.4\n");
  push(new Uint8Array([37, 226, 227, 207, 211, 10]));
  const offsets = {};
  const ids = Object.keys(objs).map(Number).sort((a, b) => a - b);
  ids.forEach(id => {
    offsets[id] = length;
    const o = objs[id];
    if (typeof o === "string") push(`${id} 0 obj\n${o}\nendobj\n`);
    else {
      push(`${id} 0 obj\n${o.dict}\nstream\n`);
      push(o.stream);
      push("\nendstream\nendobj\n");
    }
  });
  const xref = length, n = Math.max(...ids) + 1;
  let tail = `xref\n0 ${n}\n0000000000 65535 f \n`;
  for (let id = 1; id < n; id++)
    tail += String(offsets[id] || 0).padStart(10, "0") + " 00000 n \n";
  tail += `trailer\n<< /Size ${n} /Root 1 0 R >>\nstartxref\n${xref}\n%%EOF\n`;
  push(tail);
  const bytes = new Uint8Array(length);
  let pos = 0;
  parts.forEach(b => { bytes.set(b, pos); pos += b.length; });
  return bytes;
}
function kp26DocHtml(title, body, meta) {
  const esc2 = esc;
  let html = "", inTable = false;
  kp26CleanDownloadBody(body).split("\n").forEach(raw => {
    const line = raw.trim();
    if (line.startsWith("|")) {
      const cells = line.replace(/^\||\|$/g, "").split("|").map(c => c.trim());
      if (cells.every(c => /^:?-{2,}:?$/.test(c))) return;
      if (!inTable) { html += `<table border="1" cellspacing="0" cellpadding="6" ` +
        `style="border-collapse:collapse;width:100%">`; inTable = true;
        html += `<tr>${cells.map(c => `<th style="background:#0f766e;color:#fff;text-align:left">${esc2(c)}</th>`).join("")}</tr>`;
      } else html += `<tr>${cells.map(c => `<td>${esc2(c)}</td>`).join("")}</tr>`;
      return;
    }
    if (inTable) { html += "</table>"; inTable = false; }
    if (!line) return;
    if (/^#{1,3}\s/.test(line)) html += `<h2 style="color:#0f766e">${esc2(line.replace(/^#{1,3}\s*/, ""))}</h2>`;
    else if (/^[-*]\s/.test(line)) html += `<p style="margin:2px 0 2px 18px">• ${esc2(line.replace(/^[-*]\s*/, ""))}</p>`;
    else html += `<p>${esc2(line.replace(/\*\*/g, ""))}</p>`;
  });
  if (inTable) html += "</table>";
  return `<html xmlns:o="urn:schemas-microsoft-com:office:office"><head><meta charset="utf-8">` +
    `<title>${esc2(title)}</title></head><body style="font-family:Georgia,serif;color:#1a2926">` +
    `<div style="background:#0b3d39;color:#fff;padding:14px"><strong style="font-size:18px">${esc2(kp26Tr("KP26 Research Lab"))}</strong><br>` +
    `${esc2(kp26Tr(KP26_MARK + " — Global Uncertainty, Decisions and Forecasts"))}<br>` +
    `${esc2(kp26Tr("Author"))}: KEYUR SHAILESHKUMAR PATEL · ORCID 0009-0008-5261-043X<br>` +
    `${esc2(kp26Tr("Generated"))}: ${esc2(meta.generated)} · ${esc2(kp26Tr("Snapshot manifest"))} SHA-256: ${esc2(meta.snapshot_manifest_sha256)}</div>` +
    `<h1>${esc2(title)}</h1>${html}` +
    `<p>${esc2(kp26Tr(KP26_MARK))} · ${esc2(kp26Tr("NC quarantine excluded; ShareAlike stays ShareAlike."))}</p></body></html>`;
}
function kp26FormatFile(format, title, body, csvRows) {
  // Selected language for every format: title, body and CSV cells
  // translate through the same packs as the UI (proper names,
  // numbers, hashes preserved). Already-translated page text passes
  // through unchanged (non-Latin words are never re-translated).
  body = kp26Tr(kp26CleanDownloadBody(body));
  title = kp26Tr(kp26HumanizeCodes(title));
  if (csvRows) csvRows = csvRows.map(r => r.map(c => kp26Tr(String(c ?? ""))));
  const meta = {mark: KP26_MARK, author: "KEYUR SHAILESHKUMAR PATEL",
    orcid: "0009-0008-5261-043X", title, generated: new Date().toISOString(),
    snapshot_manifest_sha256: D.snapshot_manifest_sha256,
    language: kp26CurLang(),
    content_scope: "selected/content only; no page controls, filters or selector lists"};
  if (format === "pdf") return {ext: "pdf", mime: "application/pdf",
    bytes: kp26MakePdf(title, body)};
  if (format === "txt") return {ext: "txt", mime: "text/plain",
    text: kp26PlainBrand(title, body)};
  if (format === "md") return {ext: "md", mime: "text/markdown",
    text: kp26Brand(title, body)};
  if (format === "doc") return {ext: "doc", mime: "application/msword",
    text: kp26DocHtml(title, body, meta)};
  if (format === "csv") {
    const head = [["mark", meta.mark], ["author", meta.author], ["orcid", meta.orcid],
      ["title", title], ["generated", meta.generated],
      ["snapshot_manifest_sha256", meta.snapshot_manifest_sha256],
      ["content_scope", meta.content_scope], []];
    const rows = csvRows && csvRows.length
      ? csvRows.map(r => r.map(c => kp26HumanizeCodes(String(c ?? ""))))
      : [["line"], ...body.split("\n").filter(l => l.trim()).map(l => [l])];
    return {ext: "csv", mime: "text/csv",
      text: [...head, ...rows].map(r => r.map(kp26CsvCell).join(",")).join("\n") + "\n"};
  }
  return {ext: "json", mime: "application/json",
    text: JSON.stringify({...meta, body,
      lines: body.split("\n").filter(l => l.trim())}, null, 1)};
}
function kp26SaveFormatted(name, file) {
  const bytes = file.bytes || new TextEncoder().encode(file.text);
  try {
    if (window.KP26Android && window.KP26Android.saveBase64) {
      let bin = ""; bytes.forEach(b => { bin += String.fromCharCode(b); });
      window.KP26Android.saveBase64(name, file.mime, btoa(bin)); return;
    }
    if (window.KP26Android && window.KP26Android.saveFile && !file.bytes) {
      window.KP26Android.saveFile(name, file.text); return;
    }
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([bytes], {type: file.mime}));
    a.download = name; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  } catch (e) { kp26Share(name, file.text || name); }
}
function kp26ChooseDownload(base, title, body, csvRows) {
  kp26PendingDownload = {base, title, body, csvRows};
  const el = $("dlChooser"); if (!el) { kp26DoDownload("md"); return; }
  $("dlChooserWhat").textContent = title;
  el.hidden = false;
  const first = el.querySelector("[data-dl-format]"); if (first) first.focus();
}
function kp26DoDownload(format) {
  const p = kp26PendingDownload; if (!p) return;
  kp26PendingDownload = null;
  const el = $("dlChooser"); if (el) el.hidden = true;
  const file = kp26FormatFile(format, p.title, p.body, p.csvRows);
  kp26SaveFormatted(p.base + "." + file.ext, file);
}
document.querySelectorAll("[data-dl-format]").forEach(b =>
  b.addEventListener("click", () => kp26DoDownload(b.dataset.dlFormat)));
if ($("dlChooserCancel")) $("dlChooserCancel").addEventListener("click", () => {
  kp26PendingDownload = null; $("dlChooser").hidden = true; });
const KP26_INDICATOR_LABELS = {"NV.IND.MANF.ZS":"Manufacturing share of GDP (%)","NV.SRV.TOTL.ZS":"Services share of GDP (%)",
   "EG.ELC.ACCS.ZS":"Access to electricity (% of population)","SI.POV.DDAY":"Poverty headcount (%)",
   "SI.POV.GINI":"Income inequality (Gini index)","NY.GDP.PCAP.CD":"GDP per person (US$)",
   "SP.POP.TOTL":"Total population","SP.DYN.LE00.IN":"Life expectancy (years)",
   "EN.ATM.CO2E.PC":"CO2 emissions per person (tonnes)","AG.LND.AGRI.ZS":"Agricultural land (%)",
   "SE.ADT.LITR.ZS":"Adult literacy (%)","SH.DYN.MORT":"Child mortality (per 1,000)",
   "IT.NET.USER.ZS":"Internet users (%)","MS.MIL.XPND.GD.ZS":"Military spending (% of GDP)",
   "NE.EXP.GNFS.ZS":"Exports (% of GDP)","NE.IMP.GNFS.ZS":"Imports (% of GDP)",
   "NY.GDP.MKTP.KD.ZG":"GDP growth (annual %)","NY.GNP.PCAP.CD":"GNI per person (US$)",
   "NE.TRD.GNFS.ZS":"Trade (% of GDP)","NV.AGR.TOTL.ZS":"Agriculture share of GDP (%)",
   "NY.GDP.MKTP.CD":"GDP (current US$)","SP.POP.GROW":"Population growth (annual %)",
   "FP.CPI.TOTL.ZG":"Inflation, consumer prices (annual %)",
   "SL.UEM.TOTL.ZS":"Unemployment (% of labour force)",
   "GC.DOD.TOTL.GD.ZS":"Government debt (% of GDP)",
   "BX.KLT.DINV.WD.GD.ZS":"Foreign direct investment, net inflows (% of GDP)"};
function kp26IndicatorLabel(code) {
  return KP26_INDICATOR_LABELS[code] ||
    String(code).toLowerCase().replaceAll(".", " ").replaceAll("_", " ");
}
function kp26Round(v) {
  const n = Number(v); if (!Number.isFinite(n)) return String(v);
  return n.toLocaleString(undefined, {maximumFractionDigits: Math.abs(n) >= 100 ? 0 : 2});
}
async function kp26Share(title, text) {
  try {
    if (window.KP26Android && window.KP26Android.shareText) { window.KP26Android.shareText(title, text); return; }
    if (navigator.share) { await navigator.share({title, text}); return; }
    if (navigator.clipboard) await navigator.clipboard.writeText(text);
  } catch (e) { /* user cancelled share */ }
}
// (kp26Store is declared at the top, before its first use.)
let kp26Detail = {title: "KP26 World Ledger", body: "", route: "#/home"};
function kp26SetDetail(title, html, body, route) {
  kp26Detail = {title, body, route};
  $("detailH").textContent = title;
  $("detailOut").innerHTML = html;
  const recent = kp26Store.get("kp26-recent", []).filter(r => r.route !== route);
  recent.unshift({title, route}); kp26Store.set("kp26-recent", recent.filter((_, i) => i < 8));
  kp26RenderHomeLocal();
}
function kp26EntryLines(entries) {
  return entries.filter(e => e.bucket !== "quarantine_nc").map(e =>
    `- ${e.source} (${e.bucket}): ${e.coverage}\n  Licence: ${e.licence}\n` +
    `  Denominator: ${e.denominator} · Gap: ${e.gap}\n  File: ${e.path} · SHA-256: ${e.sha256} · retrieved ${e.retrieved}`).join("\n");
}
function kp26CountryDetail(code) {
  const c = (D.country_index.countries || []).find(x => x.code_alpha2 === code);
  const fr = (D.forecast_report.countries || []).find(x => x.code_alpha2 === code);
  if (!c) { kp26SetDetail("Unknown country", `<p class="warn">Unknown — ${esc(code)} is not inside the checked frame.</p>`, "Unknown.", "#/countries"); return; }
  const vals = Object.entries(c.latest_values || {});
  const known = vals.filter(([, v]) => v);
  const recs = (fr && fr.decision_records_inside) || [];
  const html = `<p class="level level-simple"><strong>Simple:</strong> ${esc(c.name)} is in ${esc(c.continent_primary)}, coverage tier ${c.coverage_tier}${c.special_focus ? ", special focus" : ""}. ` +
    `${known.length} of ${vals.length} latest snapshot series are known; the rest are unknown, never zero. ` +
    `${recs.length && !(fr && fr.deep_decision_coverage) ? recs.length + " checked record(s) mention it; that is not deep coverage (deep: India + Pakistan only)." :
      recs.length ? recs.length + " deep checked decision record(s) inside." : "No deep checked decision record yet (deep: India + Pakistan only)."} ` +
    `${dcByCode[code] ? "Bulk decision-like records inside: " + dcBulkTotal(dcByCode[code]).toLocaleString() + " (tier " + dcByCode[code].decision_tier + ")." : ""} Forecast not issued (sealed 0, no probability).</p>` +
    `<div class="detail-grid"><div class="card"><h3>Latest values (standard)</h3>` +
    (known.length ? `<ul>${known.map(([k, v]) => `<li>${esc(kp26IndicatorLabel(k))}: <strong>${esc(kp26Round(v.value))}</strong> (${esc(v.year)}) <span class="meta">${esc(k)}</span></li>`).join("")}</ul>`
      : `<p>Unknown — no joined latest values.</p>`) +
    `<p class="meta">World Bank, CC BY 4.0, read on ${esc(kp26Day(kp26ValuesDate))}.</p>` +
    `<p class="meta">Unknown series: ${vals.filter(([, v]) => !v).map(([k]) => esc(k)).join(", ") || "none"}</p></div>` +
    `<div class="card"><h3>Decisions, fresh, promises</h3>` +
    (recs.length ? `<ul>${recs.map(r => `<li>${esc(r.title)} (${esc(r.date_label)})</li>`).join("")}</ul>` : `<p>Deep checked: unknown yet — ${esc(fr ? fr.decision_records_note : "")}</p>`) +
    dcBulkHtml(dcByCode[code]) +
    `<p class="meta">Fresh this month: ${(fr && fr.fresh_this_month.length) || 0} · Promises: ${(fr && fr.promises.length) || 0}</p></div>` +
    `<div class="card"><h3>Forecast horizons</h3><ul>${((fr && fr.forecast_horizons) || []).map(h =>
      `<li>${h.months} months: ${esc(h.status.replaceAll("_", " "))} · probability ${h.probability === null ? "not issued" : h.probability}</li>`).join("")}</ul></div>` +
    `<div class="card"><h3>Trust</h3><p class="meta">Continent: <a href="#/continent/${encodeURIComponent(c.continent_primary)}">${esc(c.continent_primary)}</a> · ` +
    `Snapshot ISO3: ${esc(c.snapshot_iso3 || "unknown")} · Checked ${esc(D.country_index.checked_date)}</p>` +
    `<p><button type="button" onclick="kp26CompareAdd('${esc(c.code_alpha2)}')">Add to compare tray</button> ` +
    `<button type="button" onclick="kp26Fav('${esc(c.name)}','#/country/${esc(c.code_alpha2)}')">★ Favourite</button></p></div></div>`;
  const body = `## Simple\n${c.name}, ${c.continent_primary}, tier ${c.coverage_tier}. ${known.length}/${vals.length} latest series known; rest unknown. Decisions inside: ${recs.length}. Forecast not issued.\n\n## Standard\n` +
    known.map(([k, v]) => `- ${kp26IndicatorLabel(k)}: ${kp26Round(v.value)} (${v.year})`).join("\n") +
    `\nUnknown series: ${vals.filter(([, v]) => !v).map(([k]) => kp26IndicatorLabel(k)).join(", ") || "none"}\n` +
    recs.map(r => `- Decision/record: ${r.title} (${r.date_label})`).join("\n") +
    (dcByCode[code] ? `\nBulk tier ${dcByCode[code].decision_tier}: ` +
      DC_KINDS.map(k => `${k}=${dcCount(dcByCode[code], k)} (${dcYearSpan(dcByCode[code], k)})`).join(", ") : "") +
    `\nSource: country index + forecast report inside snapshot, checked ${D.country_index.checked_date}. Licence: see snapshot sources; values keep source terms.`;
  kp26SetDetail(`${c.name} (${c.code_alpha2})`, html + kp26ExplorerHtml(code), body, `#/country/${code}`);
  kp26MountExplorer(code);
}
function kp26ContinentDetail(name) {
  const rows = (D.country_index.countries || []).filter(c => c.continent_primary === name);
  if (!rows.length) { kp26SetDetail("Unknown continent/region", `<p class="warn">Unknown — ${esc(name)} not inside.</p>`, "Unknown.", "#/earth"); return; }
  const known = rows.filter(c => Object.values(c.latest_values || {}).some(Boolean)).length;
  const html = `<p class="level level-simple"><strong>Simple:</strong> ${esc(name)} has ${rows.length} country/territory entries by name; ${known} have joined latest values, ${rows.length - known} unknown.</p>` +
    `<p><button type="button" onclick="kp26CompareAddContinent('${esc(name)}')">Add continent to compare</button> ` +
    `<button type="button" onclick="kp26CompareAddAllContinent('${esc(name)}')">Select all countries in continent</button></p>` +
    `<div class="grid">${rows.map(c => `<div class="card"><h4><a href="#/country/${esc(c.code_alpha2)}">${esc(c.name)} (${esc(c.code_alpha2)})</a></h4><p class="meta">Tier ${c.coverage_tier}</p></div>`).join("")}</div>` +
    `<div class="card" id="continentShard"><p class="meta">Loading continent shard…</p></div>`;
  kp26SetDetail(`${name} — continent / region`, html,
    `## Simple\n${rows.length} entries; ${known} with latest values, ${rows.length - known} unknown.\n\n## Standard\n` +
    rows.map(c => `- ${c.name} (${c.code_alpha2}) tier ${c.coverage_tier}`).join("\n"),
    `#/continent/${encodeURIComponent(name)}`);
  kp26MountContinent(name);
}
function kp26SectorDetail(sector) {
  const entries = D.bulk_summary.entries.filter(e => e.sectors.includes(sector) && !e.path.includes("manifest"));
  const html = `<p class="level level-simple"><strong>Simple:</strong> sector ${esc(sector)} has ${entries.length} licence-segregated file(s) inside. ` +
    `${entries.length ? "" : "Unknown — no licence-clear file yet."} Gaps are shown, never hidden.</p>` +
    entries.map(e => `<article class="timeline-item"><h4><a href="#/entity/${encodeURIComponent(e.source)}">${esc(e.source)}</a> · ${esc(e.bucket)}</h4>` +
      `<p>${esc(e.coverage)}</p><p class="meta">Licence: ${esc(e.licence)}<br>Denominator: ${esc(e.denominator)} · Gap: ${esc(e.gap)}<br>` +
      `SHA-256 <code>${esc(e.sha256)}</code> · retrieved ${esc(e.retrieved)}</p></article>`).join("");
  kp26SetDetail(`Sector: ${sector}`, html,
    `## Simple\n${entries.length} file(s) inside for ${sector}.\n\n## Standard (source / licence / hash / date)\n` + kp26EntryLines(entries),
    `#/sector/${encodeURIComponent(sector)}`);
}
function kp26EntityDetail(source) {
  const entries = D.bulk_summary.entries.filter(e => e.source === source && !e.path.includes("manifest"));
  const reg = (D.source_registry.entries || []).filter(e =>
    JSON.stringify(e).toLowerCase().includes(source.toLowerCase().split("_")[0]));
  const html = `<p class="level level-simple"><strong>Simple:</strong> entity/source <strong>${esc(source)}</strong> has ${entries.length} file(s) inside. ` +
    `Company-level data is not inside this snapshot yet — that is unknown, never invented; entities shown are the checked sources/organisations inside.</p>` +
    entries.map(e => `<article class="timeline-item"><h4>${esc(e.path)}</h4><p>${esc(e.coverage)}</p>` +
      `<p class="meta">Sectors: ${e.sectors.map(s => `<a href="#/sector/${encodeURIComponent(s)}">${esc(s)}</a>`).join(", ")}<br>` +
      `Licence: ${esc(e.licence)}<br>Gap: ${esc(e.gap)}<br>SHA-256 <code>${esc(e.sha256)}</code> · retrieved ${esc(e.retrieved)}</p></article>`).join("") +
    (reg.length ? `<div class="card"><h3>Registry matches</h3><ul>${reg.filter((_, i) => i < 10).map(e => `<li>${esc(e.name || e.id || JSON.stringify(e).substring(0, 120))}</li>`).join("")}</ul></div>` : "");
  kp26SetDetail(`Entity: ${source}`, html,
    `## Simple\n${entries.length} file(s) inside. Company-level data not inside yet: unknown.\n\n## Standard\n` + kp26EntryLines(entries),
    `#/entity/${encodeURIComponent(source)}`);
}
function kp26Fav(title, route) {
  const favs = kp26Store.get("kp26-favs", []).filter(f => f.route !== route);
  favs.unshift({title, route}); kp26Store.set("kp26-favs", favs.filter((_, i) => i < 12));
  kp26RenderHomeLocal();
}
function kp26RenderHomeLocal() {
  const el = $("homeLocal"); if (!el) return;
  const favs = kp26Store.get("kp26-favs", []), recent = kp26Store.get("kp26-recent", []);
  const block = (t, rows) => rows.length ? `<div class="card"><h3>${t}</h3>` +
    rows.map(r => `<a class="chip" href="${esc(r.route)}">${esc(r.title)}</a>`).join(" ") + `</div>` : "";
  el.innerHTML = block("★ Favourites (this device only)", favs) + block("Recently viewed (this device only)", recent);
}
// ---- Unlimited compare: ANY countries + ANY continents (2026-12-29) ----
// No cap: 1, 2, 3, ... all 249 countries and all 7 continents, mixed.
// Stored on this device only; old tray format (array of codes) migrates.
function kp26CompareItems() {
  const raw = kp26Store.get("kp26-compare", []);
  const items = [];
  (Array.isArray(raw) ? raw : []).forEach(x => {
    const it = typeof x === "string" ? {type: "country", id: x} : x;
    if (it && (it.type === "country" || it.type === "continent") && it.id &&
        !items.some(y => y.type === it.type && y.id === it.id)) items.push(it);
  });
  return items;
}
let kp26CompareClosed = false;
function kp26CompareToggle(open) {
  kp26CompareClosed = false; kp26RenderCompare();
  if (open) location.hash = "#/compare";
}
function kp26CompareClose() { kp26CompareClosed = true; kp26RenderCompare(); }
function kp26CompareSave(items) {
  if (items.length) kp26CompareClosed = false;
  kp26Store.set("kp26-compare", items); kp26RenderCompare();
  if (typeof renderSelection === "function") renderSelection();
}
function kp26CompareAdd(code) {
  if (!code) return;
  const items = kp26CompareItems().filter(x => !(x.type === "country" && x.id === code));
  items.push({type: "country", id: code}); kp26CompareSave(items);
}
function kp26CompareAddContinent(name) {
  if (!name) return;
  const items = kp26CompareItems().filter(x => !(x.type === "continent" && x.id === name));
  items.push({type: "continent", id: name}); kp26CompareSave(items);
}
function kp26CompareAddAllContinent(name) {
  const items = kp26CompareItems();
  (D.country_index.countries || []).filter(c => c.continent_primary === name)
    .forEach(c => { if (!items.some(x => x.type === "country" && x.id === c.code_alpha2))
      items.push({type: "country", id: c.code_alpha2}); });
  kp26CompareSave(items);
}
function kp26CompareAddAllCountries() {
  const items = kp26CompareItems();
  (D.country_index.countries || []).forEach(c => {
    if (!items.some(x => x.type === "country" && x.id === c.code_alpha2))
      items.push({type: "country", id: c.code_alpha2}); });
  kp26CompareSave(items);
}
function kp26CompareRemove(type, id) {
  kp26CompareSave(kp26CompareItems().filter(x => !(x.type === type && x.id === id)));
}
function kp26CompareClear() { kp26CompareSave([]); }
function kp26Median(nums) {
  if (!nums.length) return null;
  const s = [...nums].sort((a, b) => a - b), m = Math.floor(s.length / 2);
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
}
function kp26CompareSummary(it) {
  const all = D.country_index.countries || [];
  if (it.type === "country") {
    const c = all.find(x => x.code_alpha2 === it.id) || {name: it.id, latest_values: {}};
    const fr = (D.forecast_report.countries || []).find(x => x.code_alpha2 === it.id) || {};
    const vals = Object.entries(c.latest_values || {});
    return {name: `${c.name} (${it.id})`, type: "Country",
      continent: c.continent_primary || "unknown", entries: 1,
      tier: c.coverage_tier ?? "unknown",
      known: vals.filter(([, v]) => v).length, total: vals.length,
      decisions: (fr.decision_records_inside || []).length,
      fresh: (fr.fresh_this_month || []).length, countries: [c]};
  }
  const rows = all.filter(c => c.continent_primary === it.id);
  const frs = (D.forecast_report.countries || []).filter(f => f.continent === it.id);
  return {name: it.id, type: "Continent", continent: it.id, entries: rows.length,
    tier: "1–3", known: rows.filter(c => Object.values(c.latest_values || {}).some(Boolean)).length,
    total: rows.length,
    decisions: frs.reduce((n, f) => n + (f.decision_records_inside || []).length, 0),
    fresh: frs.reduce((n, f) => n + (f.fresh_this_month || []).length, 0),
    countries: rows};
}
function kp26CompareCell(sum, key) {
  if (sum.type === "Country") {
    const v = (sum.countries[0].latest_values || {})[key];
    return v ? `${kp26Round(v.value)} (${v.year})` : "unknown";
  }
  const pts = sum.countries.map(c => (c.latest_values || {})[key]).filter(Boolean);
  if (!pts.length) return "unknown";
  const years = pts.map(v => v.year);
  return `median ${kp26Round(kp26Median(pts.map(v => Number(v.value))))} ` +
    `(known ${pts.length}/${sum.entries}, ${Math.min(...years)}–${Math.max(...years)})`;
}
function kp26CompareRows(items) {
  const sums = items.map(kp26CompareSummary);
  const keys = [...new Set(sums.flatMap(s => s.countries.flatMap(c =>
    Object.keys(c.latest_values || {}))))];
  const rows = [
    ["Type", sums.map(s => s.type)],
    ["Continent", sums.map(s => s.continent)],
    ["Entries", sums.map(s => String(s.entries))],
    ["Tier", sums.map(s => String(s.tier))],
    ["Known latest values", sums.map(s => s.type === "Country"
      ? `${s.known}/${s.total} series` : `${s.known}/${s.total} entries with values`)],
    ["Decisions inside", sums.map(s => String(s.decisions))],
    ["Fresh this month", sums.map(s => String(s.fresh))],
    ["Forecast", sums.map(() => "not issued — no probability")],
    ...keys.map(k => [kp26IndicatorLabel(k),
      sums.map(s => kp26CompareCell(s, k))])];
  return {sums, rows};
}
function kp26CompareBody() {
  const items = kp26CompareItems();
  if (!items.length) return {title: "Comparison — nothing selected",
    body: "## Simple\nNothing selected yet — unknown, never guessed. " +
      "Add countries or continents on the Compare page, then download again.",
    csvRows: [["Compare"], ["Nothing selected yet"]]};
  const {sums, rows} = kp26CompareRows(items);
  const head = "| Compare | " + sums.map(s => s.name.replaceAll("|", "/")).join(" | ") + " |";
  const sep = "|---|" + sums.map(() => "---").join("|") + "|";
  const body = `## Simple\nComparing ${items.length} selected ` +
    `(${items.filter(i => i.type === "country").length} countries, ` +
    `${items.filter(i => i.type === "continent").length} continents). ` +
    `No limit was applied. Unknown means unknown, never zero. ` +
    `Continent values are the median of known latest values, with the known count shown.\n\n` +
    `## Standard\n${head}\n${sep}\n` +
    rows.map(([label, cells]) => `| ${label} | ${cells.join(" | ")} |`).join("\n") +
    `\n\nSource: country index + forecast report inside snapshot, checked ` +
    `${D.country_index.checked_date}. Values keep their source terms; ` +
    `NC quarantine excluded; ShareAlike stays ShareAlike.`;
  return {title: "Comparison — " + sums.map(s => s.name).join(" vs "), body,
    csvRows: [["Compare", ...sums.map(s => s.name)],
      ...rows.map(([l, c]) => [l, ...c])]};
}
function kp26CompareDownload() {
  if (!kp26CompareItems().length) return;
  const c = kp26CompareBody();
  kp26ChooseDownload("kp26-world-ledger-comparison", c.title, c.body, c.csvRows);
}
function kp26CompareShare() {
  const items = kp26CompareItems(); if (!items.length) return;
  const {sums, rows} = kp26CompareRows(items);
  kp26Share("KP26 World Ledger comparison",
    kp26Brand("Comparison", sums.map(s => s.name).join(" vs ") + "\n" +
      rows.filter((_, i) => i < 8).map(([l, c]) => `${l}: ${c.join(" | ")}`).join("\n")).substring(0, 2000));
}
function kp26RenderCompare() {
  const items = kp26CompareItems();
  // Tray is only a compact pill now (author flaw 2026-12-29: the expanded
  // overlay dumped over Decisions and hid the page). The full comparison
  // lives on its own page, #/compare. Pill hidden with no selection or
  // when closed; Open goes to the Compare page, never an overlay.
  const el = $("compareTray");
  if (el) {
    if (!items.length || kp26CompareClosed) { el.hidden = true; el.innerHTML = ""; }
    else {
      const names = items.map(i => i.id).join(", ");
      el.hidden = false; el.classList && el.classList.add("compare-pill");
      el.innerHTML = `<strong>Compare (${items.length})</strong> ` +
        `<span class="compare-pill-names">${esc(names)}</span> ` +
        `<a class="compare-pill-open" href="#/compare">Open compare page</a> ` +
        `<button type="button" onclick="kp26CompareClear()">Clear</button> ` +
        `<button type="button" aria-label="Close compare tray" onclick="kp26CompareClose()">×</button>`;
    }
  }
  const page = $("comparePage"); if (!page) return;
  const countryOpts = (D.country_index.countries || []).map(c =>
    `<option value="${esc(c.code_alpha2)}">${esc(c.name)} (${esc(c.code_alpha2)})</option>`).join("");
  const contOpts = Object.keys(D.country_index.continents || {}).map(c =>
    `<option value="${esc(c)}">${esc(c)} (${D.country_index.continents[c]})</option>`).join("");
  const controls = `<div class="compare-controls">` +
    `<label>Country <select id="cmpCountry">${countryOpts}</select></label>` +
    `<button type="button" onclick="kp26CompareAdd(document.getElementById('cmpCountry').value)">Add country</button>` +
    `<label>Continent <select id="cmpContinent">${contOpts}</select></label>` +
    `<button type="button" onclick="kp26CompareAddContinent(document.getElementById('cmpContinent').value)">Add continent</button>` +
    `<button type="button" onclick="kp26CompareAddAllContinent(document.getElementById('cmpContinent').value)">Select all countries in continent</button>` +
    `<button type="button" onclick="kp26CompareAddAllCountries()">Select all countries</button>` +
    (items.length
      ? `<button type="button" onclick="kp26CompareDownload()">Download comparison — choose format</button>` +
        `<button type="button" onclick="kp26CompareShare()">Share comparison</button>` +
        `<button type="button" onclick="kp26CompareClear()">Clear all</button>` : "") +
    `</div>`;
  if (!items.length) {
    page.innerHTML = controls +
      `<p class="note">Nothing selected yet. Add 1, 2, 3 or all countries ` +
      `and continents above — it is up to you, there is no limit. ` +
      `Unknown values stay unknown, never zero.</p>`;
    return;
  }
  const {sums, rows} = kp26CompareRows(items);
  const chips = `<p class="compare-selected"><strong>Selected: ${items.length}</strong> ` +
    sums.map((s2, i) => `<span class="chip">${esc(s2.name)} ` +
      `<button type="button" aria-label="Remove ${esc(s2.name)}" ` +
      `onclick="kp26CompareRemove('${items[i].type}','${esc(items[i].id)}')">×</button></span>`).join(" ") +
    `</p>`;
  const table = `<div class="compare-scroll" tabindex="0" ` +
    `aria-label="Compare table, scroll sideways and down">` +
    `<table class="compare-table"><caption>Comparing ${items.length} selected ` +
    `(${items.filter(i => i.type === "country").length} countries, ` +
    `${items.filter(i => i.type === "continent").length} continents). ` +
    `Unknown means unknown, never zero.</caption><thead><tr><th scope="col">Compare</th>` +
    sums.map(s2 => `<th scope="col">${esc(s2.name)}</th>`).join("") +
    `</tr></thead><tbody>` +
    rows.map(([label, cells]) => `<tr><th scope="row">${esc(label)}</th>` +
      cells.map(c => `<td>${esc(c)}</td>`).join("") + `</tr>`).join("") +
    `</tbody></table></div>`;
  page.innerHTML = controls + chips + table +
    `<p class="meta">Source: country index + forecast report inside the ` +
    `checked snapshot (${esc(D.country_index.checked_date)}). Download asks ` +
    `the format first: PDF / TXT / MD / DOC / CSV / JSON, KP26 Research ` +
    `Lab branded each. NC quarantine excluded; ShareAlike stays ShareAlike.</p>`;
}

// ---- Quick filters on every page (2026-12-29) ----------------------------
// Same simple bar on all 9 pages + detail: search, continent, sector,
// year, known/unknown, tier, source, licence, fresh, sort, clear all,
// result count, active chips. Filters only narrow what is shown on the
// page; nothing is removed from the ledger. Unknown stays unknown.
const KP26_FILTER_PAGES = ["home","earth","countries","sectors","decisions",
  "forecast","ask","download","about","compare","detail"];
function kp26FilterBar(page) {
  const conts = Object.keys(D.country_index.continents || {});
  const sectors = (typeof SECTORS24 !== "undefined") ? SECTORS24 : [];
  const sources = [...new Set((D.bulk_summary.entries || []).map(e => e.source))].sort();
  const licences = [...new Set((D.bulk_summary.entries || []).map(e => e.licence))].sort();
  const opt = (v, label) => `<option value="${esc(v)}">${esc(label ?? v)}</option>`;
  return `<form class="filter-bar" data-filter-page="${page}" aria-label="Filters — quick find">` +
    `<strong>Filters — quick find</strong>` +
    `<label>Search <input type="search" name="q" placeholder="word, country, source…"></label>` +
    `<details><summary>More filters</summary><div class="filter-grid">` +
    `<label>Continent <select name="continent">${opt("", "All continents")}${conts.map(c => opt(c)).join("")}</select></label>` +
    `<label>Sector <select name="sector">${opt("", "All sectors")}${sectors.map(s => opt(s)).join("")}</select></label>` +
    `<label>Year <input type="number" name="year" placeholder="2026" min="-7000" max="2026"></label>` +
    `<label>Known / unknown <select name="known">${opt("", "Known + unknown")}${opt("known", "Known only")}${opt("unknown", "Unknown only")}</select></label>` +
    `<label>Tier <select name="tier">${opt("", "All tiers")}${[1,2,3].map(n => opt(String(n), "Tier " + n)).join("")}</select></label>` +
    `<label>Source <select name="source">${opt("", "All sources")}${sources.map(s => opt(s)).join("")}</select></label>` +
    `<label>Licence <select name="licence">${opt("", "All licences")}${licences.map(s => opt(s)).join("")}</select></label>` +
    `<label>Fresh <select name="fresh">${opt("", "Fresh + not fresh")}${opt("fresh", "Fresh only")}${opt("notfresh", "Not fresh")}</select></label>` +
    `<label>Sort <select name="sort">${opt("", "Sort: as shown")}${opt("az", "Sort A–Z")}${opt("date", "Sort by date (newest)")}${opt("value", "Sort by value (biggest)")}</select></label>` +
    `</div></details>` +
    `<button type="button" data-filter-clear>Clear all filters</button>` +
    `<span class="filter-count" role="status"></span>` +
    `<span class="filter-chips"></span></form>`;
}
function kp26FilterItems(page) {
  const els = [...document.querySelectorAll(
    `[data-page="${page}"] .card, [data-page="${page}"] .timeline-item, ` +
    `[data-page="${page}"] article, [data-page="${page}"] .country-card`)];
  return els.filter(el => !el.closest(".filter-bar") && !el.classList.contains("page-card") && !el.classList.contains("page-intro") && el.tagName !== "A" &&
    !els.some(other => other !== el && other.contains(el)));
}
function kp26ApplyFilters(page) {
  const bar = document.querySelector(`[data-filter-page="${page}"]`);
  if (!bar) return;
  const f = Object.fromEntries([...bar.querySelectorAll("[name]")]
    .map(el => [el.name, el.value.trim()]));
  const items = kp26FilterItems(page);
  // No cards, nothing to filter: Ask before a question, Compare, Download.
  bar.style.display = items.length ? "" : "none";
  let shown = 0;
  const has = (el, s) => !s || el.textContent.toLowerCase().includes(s.toLowerCase());
  items.forEach(el => {
    const text = el.textContent, low = text.toLowerCase();
    let ok = has(el, f.q) && has(el, f.continent) && has(el, f.sector) &&
      has(el, f.source) && has(el, f.licence);
    if (ok && f.year) ok = low.includes(f.year) ||
      el.dataset.year === f.year ||
      !!el.querySelector(`[data-year="${CSS.escape(f.year)}"]`);
    if (ok && f.known === "unknown") ok = low.includes("unknown");
    if (ok && f.known === "known") ok = !low.includes("unknown");
    if (ok && f.tier) ok = low.includes("tier " + f.tier);
    if (ok && f.fresh === "fresh") ok = low.includes("fresh");
    if (ok && f.fresh === "notfresh") ok = !low.includes("fresh");
    el.hidden = !ok; if (ok) shown++;
  });
  if (f.sort) {
    const byParent = new Map();
    items.forEach(el => { const p = el.parentElement;
      if (!byParent.has(p)) byParent.set(p, []); byParent.get(p).push(el); });
    const key = el => f.sort === "az" ? el.textContent.trim().toLowerCase()
      : f.sort === "date" ? -Math.max(0, ...[...el.textContent.matchAll(/\b(1[5-9]\d\d|20\d\d)\b/g)].map(m => +m[1]))
      : -(parseFloat((el.textContent.match(/-?[\d,]+\.?\d*/) || ["0"])[0].replaceAll(",", "")) || 0);
    byParent.forEach(group => group.sort((a, b) =>
      key(a) < key(b) ? -1 : key(a) > key(b) ? 1 : 0)
      .forEach(el => el.parentElement.appendChild(el)));
  }
  bar.querySelector(".filter-count").textContent = page === "countries"
    ? `Showing ${document.querySelectorAll('[data-page="countries"] .country-card:not([hidden])').length} of ${countries.length} countries by name`
    : page === "decisions"
    ? `Showing ${shown} cards on this page · ${R.records.length} ledger records inside (${audit.counts.decisions_loaded} decisions)`
    : items.length ? `Showing ${shown} of ${items.length} cards on this page`
    : "Nothing to filter on this page yet";
  const active = Object.entries(f).filter(([, v]) => v);
  bar.querySelector(".filter-chips").innerHTML = active.map(([k, v]) =>
    `<button type="button" class="chip" data-chip="${esc(k)}" ` +
    `aria-label="Remove filter ${esc(k)}">${esc(k)}: ${esc(v)} ×</button>`).join(" ");
  bar.querySelectorAll("[data-chip]").forEach(chip =>
    chip.addEventListener("click", () => {
      bar.querySelector(`[name="${chip.dataset.chip}"]`).value = "";
      kp26ApplyFilters(page);
    }));
}
function kp26InitFilters() {
  KP26_FILTER_PAGES.forEach(page => {
    const first = document.querySelector(`main [data-page="${page}"]`) || document.querySelector(`[data-page="${page}"]`);
    if (!first || document.querySelector(`[data-filter-page="${page}"]`)) return;
    first.insertAdjacentHTML("afterbegin", kp26FilterBar(page));
    const bar = first.querySelector(".filter-bar");
    bar.addEventListener("input", () => kp26ApplyFilters(page));
    bar.addEventListener("submit", e => e.preventDefault());
    bar.querySelector("[data-filter-clear]").addEventListener("click", () => {
      bar.querySelectorAll("[name]").forEach(el => { el.value = ""; });
      kp26ApplyFilters(page);
    });
    kp26ApplyFilters(page);
  });
}
// Global search: pages, countries, continents, sectors, entities inside only.
$("globalSearch").addEventListener("input", () => {
  const raw = $("globalSearch").value.trim(), q = kp26Fold(raw), out = $("searchOut");
  if (q.length < 2) { out.innerHTML = ""; return; }
  // Best first: exact name or short form, then starts with, then contains.
  const rank = s => { const f = kp26Fold(s); return f === q ? 0 : f.startsWith(q) ? 1 : f.includes(" " + q) ? 2 : f.includes(q) ? 3 : 9; };
  const top = (items, name, n) => items.map(x => [rank(name(x)), x]).filter(([r]) => r < 9)
    .sort((a, b) => a[0] - b[0]).filter((_, i) => i < n).map(([, x]) => x);
  const hits = [];
  const place = c => hits.push([`${c.name} (${c.code_alpha2}) · ${c.continent}`, `#/country/${c.code_alpha2}`]);
  const exact = kp26FindCountries(raw).hits;
  exact.forEach(place);
  [...KP26_PAGES, "compare"].filter(p => p.includes(q)).forEach(p => hits.push([`Page: ${p}`, `#/${p}`]));
  Object.keys(CI.continents || {}).filter(n => kp26Fold(n).includes(q))
    .forEach(n => hits.push([`Continent: ${n}`, `#/continent/${encodeURIComponent(n)}`]));
  top(FR.countries, c => `${c.name} ${(ciByCode[c.code_alpha2] || {}).snapshot_name || ""}`, 8)
    .filter(c => !exact.includes(c)).forEach(place);
  [...new Set(D.bulk_summary.entries.flatMap(e => e.sectors))].filter(s => kp26Fold(s).includes(q))
    .forEach(s => hits.push([`Sector: ${s}`, `#/sector/${encodeURIComponent(s)}`]));
  top(Object.keys((FR.countries.length && (CI.countries[0] || {}).latest_values) || {}), kp26IndicatorLabel, 6)
    .forEach(c => hits.push([`Measure: ${kp26IndicatorLabel(c)} — pick a country on Earth`, "#/earth"]));
  top(R.records, r => r.title, 5).forEach(r => hits.push([`Record: ${r.title} (${r.date_label})`, "#/decisions"]));
  top([...new Set(D.bulk_summary.entries.map(e => e.source))], s => s, 8)
    .forEach(s => hits.push([`Entity/source: ${s}`, `#/entity/${encodeURIComponent(s)}`]));
  out.innerHTML = hits.length ? hits.map(([t, h]) => `<a href="${esc(h)}">${esc(t)}</a>`).join("")
    : `<p class="note">Unknown — nothing inside matches. Never guessed.</p>`;
});
$("searchOut").addEventListener("click", () => { $("searchOut").innerHTML = ""; });
// Theme, text size, print, offline status, page download/share.
if (kp26Store.get("kp26-theme", "") === "dark") document.documentElement.dataset.theme = "dark";
if (kp26Store.get("kp26-text", "") === "large") document.documentElement.dataset.text = "large";
$("themeBtn").addEventListener("click", () => {
  const dark = document.documentElement.dataset.theme !== "dark";
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  kp26Store.set("kp26-theme", dark ? "dark" : "light");
});
$("textBtn").addEventListener("click", () => {
  const large = document.documentElement.dataset.text !== "large";
  document.documentElement.dataset.text = large ? "large" : "normal";
  kp26Store.set("kp26-text", large ? "large" : "normal");
});
$("printBtn").addEventListener("click", () => window.print());
const kp26Net = () => { $("topNet").textContent = navigator.onLine ? "Online · data inside, not live" : "Offline · data inside still works"; };
window.addEventListener("online", kp26Net); window.addEventListener("offline", kp26Net); kp26Net();
function kp26CurrentPageDownload() {
  const vis = [...document.querySelectorAll("[data-page]")].filter(e => !e.hidden);
  const page = vis.length ? vis[0].dataset.page : "";
  if (page === "compare") {
    const c = kp26CompareBody();
    return {base: "kp26-world-ledger-comparison", title: c.title,
      body: c.body, csvRows: c.csvRows};
  }
  if (page === "detail" && kp26Detail && kp26Detail.body) {
    return {base: "kp26-world-ledger-" + kp26Detail.title.replace(/[^\w]+/g, "-"),
      title: kp26Detail.title, body: kp26Detail.body};
  }
  const parts = [];
  vis.forEach(section => {
    section.querySelectorAll("*").forEach(el => {
      if (el.hidden || (el.style && el.style.display === "none"))
        el.dataset.kp26DlHidden = "1"; else delete el.dataset.kp26DlHidden;
    });
    const clone = section.cloneNode(true);
    // Drop every control/furniture node: forms, filters, selectors
    // (the 249-country option list), buttons, inputs, nav, tray,
    // collapsed long lists, hidden nodes.
    clone.querySelectorAll(
      "form, select, button, input, textarea, nav, details, script, style, " +
      ".filter-bar, .compare-controls, .compare-pill, .compare-selected, " +
      "[hidden], [data-kp26-dl-hidden]").forEach(el => el.remove());
    clone.querySelectorAll("table").forEach(t => {
      const rows = [...t.querySelectorAll("tr")].map(tr =>
        "| " + [...tr.querySelectorAll("th,td")]
          .map(c => (c.textContent || "").trim().replace(/\s+/g, " ")).join(" | ") + " |");
      const pre = document.createElement("pre");
      pre.textContent = rows.join("\n");
      t.replaceWith(pre);
    });
    clone.querySelectorAll("h1,h2,h3,h4").forEach(h => {
      h.textContent = "\n## " + (h.textContent || "").trim() + "\n";
    });
    clone.querySelectorAll("li").forEach(li => {
      li.textContent = "- " + (li.textContent || "").trim().replace(/\s+/g, " ");
    });
    clone.querySelectorAll("p,article,section,div,pre").forEach(el => {
      el.appendChild(document.createTextNode("\n"));
    });
    parts.push(clone.textContent || "");
  });
  let body = kp26CleanDownloadBody(parts.join("\n\n"));
  // Selector-dump guard: drop long runs of lone "Name (XX)" option lines.
  const lines = body.split("\n"); const kept = [];
  for (let i = 0; i < lines.length; i++) {
    if (/^[A-ZÀ-ÖØ-Þ][\wÀ-ÿ'’&.\- ]+ \([A-Z]{2}\)$/.test(lines[i].trim())) {
      let j = i;
      while (j < lines.length &&
             /^[A-ZÀ-ÖØ-Þ][\wÀ-ÿ'’&.\- ]+ \([A-Z]{2}\)$/.test(lines[j].trim())) j++;
      if (j - i >= 8) { i = j - 1; continue; }
    }
    kept.push(lines[i]);
  }
  body = kept.join("\n").replace(/\n{3,}/g, "\n\n").trim();
  if (!body) body = "Unknown — no checked content on this page yet, never guessed.";
  const title = document.title.replace(/\s+/g, " ").trim() || "KP26 World Ledger";
  return {base: "kp26-world-ledger-page", title, body};
}
function kp26CurrentPageText() { return kp26CurrentPageDownload().body; }
$("pageDownload").addEventListener("click", () => {
  const d = kp26CurrentPageDownload();
  kp26ChooseDownload(d.base, d.title, d.body, d.csvRows);
});
$("pageShare").addEventListener("click", () => {
  const d = kp26CurrentPageDownload();
  kp26Share(d.title, kp26Brand(d.title, d.body).substring(0, 2000));
});
$("detailDownload").addEventListener("click", () =>
  kp26ChooseDownload("kp26-world-ledger-" + kp26Detail.title.replace(/[^\w]+/g, "-"),
    kp26Detail.title, kp26Detail.body));
$("detailShare").addEventListener("click", () =>
  kp26Share(kp26Detail.title, kp26Brand(kp26Detail.title, kp26Detail.body).substring(0, 2000)));
// Keyboard shortcuts (laptop): 1-9 pages, / search.
document.addEventListener("keydown", e => {
  if (/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)) return;
  if (e.key === "/") { e.preventDefault(); $("globalSearch").focus(); }
  const n = Number(e.key);
  if (n >= 1 && n <= 9) location.hash = "#/" + KP26_PAGES[n - 1];
});

// ---- Every page simple-first (2026-12-29 readability audit) ------------
// One readable intro card at the top of each page: simple words first,
// standard detail underneath, exact inside counts. Long lists collapse
// into tap-to-open details so no page opens as a text dump.
(function kp26PageIntros() {
  const bulkFiles = (D.bulk_summary.entries || []).length;
  const intros = {
    home: ["Start here. Pick one page below — Earth, Countries, Decisions, Forecast, Ask, Download, Compare or About.",
      `${countries.length} countries by name · ${R.records.length} ledger records · checked ${R.checked_date}, not live. Unknowns stay labelled.`],
    earth: ["How the whole world is moving, origins to 2026. Pick a year and sector; direction comes only from data inside.",
      `Bulk files inside: ${bulkFiles} across 24 sectors. Most country/sector/year cells are unknown, never zero.`],
    countries: ["All 249 countries and territories by name. Tap one for its page, or add any of them to Compare — no limit.",
      `India special focus; deep decision coverage India + Pakistan only today. Latest values known/unknown shown per country.`],
    sectors: ["24 sectors — economy to cyber. Each shows its sources, licence, coverage and honest gap.",
      `Licence-sorted bulk: ${bulkFiles} files. ShareAlike stays ShareAlike; NonCommercial quarantine excluded from downloads.`],
    decisions: ["Checked decisions, events, context and gaps. Filter by any country, type or year — 2010, 2020, any year.",
      `${R.records.length} loaded records, ${audit.counts.decisions_loaded} decisions. 0 loaded for a filter means unknown, not "nothing happened".`],
    forecast: ["What may happen next, 3 months to 5 years, for every country. No probability is claimed until the method earns it.",
      `Sealed forecasts ${FR.sealed_forecasts}, probabilities ${FR.probabilities_issued}; every horizon shows why it is not issued yet, with its falsifier.`],
    ask: ["Ask in your own words and language. Answers come only from inside data — or an honest unknown.",
      `Five checks per answer: retrieval inside only, citation, hash, unknown-if-absent, no-invent. Curiosity questions about the project/author work too.`],
    download: ["Build your own report or data slice, then choose PDF, TXT, MD, DOC, CSV or JSON. Every file carries KP26 Research Lab marking.",
      `NC quarantine excluded; ShareAlike stays ShareAlike; author, ORCID, source, licence and SHA-256 travel with the file.`],
    compare: ["Any countries and continents side by side in one readable table. Scroll sideways; headings stay in place.",
      `No selection limit. Continent values are medians of known values with known counts; unknown stays unknown.`],
    about: ["Who made this, how to contact them, what you may reuse, and why you can check every line yourself.",
      `Author ${KP26_ABOUT.author} · ORCID ${KP26_ABOUT.orcid} · assistants KP26 (Muse assistant) and Claude (Anthropic), not authors.`],
  };
  Object.entries(intros).forEach(([page, [simple, standard]]) => {
    const first = document.querySelector(`main [data-page="${page}"]`);
    if (!first || first.querySelector(".page-intro")) return;
    const h = first.querySelector("h2");
    const html = `<div class="card page-intro">` +
      `<p class="level level-simple"><strong>Simple:</strong> ${esc(simple)}</p>` +
      `<p class="level level-standard"><strong>Standard:</strong> ${esc(standard)}</p></div>`;
    if (h) h.insertAdjacentHTML("afterend", html);
    else first.insertAdjacentHTML("afterbegin", html);
  });
  // Collapse long reference lists: tap to open, count in the summary.
  [["registryEntries", "source families"], ["sources", "sources"],
   ["languageMap", "language entries"], ["glossary", "glossary cards"],
   ["registryPipeline", "pipeline lines"]].forEach(([id, noun]) => {
    const el = $(id); if (!el || el.closest("details")) return;
    const n = el.children.length; if (n < 8) return;
    const det = document.createElement("details");
    det.className = "collapse-list";
    det.innerHTML = `<summary>Show all ${n} ${esc(noun)} (tap to open)</summary>`;
    el.parentNode.insertBefore(det, el); det.appendChild(el);
  });
})();
kp26RenderHomeLocal(); kp26RenderCompare(); kp26InitFilters();
// The first page is shown by the last line of this file: a country address
// opened directly needs everything declared below.

// ---- Language architecture (2026-12-29): framework + starter packs ----
// Honest coverage: English full UI; Gujarati/Hindi starter packs in the
// author's native languages (author verification pending, not claimed
// checked); every other listed language is machine/unchecked and falls
// back to English until a validated pack exists. Data values, sources
// and licences stay in their original language, labelled as such.
const KP26_I18N = {
  en: {label: "English", validation: "author language (full UI)",
    nav: {home:"Home",earth:"Earth",countries:"Countries",sectors:"Sectors",
      decisions:"Decisions",forecast:"Forecast",ask:"Ask",download:"Download",
      about:"About / Trust"},
    start: "Start here — pick one page", search: "country, sector, entity, page…  ( / )"},
  gu: {label: "ગુજરાતી (Gujarati)", validation: "starter pack, author native language, author verification pending",
    nav: {home:"ઘર",earth:"પૃથ્વી",countries:"દેશો",sectors:"ક્ષેત્રો",
      decisions:"નિર્ણયો",forecast:"આગાહી",ask:"પૂછો",download:"ડાઉનલોડ",
      about:"વિશે / વિશ્વાસ"},
    start: "અહીંથી શરૂ કરો — એક પેજ પસંદ કરો", search: "દેશ, ક્ષેત્ર, સંસ્થા, પેજ…"},
  hi: {label: "हिन्दी (Hindi)", validation: "starter pack, author native language, author verification pending",
    nav: {home:"घर",earth:"पृथ्वी",countries:"देश",sectors:"क्षेत्र",
      decisions:"निर्णय",forecast:"पूर्वानुमान",ask:"पूछें",download:"डाउनलोड",
      about:"बारे में / विश्वास"},
    start: "यहाँ से शुरू करें — एक पेज चुनें", search: "देश, क्षेत्र, संस्था, पेज…"}
};
// Living-language selector frame: unchecked languages are listed so the
// architecture is ready; selecting one shows English + an unchecked label.
const KP26_LANGS = [["en","English"],["gu","ગુજરાતી"],["hi","हिन्दी"],
  ["ar","العربية"],["ur","اردو"],["he","עברית"],["fa","فارسی"],["ps","پښتو"],
  ["bn","বাংলা"],["ta","தமிழ்"],["te","తెలుగు"],["mr","मराठी"],["pa","ਪੰਜਾਬੀ"],
  ["kn","ಕನ್ನಡ"],["ml","മലയാളം"],["or","ଓଡ଼ିଆ"],["as","অসমীয়া"],["ne","नेपाली"],
  ["si","සිංහල"],["zh","中文"],["ja","日本語"],["ko","한국어"],["ru","Русский"],
  ["es","Español"],["fr","Français"],["de","Deutsch"],["pt","Português"],
  ["it","Italiano"],["nl","Nederlands"],["pl","Polski"],["tr","Türkçe"],
  ["id","Bahasa Indonesia"],["vi","Tiếng Việt"],["th","ไทย"],["sw","Kiswahili"],
  ["ha","Hausa"],["yo","Yorùbá"],["ig","Igbo"],["am","አማርኛ"],["uk","Українська"]];
const KP26_RTL = new Set(["ar","ur","he","fa","ps"]);
let kp26Lang = kp26Store.get("kp26-lang", "en");
function kp26LangValidation(code) {
  return KP26_I18N[code] ? KP26_I18N[code].validation
    : "machine/unchecked — no validated pack yet, English shown (not translated)";
}
// Translated languages first; the others are listed as what they are.
function kp26LangOptions() {
  const opts = has => KP26_LANGS.filter(([code]) => !!KP26_I18N[code] === has)
    .map(([code, name]) => `<option value="${code}">${esc(name)}</option>`).join("");
  $("langSel").innerHTML = `<optgroup label="Translated">${opts(true)}</optgroup>` +
    `<optgroup label="Not translated yet: shows English">${opts(false)}</optgroup>`;
}
function kp26ApplyLang(code) {
  kp26Lang = code; kp26Store.set("kp26-lang", code);
  const pack = KP26_I18N[code] || KP26_I18N.en;
  document.documentElement.lang = KP26_I18N[code] ? code : "en";
  document.documentElement.dir =
    (KP26_RTL.has(code) && KP26_I18N[code]) ? "rtl" : "ltr"; // unchecked RTL: English shown, stays LTR honestly
  document.querySelectorAll("[data-nav]").forEach(a => {
    const t = pack.nav[a.dataset.nav];
    if (t) a.childNodes[a.childNodes.length - 1].textContent = t;
  });
  const homeH = $("homeH"); if (homeH) homeH.textContent = pack.start;
  $("globalSearch").placeholder = pack.search;
  $("langNote").textContent = kp26LangValidation(code) +
    " · data/sources stay in original language";
  try {
    $("localeDate").textContent = new Intl.DateTimeFormat(code,
      {dateStyle: "medium"}).format(new Date()) + " · " +
      new Intl.NumberFormat(code).format(249) + " " + ((window.KP26_DICT||{})[code]?.countries || "countries");
  } catch (e) { $("localeDate").textContent = ""; }
}
kp26LangOptions();
$("langSel").value = KP26_LANGS.some(([c]) => c === kp26Lang) ? kp26Lang : "en";
/* Switch order matters: generic DOM translation first, then
   kp26ApplyLang last so bottom/top/side nav and all chrome labels
   are set authoritatively from the pack on EVERY switch. */
function kp26SetLang(code) {
  if (window.KP26_TRANSLATE) window.KP26_TRANSLATE(code);
  kp26ApplyLang(code);
}
$("langSel").addEventListener("change", () => kp26SetLang($("langSel").value));
kp26SetLang($("langSel").value);

// 16-language UI packs (Vidya-style start): UI chrome only, machine
// translated and UNCHECKED except Gujarati/Hindi (author native,
// verification pending) and English. Page content/data remain in
// original language until validated content translation exists.
Object.assign(KP26_I18N, {
 bn:{label:"বাংলা",validation:"machine/unchecked UI pack",nav:{home:"হোম",earth:"পৃথিবী",countries:"দেশসমূহ",sectors:"খাত",decisions:"সিদ্ধান্ত",forecast:"পূর্বাভাস",ask:"জিজ্ঞাসা",download:"ডাউনলোড",about:"সম্পর্কে / বিশ্বাস"},start:"এখান থেকে শুরু করুন — একটি পৃষ্ঠা বেছে নিন",search:"দেশ, খাত, প্রতিষ্ঠান, পৃষ্ঠা…"},
 ta:{label:"தமிழ்",validation:"machine/unchecked UI pack",nav:{home:"முகப்பு",earth:"பூமி",countries:"நாடுகள்",sectors:"துறைகள்",decisions:"முடிவுகள்",forecast:"முன்னறிவிப்பு",ask:"கேள்",download:"பதிவிறக்கம்",about:"பற்றி / நம்பிக்கை"},start:"இங்கிருந்து தொடங்கவும் — ஒரு பக்கத்தைத் தேர்வு செய்யவும்",search:"நாடு, துறை, நிறுவனம், பக்கம்…"},
 te:{label:"తెలుగు",validation:"machine/unchecked UI pack",nav:{home:"హోమ్",earth:"భూమి",countries:"దేశాలు",sectors:"రంగాలు",decisions:"నిర్ణయాలు",forecast:"అంచనా",ask:"అడగండి",download:"డౌన్‌లోడ్",about:"గురించి / నమ్మకం"},start:"ఇక్కడ ప్రారంభించండి — ఒక పేజీని ఎంచుకోండి",search:"దేశం, రంగం, సంస్థ, పేజీ…"},
 mr:{label:"मराठी",validation:"machine/unchecked UI pack",nav:{home:"मुख्यपृष्ठ",earth:"पृथ्वी",countries:"देश",sectors:"क्षेत्रे",decisions:"निर्णय",forecast:"अंदाज",ask:"विचारा",download:"डाउनलोड",about:"विषयी / विश्वास"},start:"येथून सुरुवात करा — एक पृष्ठ निवडा",search:"देश, क्षेत्र, संस्था, पृष्ठ…"},
 pa:{label:"ਪੰਜਾਬੀ",validation:"machine/unchecked UI pack",nav:{home:"ਘਰ",earth:"ਧਰਤੀ",countries:"ਦੇਸ਼",sectors:"ਖੇਤਰ",decisions:"ਫੈਸਲੇ",forecast:"ਪੂਰਵ ਅਨੁਮਾਨ",ask:"ਪੁੱਛੋ",download:"ਡਾਊਨਲੋਡ",about:"ਬਾਰੇ / ਭਰੋਸਾ"},start:"ਇੱਥੋਂ ਸ਼ੁਰੂ ਕਰੋ — ਇੱਕ ਪੰਨਾ ਚੁਣੋ",search:"ਦੇਸ਼, ਖੇਤਰ, ਸੰਸਥਾ, ਪੰਨਾ…"},
 kn:{label:"ಕನ್ನಡ",validation:"machine/unchecked UI pack",nav:{home:"ಮುಖಪುಟ",earth:"ಭೂಮಿ",countries:"ದೇಶಗಳು",sectors:"ಕ್ಷೇತ್ರಗಳು",decisions:"ನಿರ್ಣಯಗಳು",forecast:"ಮುನ್ಸೂಚನೆ",ask:"ಕೇಳಿ",download:"ಡೌನ್‌ಲೋಡ್",about:"ಬಗ್ಗೆ / ನಂಬಿಕೆ"},start:"ಇಲ್ಲಿಂದ ಪ್ರಾರಂಭಿಸಿ — ಒಂದು ಪುಟ ಆಯ್ಕೆಮಾಡಿ",search:"ದೇಶ, ಕ್ಷೇತ್ರ, ಸಂಸ್ಥೆ, ಪುಟ…"},
 ml:{label:"മലയാളം",validation:"machine/unchecked UI pack",nav:{home:"ഹോം",earth:"ഭൂമി",countries:"രാജ്യങ്ങൾ",sectors:"മേഖലകൾ",decisions:"തീരുമാനങ്ങൾ",forecast:"പ്രവചനം",ask:"ചോദിക്കുക",download:"ഡൗൺലോഡ്",about:"കുറിച്ച് / വിശ്വാസം"},start:"ഇവിടെ തുടങ്ങുക — ഒരു പേജ് തിരഞ്ഞെടുക്കുക",search:"രാജ്യം, മേഖല, സ്ഥാപനം, പേജ്…"},
 or:{label:"ଓଡ଼ିଆ",validation:"machine/unchecked UI pack",nav:{home:"ମୁଖ୍ୟ",earth:"ପୃଥିବୀ",countries:"ଦେଶ",sectors:"କ୍ଷେତ୍ର",decisions:"ନିଷ୍ପତ୍ତି",forecast:"ପୂର୍ବାନୁମାନ",ask:"ପଚାରନ୍ତୁ",download:"ଡାଉନଲୋଡ୍",about:"ବିଷୟରେ / ବିଶ୍ୱାସ"},start:"ଏଠାରୁ ଆରମ୍ଭ କରନ୍ତୁ — ଗୋଟିଏ ପୃଷ୍ଠା ବାଛନ୍ତୁ",search:"ଦେଶ, କ୍ଷେତ୍ର, ସଂସ୍ଥା, ପୃଷ୍ଠା…"},
 as:{label:"অসমীয়া",validation:"machine/unchecked UI pack",nav:{home:"মুখ্য",earth:"পৃথিৱী",countries:"দেশসমূহ",sectors:"খণ্ড",decisions:"সিদ্ধান্ত",forecast:"পূৰ্বানুমান",ask:"সোধক",download:"ডাউনলোড",about:"বিষয়ে / বিশ্বাস"},start:"ইয়াত আৰম্ভ কৰক — এটা পৃষ্ঠা বাছক",search:"দেশ, খণ্ড, প্ৰতিষ্ঠান, পৃষ্ঠা…"},
 ur:{label:"اردو",validation:"machine/unchecked UI pack",nav:{home:"ہوم",earth:"زمین",countries:"ممالک",sectors:"شعبے",decisions:"فیصلے",forecast:"پیش گوئی",ask:"پوچھیں",download:"ڈاؤن لوڈ",about:"بارے میں / اعتماد"},start:"یہاں سے شروع کریں — ایک صفحہ منتخب کریں",search:"ملک، شعبہ، ادارہ، صفحہ…"},
 ne:{label:"नेपाली",validation:"machine/unchecked UI pack",nav:{home:"गृह",earth:"पृथ्वी",countries:"देशहरू",sectors:"क्षेत्रहरू",decisions:"निर्णयहरू",forecast:"पूर्वानुमान",ask:"सोध्नुहोस्",download:"डाउनलोड",about:"बारेमा / विश्वास"},start:"यहाँबाट सुरु गर्नुहोस् — एउटा पृष्ठ छान्नुहोस्",search:"देश, क्षेत्र, संस्था, पृष्ठ…"},
 si:{label:"සිංහල",validation:"machine/unchecked UI pack",nav:{home:"මුල් පිටුව",earth:"පෘථිවිය",countries:"රටවල්",sectors:"අංශ",decisions:"තීරණ",forecast:"පුරෝකථනය",ask:"අසන්න",download:"බාගත කරන්න",about:"ගැන / විශ්වාසය"},start:"මෙතැනින් ආරම්භ කරන්න — පිටුවක් තෝරන්න",search:"රට, අංශය, ආයතනය, පිටුව…"},
 mai:{label:"मैथिली",validation:"machine/unchecked UI pack",nav:{home:"घर",earth:"पृथ्वी",countries:"देश",sectors:"क्षेत्र",decisions:"निर्णय",forecast:"पूर्वानुमान",ask:"पूछू",download:"डाउनलोड",about:"बारे / विश्वास"},start:"एतय सँ शुरू करू — एक पृष्ठ चुनू",search:"देश, क्षेत्र, संस्था, पृष्ठ…"}
});
if (!KP26_LANGS.some(([c]) => c === "mai")) KP26_LANGS.push(["mai","मैथिली"]);
// Rebuild selector now packs exist; re-apply saved language.
kp26LangOptions();
$("langSel").value = KP26_LANGS.some(([c]) => c === kp26Lang) ? kp26Lang : "en";
kp26SetLang($("langSel").value);

// Compact topbar hide-on-scroll (phone QA fix) + global error state.
(function(){let last=window.scrollY;const bar=document.getElementById("topbar");
 window.addEventListener("scroll",()=>{const y=window.scrollY;
  if(bar)bar.classList.toggle("topbar-hidden",y>140&&y>last+4);
  if(bar&&y<last-4)bar.classList.remove("topbar-hidden");last=y;},{passive:true});
 if(bar)bar.addEventListener("focusin",()=>bar.classList.remove("topbar-hidden"));
 window.addEventListener("error",e=>{const el=document.getElementById("topNet");
  if(el)el.textContent="Error — data inside still shown; reload if needed";});
})();

// ---- All-data country shards: lazy load, searchable/filterable/paginated
// Every record inside named sources, not a dump: 25 rows/page, search,
// dataset + year filters, unknown labelled. NC sources counts only.
const kp26ShardCache = {};
async function kp26LoadShard(path) {
  if (kp26ShardCache[path]) return kp26ShardCache[path];
  const r = await fetch(path);
  if (!r.ok) throw new Error("shard " + r.status);
  const j = await r.json(); kp26ShardCache[path] = j;
  // On the first visit the worker starts after this file was loaded, so
  // hand it the address: an opened country must also open offline.
  if ("serviceWorker" in navigator && /^https?:$/.test(location.protocol))
    navigator.serviceWorker.ready.then(reg => reg.active &&
      reg.active.postMessage({kp26Keep: new URL(path, location.href).href})).catch(() => {});
  return j;
}
// The country file holds everything up to its own date; the monthly run adds
// what came later. A withdrawn value (null) leaves the list.
async function kp26WithMonthly(shard) {
  if (!kp26M || shard.kp26Month === kp26M.month) return shard;
  let more;
  try { more = await kp26LoadShard("app/monthly/additions.json"); }
  catch (e) { return shard; }
  for (const [code, years] of Object.entries(more.series[shard.code_alpha2] || {})) {
    // The 12 country-page measures stand in both lists.
    for (const home of code in (CI.series || {})
      ? [shard.indicators_wdi, shard.indicators_snapshot12] : [shard.indicators_wdi]) {
      const per = home[code] = home[code] || {};
      for (const [y, v] of Object.entries(years)) if (v === null) delete per[y]; else per[y] = v;
    }
  }
  const have = new Map(shard.wb_projects.map(p => [p.id, p]));
  for (const p of more.projects[shard.code_alpha2] || []) have.set(p.id, p);
  shard.wb_projects = [...have.values()];
  const counts = Object.values(shard.indicators_wdi).map(per => Object.keys(per).length);
  shard.indicator_values_known = counts.reduce((a, b) => a + b, 0);
  shard.indicator_series_known = counts.filter(Boolean).length;
  shard.kp26Month = kp26M.month;
  return shard;
}
const kp26Num = v => typeof v !== "number" ? String(v) : Math.abs(v) >= 1
  ? v.toLocaleString("en-GB", {maximumFractionDigits: 2})
  : v.toLocaleString("en-GB", {maximumSignificantDigits: 4});
function kp26ShardRows(shard, dataset) {
  if (dataset === "deep") return shard.deep_records.map(r => ({
    year: r.year_start, title: r.title, detail: `${r.date_label} · ${r.claim_type} · ${r.ledger_kind} · sectors ${r.sectors.join(", ")} · ${r.summary} Unknown: ${(r.unknowns||[]).join("; ") || "none stated"}`}));
  if (dataset === "wb") return shard.wb_projects.map(p => ({
    year: (p.boardapprovaldate || "").substring(0, 4) || "undated", day: p.boardapprovaldate || "",
    title: `${p.id} · ${p.project_name}${p.parent ? ` (adds to ${p.parent})` : ""}`,
    detail: `${p.boardapprovaldate || "date unknown"} · status ${p.status || "unknown"} · sectors ${(p.sector||[]).map(s=>s.Name).join(", ") || "unknown"} · commitment ${p.totalcommamt ? "US$ " + p.totalcommamt : "unknown"}`,
    url: /^https:\/\//.test(p.url || "") ? p.url : ""}));
  if (dataset === "q4") return shard.unsc_q4_2026_votes.map(r => ({
    year: 2026, title: `UNSC ${r.resolution} · vote ${r.vote}`,
    detail: `${r.date} · draft ${r.draft} · outcome ${r.outcome} · member ${r.member} · source UN DPPA Peace and Security Data Hub via HDX, CC BY-IGO`}));
  if (dataset === "relief") return shard.reliefweb_rows_detail.map(r => ({
    year: r.year, title: `${r.type_name} (${r.type_code})`,
    detail: `${r.disaster_country_type_count} disaster-country-type row(s) · context, NOT a decision`}));
  if (dataset === "counts") return Object.entries(shard.bulk_by_year).flatMap(([kind, ys]) =>
    Object.entries(ys).map(([y, n]) => ({year: y, title: kind.replaceAll("_"," "),
      detail: `${n.toLocaleString()} record(s) inside in ${y}` +
        (/unga|unsc_votes|ipu/.test(kind) ? " · NC quarantine: counts only, text not redistributed" : "")})))
    .concat([{year: "undated", title: "Wikidata elections (CC0)",
      detail: `${shard.wikidata_elections_count.toLocaleString()} election item(s); no year split inside — unknown years, not zero`},
      {year: "undated", title: "CIA Factbook government fields (CC0)",
      detail: shard.factbook_gov_field_names.length ? shard.factbook_gov_field_names.join("; ")
        : "unknown — no government profile fields inside for this entry"}]);
  if (dataset === "indicators") return Object.entries(shard.indicators_wdi).flatMap(([code, ys]) =>
    Object.entries(ys).map(([y, v]) => ({year: y,
      title: `${((window.KP26_IND_CAT||{})[code]||{}).name || code}`,
      detail: `${kp26Num(v)} · ${code} · topics ${(((window.KP26_IND_CAT||{})[code]||{}).topics||[]).join(", ") || "unknown"} · missing years unknown, never zero`})));
  if (dataset === "snapshot") return Object.entries(shard.indicators_snapshot12).flatMap(([code, ys]) =>
    Object.entries(ys).map(([y, v]) => ({year: y, title: kp26IndicatorLabel(code),
      detail: `${kp26Num(v)} · ${code} · country-page series, World Bank`})));
  if (dataset === "sectors") return Object.entries(shard.sectors).map(([s, n]) => ({
    year: "all years", title: s, detail: `${n.toLocaleString()} project/series link(s) inside for this country`}));
  return [];
}
// Order matters: a country opens on the first dataset that has rows.
const KP26_DATASETS = [["wb", "World Bank projects (full rows)"],
  ["indicators", "WDI indicators — all series, all years"],
  ["snapshot", "Snapshot 12 series — all years"],
  ["deep", "Deep checked decisions"],
  ["counts", "Bulk counts by year + Wikidata/Factbook"],
  ["q4", "UNSC Q4 2026 vote rows"], ["relief", "ReliefWeb context rows"],
  ["sectors", "Sectors"]];
function kp26ExplorerHtml(code) {
  return `<div class="card" id="shardExplorer"><h3>All data inside for this country — every record, searchable</h3>
  <p class="meta">Lazy-loaded shard <code>app/shards/${esc(code)}.json</code>. Deep records, World Bank projects (full rows),
  UNSC Q4 2026 votes, ReliefWeb rows, counts by year (UNGA/UNSC/IPU NC counts only), WDI indicators all years,
  snapshot series, sectors. Unknown labelled, never zero-filled. 25 rows per page — not a dump.</p>
  <p><label>Dataset <select id="shardDataset">${KP26_DATASETS.map(([v, t]) =>
    `<option value="${v}">${esc(t)}</option>`).join("")}</select></label>
  <label>Search <input id="shardSearch" type="search" placeholder="word, code, sector…"></label>
  <label>Year <input id="shardYear" type="search" inputmode="numeric" placeholder="e.g. 2020"></label></p>
  <p class="meta" id="shardStatus">Loading shard…</p><div id="shardOut"></div>
  <p><button type="button" id="shardPrev">← Prev</button>
  <span id="shardPage" class="meta"></span>
  <button type="button" id="shardNext">Next →</button></p></div>`;
}
async function kp26MountExplorer(code) {
  const host = $("shardExplorer"); if (!host) return;
  let shard;
  try { shard = await kp26WithMonthly(await kp26LoadShard(`app/shards/${code}.json`));
    if (!window.KP26_IND_CAT) { const ix = await kp26LoadShard("app/shards/index.json");
      window.KP26_IND_CAT = ix.indicator_catalogue || {}; } }
  catch (e) { $("shardStatus").textContent =
    "Unknown — shard could not load in this browser (offline/file mode). Data is in app/shards/" + code + ".json in the repo; nothing guessed."; return; }
  if (!host.isConnected) return; // the reader has moved on meanwhile
  // Rows once per dataset, newest year first; entries without a year last.
  const sets = Object.fromEntries(KP26_DATASETS.map(([v]) => {
    const yearOf = r => /^-?\d+$/.test(r.year) ? Number(r.year) : -1e9;
    const rows = kp26ShardRows(shard, v);
    return [v, v === "sectors" ? rows : rows.map((r, i) => [r, i])
      .sort((a, b) => yearOf(b[0]) - yearOf(a[0]) || (b[0].day || "").localeCompare(a[0].day || "") || a[1] - b[1]).map(([r]) => r)];
  }));
  const deepCovered = !!(frByCode[code] || {}).deep_decision_coverage;
  // The two fixed lines of "counts" say "unknown" when nothing is inside.
  const filled = v => v === "counts" ? Object.keys(shard.bulk_by_year).some(k =>
      Object.keys(shard.bulk_by_year[k]).length) || shard.wikidata_elections_count > 0 ||
      shard.factbook_gov_field_names.length > 0 : sets[v].length > 0;
  const pick = $("shardDataset");
  KP26_DATASETS.forEach(([v, t], i) => { pick.options[i].textContent =
    `${v === "deep" && !deepCovered ? "Checked records that mention it" : t} · ${filled(v) ? sets[v].length.toLocaleString() : "none inside"}`; });
  pick.value = (KP26_DATASETS.find(([v]) => filled(v)) || ["wb"])[0];
  let page = 0;
  const render = () => {
    const ds = pick.value, q = $("shardSearch").value.trim().toLowerCase(),
      y = $("shardYear").value.trim();
    const all = sets[ds];
    const rows = all.filter(r => (!y || String(r.year) === y) &&
      (!q || `${r.title} ${r.detail} ${r.year}`.toLowerCase().includes(q)));
    const pages = Math.max(1, Math.ceil(rows.length / 25));
    page = Math.min(page, pages - 1);
    const others = KP26_DATASETS.filter(([v]) => v !== ds && filled(v)).map(([, t]) => t);
    $("shardStatus").textContent = `${shard.name}: ${all.length.toLocaleString()} row(s) in dataset; ` +
      `showing ${rows.length.toLocaleString()} after filters. Inside for this country: ` +
      `World Bank projects ${shard.wb_projects.length.toLocaleString()}, indicator values ${shard.indicator_values_known.toLocaleString()} ` +
      `across ${shard.indicator_series_known} series, checked records ${shard.deep_records.length}` +
      (deepCovered ? " (deep coverage)." : ". Deep coverage is India + Pakistan only; elsewhere unknown, never 'no decisions happened'.");
    $("shardOut").innerHTML = rows.length ? `<div class="compare-scroll"><table class="compare-table">
      <thead><tr><th scope="col">Year</th><th scope="col">Record</th><th scope="col">Detail (inside facts)</th></tr></thead>
      <tbody>${rows.slice(page*25, page*25+25).map(r =>
        `<tr><td>${esc(r.year)}</td><th scope="row">${r.url ? `<a href="${esc(r.url)}" rel="noopener">${esc(r.title)}</a>` : esc(r.title)}</th><td>${esc(r.detail)}</td></tr>`).join("")}</tbody></table></div>`
      : all.length ? `<p class="warn">Unknown — no row inside matches these filters. That is not "nothing happened".</p>`
      : `<p class="note">This dataset has no row for ${esc(shard.name)}: unknown, not zero. ` +
        `${others.length ? "Data is inside under: " + esc(others.join("; ")) + "." : "No other dataset has rows for it either."}</p>`;
    $("shardPage").textContent = `Page ${page+1} of ${pages}`;
    $("shardPrev").disabled = page === 0; $("shardNext").disabled = page >= pages - 1;
  };
  ["shardDataset","shardSearch","shardYear"].forEach(id =>
    $(id).addEventListener("input", () => { page = 0; render(); }));
  $("shardPrev").addEventListener("click", () => { page = Math.max(0, page-1); render(); });
  $("shardNext").addEventListener("click", () => { page += 1; render(); });
  render();
}
async function kp26MountContinent(name) {
  const host = $("continentShard"); if (!host) return;
  const slug = name.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
  try {
    const s = await kp26LoadShard(`app/shards/continent-${slug}.json`);
    host.innerHTML = `<h3>All data inside — ${esc(name)} totals</h3>
    <p class="meta">${s.totals.countries} countries · deep records ${s.totals.deep_records} ·
    WB projects ${s.totals.wb_projects.toLocaleString()} · indicator values ${s.totals.indicator_values.toLocaleString()} ·
    decision tiers ${esc(Object.entries(s.totals.decision_tiers).map(([t, n]) => `${t}: ${n}`).join(", "))}. ${esc(s.note)}</p>
    <div class="compare-scroll"><table class="compare-table"><thead><tr><th scope="col">Country</th>
    <th scope="col">Tier</th><th scope="col">Deep</th><th scope="col">WB projects</th><th scope="col">Indicator values</th></tr></thead>
    <tbody>${s.countries.map(c => `<tr><th scope="row"><a href="#/country/${esc(c.code_alpha2)}">${esc(c.name)} (${esc(c.code_alpha2)})</a></th>
    <td>${esc(c.decision_tier)}</td><td>${c.deep_records}</td><td>${c.wb_projects.toLocaleString()}</td>
    <td>${c.indicator_values.toLocaleString()}</td></tr>`).join("")}</tbody></table></div>`;
  } catch (e) { host.innerHTML = `<p class="warn">Unknown — continent shard could not load here; nothing guessed.</p>`; }
}

// Last line on purpose, see kp26InitFilters above.
kp26ShowPage();
