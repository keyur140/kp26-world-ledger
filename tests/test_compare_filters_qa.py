# SPDX-License-Identifier: AGPL-3.0-only
"""Unlimited compare + every-page filters + full QA sweep (2026-12-29)."""
import json, pathlib, re, subprocess, tempfile, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
APP = (ROOT / "app/app.js").read_text(encoding="utf-8")
HTML = (ROOT / "index.html").read_text(encoding="utf-8")
CSS = (ROOT / "app/styles.css").read_text(encoding="utf-8")

class TestUnlimitedCompare(unittest.TestCase):
    def test_no_cap_anywhere(self):
        self.assertNotIn("slice(-3)", APP)
        self.assertNotIn("1–3 countries", HTML)
        self.assertNotIn("max 3", APP.lower())
        for fn in ["kp26CompareAdd", "kp26CompareAddContinent",
                   "kp26CompareAddAllContinent", "kp26CompareAddAllCountries",
                   "kp26CompareRemove", "kp26CompareClear",
                   "kp26CompareDownload", "kp26CompareShare", "kp26Median"]:
            self.assertIn(f"function {fn}", APP, fn)
        self.assertIn("compare-scroll", CSS)
        self.assertIn("overflow:auto", CSS)

    def test_compare_logic_executes_unlimited(self):
        seg = APP[APP.index("// ---- Unlimited compare"):APP.index("// ---- Quick filters")]
        harness = """
global.window = {};
""" + (ROOT / "app/data.js").read_text(encoding="utf-8") + """
const D = window.KP26_DATA;
const esc = s => String(s).replaceAll("&","&amp;").replaceAll("<","&lt;");
let store = {}; const kp26Store = {get:(k,d)=>store[k]??d, set:(k,v)=>{store[k]=v;}};
const kp26Round = v => String(Math.round(Number(v)*100)/100);
const kp26IndicatorLabel = c => c;
const kp26Brand = (t,b) => "# "+t+"\\nKP26 Research Lab\\n"+b;
let downloaded = null; const kp26Download = (n,t)=>{downloaded={n,t};};
const kp26ChooseDownload = (base,t,b,rows)=>{downloaded={n:base,t:"# "+t+"\\nKP26 Research Lab\\n"+b,rows};};
const kp26Share = () => {};
const renderSelection = () => {};
let trayHtml = "";
let pageHtml = ""; global.location = {hash: ""};
const $ = id => id === "compareTray" ? {set innerHTML(v){trayHtml=v;}, get innerHTML(){return trayHtml;}, hidden:false, classList:{add(){},remove(){}}}
  : id === "comparePage" ? {set innerHTML(v){pageHtml=v;}, get innerHTML(){return pageHtml;}} : null;
""" + seg + """
const codes = D.country_index.countries.slice(0,10).map(c=>c.code_alpha2);
codes.forEach(kp26CompareAdd);
["Asia","Europe","Africa"].forEach(kp26CompareAddContinent);
let items = kp26CompareItems();
if (items.length !== 13) throw new Error("13 expected, got "+items.length);
kp26CompareAddAllContinent("Oceania");
items = kp26CompareItems();
const oceania = D.country_index.countries.filter(c=>c.continent_primary==="Oceania").length;
if (items.filter(i=>i.type==="country").length < oceania) throw new Error("select-all-continent failed");
kp26CompareAddAllCountries();
items = kp26CompareItems();
const countries = items.filter(i=>i.type==="country").length;
if (countries !== D.country_index.countries.length) throw new Error("all countries "+countries);
kp26CompareToggle(true);
if (location.hash !== "#/compare") throw new Error("toggle must open compare page");
if (!pageHtml.includes("Selected: "+items.length)) throw new Error("count not rendered on page");
if (!pageHtml.includes("compare-table")) throw new Error("table missing on page");
if (trayHtml.includes("compare-table") || trayHtml.includes("<select")) throw new Error("tray must stay a pill, no overlay dump");
kp26CompareDownload();
if (!downloaded || !downloaded.t.includes("KP26 Research Lab")) throw new Error("branded download missing");
if (!downloaded.t.includes("median")) throw new Error("continent median missing");
if (!downloaded.t.includes("unknown")) throw new Error("unknown label missing");
kp26CompareRemove("continent","Asia");
if (kp26CompareItems().some(i=>i.id==="Asia")) throw new Error("remove failed");
kp26CompareClear();
if (kp26CompareItems().length !== 0) throw new Error("clear failed");
// old tray format migrates
store["kp26-compare"] = ["IN","PK","GB","FR"];
if (kp26CompareItems().length !== 4) throw new Error("migration failed");
console.log("COMPARE-OK countries="+countries+" total="+items.length);
"""
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as fh:
            fh.write(harness); path = fh.name
        out = subprocess.run(["node", path], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("COMPARE-OK", out.stdout)

class TestFiltersEveryPage(unittest.TestCase):
    def test_filter_bar_all_pages_fields(self):
        for page in ["home","earth","countries","sectors","decisions",
                     "forecast","ask","download","about","detail"]:
            self.assertIn(f'"{page}"', APP.split("KP26_FILTER_PAGES")[1][:200], page)
        for field in ['name="q"', 'name="continent"', 'name="sector"',
                      'name="year"', 'name="known"', 'name="tier"',
                      'name="source"', 'name="licence"', 'name="fresh"',
                      'name="sort"', "data-filter-clear", "filter-count",
                      "filter-chips", "Clear all filters", "Showing"]:
            self.assertIn(field, APP, field)
        for sort in ['"az"', '"date"', '"value"']:
            self.assertIn(sort, APP)

    def test_i18n_labels_16(self):
        s = (ROOT / "app/i18n-dict.js").read_text(encoding="utf-8")
        d = json.loads(s[s.index("window.KP26_DICT=") + len("window.KP26_DICT="):-2])
        self.assertEqual(len(d), 15)  # + English = 16
        for code, pack in d.items():
            for key in ["compare","add","remove","clear","select","all",
                        "continent","countries","download","share","median",
                        "sort","quick","find","filter","showing","known",
                        "unknown","tier","source","licence","fresh","year"]:
                self.assertIn(key, pack, (code, key))

class TestQaSweepAllPages(unittest.TestCase):
    def test_pages_sections_nonempty(self):
        pages = re.findall(r'data-page="([a-z]+)"', HTML)
        for page in ["home","earth","countries","sectors","decisions",
                     "forecast","ask","download","about","detail"]:
            self.assertIn(page, pages, page)
        for h in re.findall(r"<h2[^>]*>(.*?)</h2>", HTML, re.S):
            self.assertTrue(re.sub(r"<[^>]+>", "", h).strip(), "empty h2")

    def test_every_js_id_ref_exists(self):
        html_ids = set(re.findall(r'id="([^"]+)"', HTML))
        dynamic = {"cmpCountry", "cmpContinent",  # created by compare tray
                   "shardExplorer", "shardDataset", "shardSearch", "shardYear",
                   "shardStatus", "shardOut", "shardPrev", "shardNext",
                   "shardPage", "continentShard"}  # created by shard explorer
        refs = set(re.findall(r'\$\("([A-Za-z0-9_]+)"\)', APP))
        missing = refs - html_ids - dynamic
        self.assertEqual(missing, set(), f"broken bindings: {missing}")

    def test_data_binding_counts(self):
        s = (ROOT / "app/data.js").read_text(encoding="utf-8")
        data = json.loads(s[s.index("window.KP26_DATA = ") + len("window.KP26_DATA = "):].rstrip().rstrip(";"))
        self.assertEqual(len(data["country_index"]["countries"]), 249)
        self.assertEqual(len(data["country_index"]["continents"]), 7)
        self.assertEqual(len(data["forecast_report"]["countries"]), 249)
        self.assertGreater(len(data["bulk_summary"]["entries"]), 100)
        names = [c["name"] for c in data["country_index"]["countries"]]
        self.assertTrue(all(names), "empty country name")

    def test_no_dead_onclick(self):
        for fn in re.findall(r'onclick="([A-Za-z0-9_]+)\(', HTML + APP):
            self.assertIn(f"function {fn}", APP, fn)

if __name__ == "__main__":
    unittest.main()
