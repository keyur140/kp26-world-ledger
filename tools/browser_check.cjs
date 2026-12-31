// SPDX-License-Identifier: AGPL-3.0-only
// KP26 World Ledger: the app tried in a real browser, like a reader does.
// The other tests read the app's text; this one opens it. Every check here
// stands for a fault that once reached readers (CHANGELOG, 2026-12-31).
//
//   npm install --no-save playwright-core
//   node tools/browser_check.cjs            all checks, Chrome installed
//   CHROME=/path/to/chrome node tools/browser_check.cjs
//   node tools/browser_check.cjs offline    one part: pages, countries, words or offline
"use strict";
const http = require("http"), fs = require("fs"), path = require("path");
let chromium;
try { ({chromium} = require("playwright-core")); } catch (e) { ({chromium} = require("playwright")); }
const ROOT = path.resolve(__dirname, "..");
const TYPES = {".html": "text/html", ".js": "text/javascript", ".css": "text/css",
  ".json": "application/json", ".webmanifest": "application/manifest+json", ".png": "image/png"};
const server = http.createServer((req, res) => {
  const name = decodeURIComponent(new URL(req.url, "http://x").pathname);
  const file = path.join(ROOT, name.endsWith("/") ? name + "index.html" : name);
  if (!file.startsWith(ROOT + path.sep) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) {
    res.writeHead(404); res.end(); return; }
  res.writeHead(200, {"content-type": TYPES[path.extname(file)] || "application/octet-stream"});
  fs.createReadStream(file).pipe(res);
});
const part = process.argv[2] || "all", runs = name => part === "all" || part === name;
let failed = 0;
const check = (name, ok, seen) => { if (!ok) failed++;
  console.log(`${ok ? "ok  " : "FAIL"} ${name}${ok ? "" : " - seen: " + JSON.stringify(seen)}`); };

(async () => {
  await new Promise(r => server.listen(0, "127.0.0.1", r));
  const base = `http://127.0.0.1:${server.address().port}/`;
  const browser = await chromium.launch(process.env.CHROME ? {executablePath: process.env.CHROME}
    : process.env.CI ? {channel: "chrome"} : {});
  const open = async (width, serviceWorkers) => {
    const context = await browser.newContext({viewport: {width, height: width < 700 ? 844 : 900}, serviceWorkers});
    const page = await context.newPage(); page.errors = [];
    page.on("pageerror", e => page.errors.push(e.message));
    await page.goto(base); await page.waitForSelector("#langSel");
    page.to = async h => { await page.evaluate(x => { location.hash = x; }, h); await page.waitForTimeout(60); };
    page.ready = () => page.waitForFunction(() => {
      const s = document.querySelector("#shardStatus"); return s && !/^Loading/.test(s.textContent); });
    return {context, page};
  };

  // 1. Pages: no script error, nothing wider than the screen.
  if (runs("pages")) for (const width of [360, 1280]) {
    const {context, page} = await open(width, "block");
    for (const h of ["home", "earth", "countries", "sectors", "decisions", "forecast", "ask",
      "download", "compare", "about", "country/IN", "country/US", "continent/Europe", "sector/health"]) {
      await page.to("#/" + h);
      if (h.startsWith("country/")) await page.ready();
      const s = await page.evaluate(() => ({over: document.documentElement.scrollWidth - innerWidth,
        bad: (document.querySelector("main").innerText.match(/undefined|\bNaN\b|\[object/g) || [])}));
      check(`${width}px ${h}: fits, no broken text`, s.over <= 0 && !s.bad.length, s);
    }
    if (width === 360) {
      const cut = await page.evaluate(() => [...document.querySelectorAll(".bottom-nav a")]
        .filter(a => a.scrollWidth > a.clientWidth + 1).map(a => a.textContent));
      check("bottom bar: every page name is whole", !cut.length, cut);
    }
    await page.to("#/country/%E0%A4%A");
    check(`${width}px broken address is answered`, /Unknown country/.test(await page.textContent("#detailH")), page.errors);
    check(`${width}px no script error`, !page.errors.length, page.errors);
    await context.close();
  }

  if (runs("countries")) {
  const {context, page} = await open(1280, "block");
  // A shared link to a country, opened directly.
  await page.goto("about:blank"); await page.goto(base + "#/country/DE"); await page.ready();
  check("a direct link to a country shows its data", await page.locator("#shardOut tbody tr").count() > 0,
    await page.textContent("#shardStatus"));
  // The monthly run: its newest project and its newest values are shown.
  const more = JSON.parse(fs.readFileSync(path.join(ROOT, "app/monthly/additions.json")));
  const [cc, rows] = Object.entries(more.projects).sort((a, b) =>
    b[1][0].boardapprovaldate.localeCompare(a[1][0].boardapprovaldate))[0] || [];
  if (cc) {
    await page.to("#/country/" + cc); await page.ready();
    await page.selectOption("#shardDataset", "wb"); await page.fill("#shardSearch", rows[0].id);
    const row = await page.textContent("#shardOut");
    check(`newest World Bank project (${rows[0].id}, ${cc}) is on its country page`,
      row.includes(rows[0].project_name) && row.includes(rows[0].boardapprovaldate), row.slice(0, 200));
  }
  await page.to("#/country/IN"); await page.ready();
  const shown = await page.evaluate(() => {
    const v = KP26_DATA.monthly.latest.IN["NY.GDP.PCAP.CD"];
    return {year: v.year, text: document.querySelector("#detailOut .detail-grid").textContent}; });
  check("a country page shows the newest value of the monthly run", shown.text.includes(`(${shown.year})`) &&
    shown.year >= Number(more.month.slice(0, 4)) - 2, shown.text.slice(0, 200));
  // 2. Every country opens on data whenever any data is inside.
  const codes = JSON.parse(fs.readFileSync(path.join(ROOT, "app/shards/index.json"))).countries.map(c => c.code_alpha2);
  const empty = [];
  for (const code of codes) {
    await page.to("#/country/" + code);
    await page.waitForFunction(c => (document.querySelector("#shardExplorer code") || {}).textContent === `app/shards/${c}.json` &&
      !/^Loading/.test(document.querySelector("#shardStatus").textContent), code);
    const s = await page.evaluate(() => ({rows: document.querySelectorAll("#shardOut tbody tr").length,
      any: [...document.querySelectorAll("#shardDataset option")].some(o => !/none inside/.test(o.textContent))}));
    if (s.any && !s.rows) empty.push(code);
  }
  check(`all ${codes.length} countries open on rows when rows are inside`, codes.length === 249 && !empty.length, empty);
  await context.close(); }

  if (runs("words")) {
  const {context, page} = await open(1280, "block");
  // 3. Ask names the right country, and only that one.
  await page.to("#/ask");
  const ask = async q => { await page.fill("#askInput", q); await page.click("#askBtn");
    return page.evaluate(() => [...document.querySelectorAll("#askOut h4")].map(h => (h.textContent.match(/\((..)\)$/) || [])[1] || h.textContent)); };
  for (const [q, want] of [["How is India doing?", "IN"], ["UK population", "GB"], ["US decisions", "US"],
    ["South Korea", "KR"], ["Ivory Coast", "CI"], ["Republic of the Congo", "CG"], ["Public debt in Italy", "IT"],
    ["Somalia", "SO"], ["Romania forecast", "RO"], ["South Sudan", "SS"], ["Guinea-Bissau", "GW"], ["New Zealand", "NZ"],
    ["What is unknown about Kenya?", "KE"], ["pakstan", "PK"], ["भारत के निर्णय क्या हैं?", "IN"], ["tell us about Japan", "JP"]]) {
    const got = (await ask(q)).filter(x => /^[A-Z]{2}$/.test(x));
    check(`Ask "${q}" answers ${want}`, got.length === 1 && got[0] === want, got);
  }
  check('Ask "Atlantis" stays unknown', /^Unknown/.test((await ask("Atlantis"))[0]), await ask("Atlantis"));
  check('Ask "Who made this?" names the author', /KEYUR/.test(await page.textContent("#askOut").then(async () => {
    await ask("Who made this?"); return page.textContent("#askOut"); })), "");

  // 4. Search knows short names, accents and measures.
  for (const [q, want] of [["uk", "(GB)"], ["usa", "(US)"], ["cote", "(CI)"], ["korea", "(KR)"],
    ["gdp", "Measure: GDP"], ["health", "Sector: health"], ["indus", "Record:"]]) {
    await page.fill("#globalSearch", q);
    const t = await page.textContent("#searchOut");
    check(`Search "${q}" finds ${want}`, t.includes(want), t.slice(0, 160));
  }
  check("no script error", !page.errors.length, page.errors);
  await context.close(); }

  // 5. First visit, one country opened, then no network.
  if (runs("offline")) {
  const off = await open(390, "allow");
  await off.page.evaluate(() => caches.open("kp26-shrink-test")); // a neighbour on the same origin
  await off.page.to("#/country/IN"); await off.page.ready();
  await off.page.evaluate(() => navigator.serviceWorker.ready);
  await off.page.waitForFunction(async () => (await caches.match("app/shards/IN.json")) && navigator.serviceWorker.controller, null, {timeout: 15000}).catch(() => {});
  check("first visit does not speak of an update", !/Update/.test(await off.page.textContent("#installStatus")), await off.page.textContent("#installStatus"));
  await new Promise(r => { server.close(r); server.closeAllConnections(); });
  await off.context.setOffline(true); await off.page.reload();
  await off.page.ready().catch(() => {});
  const s = await off.page.textContent("#shardStatus").catch(() => "no page");
  check("an opened country opens again offline", /^India: \d+/.test(s), s);
  check("other KP26 apps keep their offline copy", await off.page.evaluate(() => caches.has("kp26-shrink-test")), "deleted"); }
  await browser.close();
  console.log(failed ? `${failed} check(s) FAILED` : "all browser checks passed");
  process.exit(failed ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
