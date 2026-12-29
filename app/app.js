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

// Hero badges: counts computed from loaded data only.
$("heroBadges").innerHTML = [
  `${countries.length} country/territory frame entries`,
  "7 continents",
  `${R.records.length} ledger records · ${R.completeness_audit.counts.decisions_loaded} decisions, nothing hidden`,
  "Origins to 2026",
  "Forecasts 3 months to 5 years (demo)",
  `Fresh ${R.fresh_this_month.month}: ${R.fresh_this_month.items.length} checked item(s)`,
  "Checked 2026-12-28 · not live"
].map(b => `<span class="badge">${esc(b)}</span>`).join("");


// Fresh this month + all-signals taxonomy.
const fresh = R.fresh_this_month;
$("freshCoverage").textContent = `Fresh month ${fresh.month} · checked ${fresh.checked_date}. ${fresh.coverage_label}`;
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
  <p class="meta"><strong>By label:</strong> ${countLine(audit.counts.by_label)}<br>
  <strong>By sector:</strong> ${countLine(audit.counts.by_sector)}</p></div>`;
const countryName = code => (countries.find(c => c.code_alpha2 === code) || {}).name || code;
const fillLedger = (id, values, labelFn) => {
  $(id).innerHTML += [...new Set(values.filter(Boolean))].sort()
    .map(v => `<option value="${esc(v)}">${esc(labelFn ? labelFn(v) : String(v).replaceAll("_", " "))}</option>`).join("");
};
fillLedger("ledgerCountry", R.records.flatMap(r => r.countries), c => `${countryName(c)} (${c})`);
fillLedger("ledgerContinent", R.records.map(r => r.continent));
fillLedger("ledgerSector", R.records.flatMap(r => r.sectors));
fillLedger("ledgerSignal", R.records.map(r => r.signal_type));
fillLedger("ledgerLabel", R.records.map(r => r.claim_type));
fillLedger("ledgerKind", R.records.map(r => r.ledger_kind));
function renderLedger() {
  const country = $("ledgerCountry").value, continent = $("ledgerContinent").value;
  const sector = $("ledgerSector").value, signal = $("ledgerSignal").value;
  const label = $("ledgerLabel").value, kind = $("ledgerKind").value;
  const from = $("ledgerFrom").value === "" ? null : Number($("ledgerFrom").value);
  const to = $("ledgerTo").value === "" ? null : Number($("ledgerTo").value);
  const rows = R.records.filter(r =>
    (!country || r.countries.includes(country)) &&
    (!continent || r.continent === continent) &&
    (!sector || r.sectors.includes(sector)) &&
    (!signal || r.signal_type === signal) &&
    (!label || r.claim_type === label) &&
    (!kind || r.ledger_kind === kind) &&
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
  $("ledgerItems").innerHTML = rows.length ? rows.map(r => `
    <article class="timeline-item ledger-item" data-record-id="${esc(r.id)}">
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
    : `<p class="note">No loaded record matches these filters. The ledger still holds all ${R.records.length} records; widen the filters to see them.</p>`;
}
["ledgerCountry", "ledgerContinent", "ledgerSector", "ledgerSignal",
 "ledgerLabel", "ledgerKind", "ledgerFrom", "ledgerTo", "ledgerSort"]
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
  "only. No APK yet — an APK wrapper is a later step, not claimed. Install " +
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
fillSelect($("sel2"), true, "PK");
fillSelect($("sel3"), true, "");
function renderSelection() {
  const codes = [$("sel1").value, $("sel2").value, $("sel3").value].filter(Boolean);
  const picked = codes.map(code => countries.find(c => c.code_alpha2 === code)).filter(Boolean);
  const isDeepPair = codes.includes("IN") && codes.includes("PK");
  $("selectionOut").innerHTML = `<div class="grid">${picked.map(c => `
    <div class="card"><h3>${esc(c.name)}</h3>
    <p>${tag(c.claim_type)} Tier ${c.coverage_tier} · ${esc(c.continent_primary)} (primary frame)</p>
    <p class="meta">Source: ${sourceLink(c.source_id)} · checked ${esc(c.checked_date)} · ${esc(c.freshness.replaceAll("_", " "))}</p>
    ${c.unknowns.length ? `<p><strong>Unknowns:</strong></p>${list(c.unknowns)}` : "<p>Deep example loaded below.</p>"}
    </div>`).join("")}</div>
    <p class="note">${isDeepPair
      ? "India + Pakistan is the deep example in section 9 below."
      : "Deep decision record not built for this selection yet. The frame and unknowns above are the honest answer for v1; no summary is invented."}</p>`;
  $("deepSection").style.opacity = isDeepPair ? "1" : "0.55";
}
["sel1", "sel2", "sel3"].forEach(id => $(id).addEventListener("change", renderSelection));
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
  return `<div class="card"><h3>${esc(u.name)}</h3><p>${esc(u.role)}</p>
  <p class="meta">Loaded records labelled here: ${n} · allowed claim types:
  ${u.claim_types_allowed.join(", ")}</p></div>`;
}).join("");
$("empiricalViews").innerHTML = (MV.empirical_views || []).map(v => `
  <div class="card"><h3>${esc(v.name)} (${v.count})</h3>
  <p><strong>Simple:</strong> ${esc(v.simple)}</p>
  <p><strong>Standard:</strong> ${esc(v.standard)}</p>
  <p class="meta">Membership: ${esc(v.membership_rule)}</p></div>`).join("");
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
const CI = D.country_index || {countries: [], continents: {}};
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
          <h4>${c.special_focus ? "★ " : ""}${esc(c.name)} (${esc(c.code_alpha2)})</h4>
          <p class="meta">Tier ${c.coverage_tier}${c.special_focus ? " · special focus" : ""} ·
          latest snapshot: ${c.snapshot_iso3 ? `${known}/12 series` : "unknown"}</p></div>`;
      }).join("") + "</div>";
  }).join("");
}
["countrySearch", "countryContinent"].forEach(id =>
  $(id).addEventListener("input", renderEveryCountry));
renderEveryCountry();

// PWA offline shell: http(s) only, so file:// opening never errors.
if ("serviceWorker" in navigator && /^https?:$/.test(location.protocol)) {
  navigator.serviceWorker.register("sw.js").then(reg => {
    reg.addEventListener("updatefound", () => {
      $("installStatus").textContent = "Update downloaded — reopen to use the newest checked snapshot";
    });
  }).catch(() => {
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
  const ci = ciByCode[c.code_alpha2] || {};
  const known = Object.entries(ci.latest_values || {}).filter(([, v]) => v);
  const simple = `${c.special_focus ? "★ " : ""}${c.name}: Tier ${c.coverage_tier}, ${c.continent}. ` +
    (c.deep_decision_coverage
      ? `${c.decision_records_inside.length} checked record(s) inside. `
      : "No checked decision record yet — its decisions are unknown here, never guessed. ") +
    `Forecast: not issued at any horizon (sealed ${FR.sealed_forecasts}, probabilities ${FR.probabilities_issued}).`;
  const standard = `Latest snapshot values: ${known.length}/12 series` +
    (known.length ? " (" + known.map(([code, v]) =>
      `${(CI.series[code] || {}).name || code} ${v.year}: ${Number(v.value).toLocaleString(undefined, {maximumFractionDigits: 2})}`).join("; ") + ")" : " — unknown, never zero") +
    `. Baseline: ${FR.baseline}. Not issued because: ${forecastReasons(c).join("; ")}. ` +
    `Fresh this month: ${c.fresh_this_month.length}; promises: ${c.promises.length}. Checked ${FR.checked_date}.`;
  return `<article class="timeline-item ask-answer">
    <h4>${esc(c.name)} (${esc(c.code_alpha2)})</h4>
    ${tag(c.deep_decision_coverage ? "report" : "unknown")}
    <span class="tag">forecast not issued</span>
    ${level !== "standard" ? `<p class="level level-simple"><strong>Simple:</strong> ${esc(simple)}</p>` : ""}
    ${level !== "simple" ? `<p class="level level-standard"><strong>Standard:</strong> ${esc(standard)}</p>` : ""}
    ${c.decision_records_inside.length ? `<p class="meta"><strong>Decisions/records inside:</strong> ` +
      c.decision_records_inside.map(r => `${esc(r.title)} (${esc(r.date_label)}, ${esc(r.claim_type.replaceAll("_", " "))})`).join(" · ") + "</p>"
      : `<p class="meta"><strong>Unknown:</strong> ${esc(c.decision_records_note)} Deep coverage is India + Pakistan only today.</p>`}
    <p class="meta">Source: inside snapshot — country index + forecast report (World Bank WDI licence-gated series; checked ${esc(FR.checked_date)}). Full report: section 19 below.</p>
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
function askLedger(raw) {
  const q = raw.trim().toLowerCase();
  const level = $("askLevel").value || "both";
  if (!q) { $("askOut").innerHTML = `<p class="note">Ask about a country, a decision, or a forecast — for example “India forecast”.</p>`; return; }
  const tokens = q.split(/[^a-z0-9]+/).filter(t => t.length > 2 &&
    !["the", "what", "about", "show", "tell", "forecast", "forecasts", "decision", "decisions", "country", "will", "happen"].includes(t));
  const wantsForecast = /forecast|future|predict|will/.test(q);
  const countryHits = FR.countries.filter(c =>
    q.includes(c.name.toLowerCase()) || tokens.includes(c.code_alpha2.toLowerCase()));
  const recordHits = R.records.filter(r => tokens.length &&
    tokens.every(t => `${r.title} ${r.summary} ${r.countries.join(" ")}`.toLowerCase().includes(t)));
  const freshHits = fresh.items.filter(f => tokens.length &&
    tokens.some(t => `${f.title} ${f.summary} ${f.actor}`.toLowerCase().includes(t)));
  let html = "";
  if (countryHits.length) html += `<p class="note">${countryHits.length} countr${countryHits.length > 1 ? "ies" : "y"} matched — all shown, no top-N cut.</p>` + countryHits.map(c => countryAnswer(c, level)).join("");
  if (recordHits.length && !wantsForecast) html += `<p class="note">${recordHits.length} record(s) matched — all shown, no top-N cut.</p>` + recordHits.map(r => recordAnswer(r, level)).join("");
  if (freshHits.length) html += freshHits.map(f => `<article class="timeline-item ask-answer">
    <span class="date">${esc(f.date)}</span> ${tag(f.claim_type)}<span class="tag">fresh</span>
    <h4>${esc(f.title)}</h4><p>${esc(f.summary)}</p>
    <p class="meta">Source: ${sourceLink(f.source_id)} · checked ${esc(f.checked_date)} · Claim <code>${esc(f.claim_id)}</code></p>
    ${f.unknowns.length ? `<p class="meta"><strong>Unknown:</strong> ${f.unknowns.map(esc).join("; ")}</p>` : ""}</article>`).join("");
  if (!html) html = `<article class="timeline-item ask-answer">${tag("unknown")}
    <h4>Unknown — not inside the checked data</h4>
    <p class="level level-simple"><strong>Simple:</strong> I cannot answer “${esc(raw.trim())}” from what is inside this snapshot, so I will not guess.</p>
    <p class="level level-standard"><strong>Standard:</strong> Inside today: ${FR.frame_entries} countries by name, ${R.records.length} ledger records (deep: India + Pakistan), ${fresh.items.length} fresh item(s), sealed forecasts ${FR.sealed_forecasts}, probabilities ${FR.probabilities_issued}. Try a country name, “India forecast”, or a record word like “treaty”.</p></article>`;
  $("askOut").innerHTML = html;
}
$("askBtn").addEventListener("click", () => askLedger($("askInput").value));
$("askInput").addEventListener("keydown", e => { if (e.key === "Enter") askLedger($("askInput").value); });
$("askLevel").addEventListener("change", () => { if ($("askInput").value.trim()) askLedger($("askInput").value); });
$("askChips").innerHTML = ["India forecast", "Pakistan decisions", "Kenya forecast",
  "Indus treaty", "Fresh this month", "Antarctica"]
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
      return `<article class="timeline-item fr-item" data-country="${esc(c.name)}">
        <h4>${c.special_focus ? "★ " : ""}${esc(c.name)} (${esc(c.code_alpha2)}) · Tier ${c.coverage_tier}</h4>
        ${tag(c.deep_decision_coverage ? "report" : "unknown")}
        <span class="tag">sealed 0 · probability not issued</span>
        <p class="level level-simple"><strong>Simple:</strong> ${c.deep_decision_coverage
          ? `${c.decision_records_inside.length} checked record(s) inside; forecast not issued yet, so what will happen is not claimed.`
          : "No checked decision record yet — unknown, never guessed. Forecast not issued."}</p>
        <p class="meta"><strong>Standard:</strong> latest snapshot ${known}/12 series (${esc(c.latest_status.replaceAll("_", " "))}) ·
        fresh ${c.fresh_this_month.length} · promises ${c.promises.length} ·
        horizons ${c.forecast_horizons.map(h => `${horizonLabel(h.months)}: ${h.status.replaceAll("_", " ")}`).join(" · ")}</p>
        ${c.decision_records_inside.length
          ? `<p class="meta"><strong>Decisions/records inside:</strong> ${c.decision_records_inside.map(r => `${esc(r.title)} (${esc(r.date_label)})`).join(" · ")}</p>`
          : `<p class="meta"><strong>Unknown:</strong> ${esc(c.decision_records_note)}</p>`}
      </article>`;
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
    const year = Number($("earthYear").value), sector = $("bulkSector").value;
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
      `country ${esc(countryLine($("bulkCountry").value))}</p>` +
      `<p>Ledger records at/before this year: ${recs.length}/${R.records.length}` +
      (recs.length ? " — " + recs.map(r => esc(r.title)).join(" · ") : " — unknown") + `</p>` +
      `<p>Bulk files covering this sector (coverage years in section above): ${covering.length}` +
      (covering.length ? "" : " — unknown sector") + `</p>` +
      `<p class="meta">Direction arrows only from data: ${arrows.map(esc).join(" · ")}</p>` +
      `<p class="meta">Unknowns visible: deep decisions India + Pakistan only; ` +
      `most sector/country/year cells are unknown, never zero.</p>`;
  };
  ["earthYear","bulkSector","bulkCountry"]
    .forEach(id => $(id).addEventListener("input", renderEarth));
  renderEarth();
  const download = (name, text, type) => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([text], {type}));
    a.download = name; a.click(); URL.revokeObjectURL(a.href);
  };
  const sliceNoNc = () => bulkSlice().filter(e => e.bucket !== "quarantine_nc");
  $("dlReport").addEventListener("click", () => download(
    "world-ledger-report-slice.md",
    `# KP26 World Ledger report slice\nAuthor: KEYUR SHAILESHKUMAR PATEL\n` +
    `Scope ${$("bulkScope").value} sector ${$("bulkSector").value}\n\n` +
    sliceNoNc().map(e => `- ${e.source} (${e.bucket}): ${e.coverage}\n` +
      `  Licence: ${e.licence}\n  Gap: ${e.gap}\n  ${e.path} sha256=${e.sha256}`).join("\n") +
    `\n\nNC quarantine excluded. OSF HELD.\n`, "text/markdown"));
  $("dlData").addEventListener("click", () => download(
    "world-ledger-data-slice.json",
    JSON.stringify({author: "KEYUR SHAILESHKUMAR PATEL", nc_excluded: true,
      osf: BULK.osf, entries: sliceNoNc()}, null, 1), "application/json"));
}
