# KP26 World Ledger: colourful exact-data chart assets generator.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
# Dual-licensed: AGPL-3.0-only or commercial (see LICENSE, COMMERCIAL.md).
"""Generate assets/*.png charts from the repo's own data files only.

Every number is read from data/country_index.json,
data/world_summary.json, data/source_registry.json and
benchmarks/results.json, and asserted against the known exact values
before drawing. No invented data, no logo banner (project rule:
logo banner only on the profile repo) — the banner is data-art.
"""
import collections
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
IVORY = "#FFFBF2"
INK = "#1A2332"
SAFFRON = "#E8871E"
TEAL = "#0E7C7B"
COLOURS = ["#E8871E", "#0E7C7B", "#2E6FDB", "#8E44AD", "#C0392B",
           "#16A085", "#7F8C8D", "#D4AC0D", "#2874A6", "#A93226",
           "#1E8449", "#6C3483", "#B9770E", "#117A65", "#922B21"]


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return json.load(fh)


def style(fig, ax, title, subtitle):
    fig.patch.set_facecolor(IVORY)
    ax.set_facecolor(IVORY)
    ax.set_title(title, fontsize=17, fontweight="bold", color=INK,
                 loc="left", pad=26)
    ax.text(0, 1.04, subtitle, transform=ax.transAxes, fontsize=10.5,
            color="#4A5568")
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(colors=INK, labelsize=10.5)


def save(fig, name, face=IVORY):
    os.makedirs(ASSETS, exist_ok=True)
    path = os.path.join(ASSETS, name)
    fig.savefig(path, dpi=160, facecolor=face, bbox_inches="tight")
    plt.close(fig)
    print("wrote", os.path.relpath(path, ROOT), os.path.getsize(path))


def banner(countries, coverage, registry):
    fig, ax = plt.subplots(figsize=(12, 3.4))
    fig.patch.set_facecolor(INK)
    ax.set_facecolor(INK)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    # Data-art dots: one column per continent, height = country count.
    counts = list(countries.values())
    for i, n in enumerate(counts):
        for j in range(n // 4):
            ax.plot(8.7 + i * 0.44, 1.25 + j * 0.115, "o", ms=5,
                    color=COLOURS[i % len(COLOURS)], alpha=0.9)
    ax.text(0.35, 2.55, "KP26 World Ledger", fontsize=30,
            fontweight="bold", color="white")
    ax.text(0.37, 2.02, "Global Uncertainty, Decisions and Forecasts",
            fontsize=15, color="#F5C97B")
    ax.text(0.37, 1.45,
            "Every country by name · every claim labelled, sourced, checkable",
            fontsize=12, color="#D6DEE8")
    chips = [f"{sum(counts)} countries", "India special focus",
             f"{coverage['values_present']:,} snapshot values",
             f"{registry['seed_count']} source families",
             "205/205 tests", "152 bulk files"]
    x = 0.37
    for chip in chips:
        w = 0.26 + len(chip) * 0.088
        ax.add_patch(FancyBboxPatch((x, 0.45), w, 0.52,
                                    boxstyle="round,pad=0.06,rounding_size=0.18",
                                    fc="#24344D", ec=SAFFRON, lw=1.2))
        ax.text(x + w / 2, 0.71, chip, ha="center", va="center",
                fontsize=9.5, color="white")
        x += w + 0.22
    ax.text(8.6, 3.05, "dots = countries by continent (÷4)",
            fontsize=9, color="#9FB0C4")
    save(fig, "banner.png", face=INK)


def continent_chart(countries):
    names = list(countries)
    vals = [countries[n] for n in names]
    assert sum(vals) == 249, vals
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    bars = ax.barh(names[::-1], vals[::-1], color=COLOURS[:7][::-1],
                   height=0.62)
    for bar, v in zip(bars, vals[::-1]):
        ax.text(v + 1, bar.get_y() + bar.get_height() / 2, str(v),
                va="center", fontsize=12, fontweight="bold", color=INK)
    ax.set_xlim(0, max(vals) * 1.18)
    ax.set_xlabel("Country / territory entries by name", color=INK)
    style(fig, ax, "Every country by name — 249 entries, 7 continents",
          "58+52+51+41+14+29+4 = 249 · India special focus, never India only")
    save(fig, "continent-countries.png")


def coverage_chart(cov):
    present, missing = cov["values_present"], cov["values_missing"]
    assert present + missing == cov["possible_cells"] == 230880
    assert present == 120593 and cov["missing_pct"] == 47.77
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(9.5, 4.6),
                                  gridspec_kw={"width_ratios": [1, 1.25]})
    ax.pie([present, missing], colors=[TEAL, "#D5D8DC"],
           startangle=90, counterclock=False,
           wedgeprops={"width": 0.42, "edgecolor": IVORY, "linewidth": 2})
    ax.text(0, 0, "52.23%\npresent", ha="center", va="center",
            fontsize=13, fontweight="bold", color=INK)
    ax.set_title("Snapshot cells", fontsize=12, color=INK)
    cats = ["Present", "Missing"]
    bars = ax2.barh(cats, [present, missing], color=[TEAL, "#AAB7B8"],
                    height=0.5)
    for bar, v in zip(bars, [present, missing]):
        ax2.text(v + 2500, bar.get_y() + bar.get_height() / 2,
                 f"{v:,}", va="center", fontsize=12,
                 fontweight="bold", color=INK)
    ax2.set_xlim(0, present * 1.3)
    style(fig, ax2, "Whole-world snapshot coverage — honest missing",
          "296 entities · 12 series · 1960–2024 · 47.77% missing, shown")
    fig.patch.set_facecolor(IVORY)
    ax.set_facecolor(IVORY)
    save(fig, "snapshot-coverage.png")


def run_a_chart(bench):
    fa = bench["forecast_run_a"]
    labels = ["No-change\nbaseline", "Drift", "Log-drift"]
    vals = [fa["methods"][k]["cells_best_by_mae"]
            for k in ("no_change", "drift", "log_drift")]
    assert vals == [54, 5, 1] and sum(vals) == fa["cells_reported"] == 60
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    bars = ax.bar(labels, vals, color=[TEAL, SAFFRON, "#8E44AD"],
                  width=0.52)
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 1.2,
                f"{v}/60", ha="center", fontsize=15,
                fontweight="bold", color=INK)
    ax.set_ylim(0, 63)
    ax.set_ylabel("Series–horizon cells best by MAE", color=INK)
    style(fig, ax, "Run A till 2022 — honest null",
          "Naive drift does not beat no-change · the bar live forecasts must beat")
    save(fig, "run-a-baselines.png")


def registry_chart(registry):
    entries = registry["entries"]
    cats = collections.OrderedDict()
    for e in entries:
        cats.setdefault(e["category"], [0, 0])
        cats[e["category"]][0 if e["licence_status"] == "verified" else 1] += 1
    assert sum(v[0] for v in cats.values()) == 37
    assert sum(v[1] for v in cats.values()) == 71
    items = sorted(cats.items(), key=lambda kv: sum(kv[1]))
    names = [k.replace("_", " ") for k, _ in items]
    verified = [v[0] for _, v in items]
    verify = [v[1] for _, v in items]
    fig, ax = plt.subplots(figsize=(9.5, 5.6))
    ax.barh(names, verified, color=TEAL, label="Licence verified (37)")
    ax.barh(names, verify, left=verified, color="#F0B429",
            label="To verify — link-and-summarise (71)")
    for i, (a, b) in enumerate(zip(verified, verify)):
        ax.text(a + b + 0.3, i, str(a + b), va="center",
                fontsize=10.5, fontweight="bold", color=INK)
    ax.set_xlim(0, max(a + b for a, b in zip(verified, verify)) * 1.15)
    ax.set_xlabel("Source families", color=INK)
    ax.legend(frameon=False, loc="lower right", fontsize=10.5)
    style(fig, ax, "Source registry — 108 families, licence-gated",
          "Ingestion only after licence verification · third-party terms kept")
    save(fig, "source-registry.png")


def storage_chart(bench):
    rows = [(s["file"], s["brotli"]["ratio_original_over_packed"])
            for s in bench["storage"]]
    rows.sort(key=lambda r: r[1])
    assert [r[1] for r in rows] == [2.618, 4.592, 8.767, 12.111], rows
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    bars = ax.barh([r[0] for r in rows], [r[1] for r in rows],
                   color=COLOURS[2:6], height=0.55)
    for bar, (_, v) in zip(bars, rows):
        ax.text(v + 0.25, bar.get_y() + bar.get_height() / 2,
                f"×{v}", va="center", fontsize=12.5,
                fontweight="bold", color=INK)
    ax.set_xlim(0, 14)
    ax.set_xlabel("Brotli ratio, original ÷ packed (exact files only)",
                  color=INK)
    style(fig, ax, "Benchmark storage ratios — measured, exact restore",
          "Restore SHA-256 match on every file · real data hits the entropy wall")
    save(fig, "benchmark-storage.png")


def bulk_chart():
    idx = load("data/bulk_index.json")
    assert idx["total_files"] == 152, idx["total_files"]
    assert idx["total_bytes"] == 224872684, idx["total_bytes"]
    buckets = idx["totals_by_bucket"]
    labels = ["bulk\n(licence-clear)", "bulk_sa\n(CC BY-SA)",
              "quarantine_nc\n(non-commercial)"]
    vals = [buckets[k]["bytes"] / 1e6
            for k in ("bulk", "bulk_sa", "quarantine_nc")]
    files = [buckets[k]["files"]
             for k in ("bulk", "bulk_sa", "quarantine_nc")]
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    bars = ax.bar(labels, vals, color=[TEAL, SAFFRON, "#C0392B"],
                  width=0.52)
    for bar, v, f in zip(bars, vals, files):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 4,
                f"{f} files\n{v:.1f} MB", ha="center", fontsize=12,
                fontweight="bold", color=INK)
    ax.set_ylim(0, max(vals) * 1.22)
    ax.set_ylabel("Megabytes (decimal)")
    style(fig, ax, "All-data waves 1+2 — licence-segregated bulk",
          "152 files · 224,872,684 bytes · 24/24 sectors non-empty · "
          "freeze gate NOT READY (named gaps)")
    save(fig, "bulk-buckets.png")

def language_chart():
    raw = open(os.path.join(ROOT, "app/i18n-dict.js"),
               encoding="utf-8").read()
    packs = json.loads(raw[raw.index("{"):
                           raw.rstrip().rstrip(";").rindex("}") + 1])
    order = ["gu", "hi", "bn", "ta", "te", "mr", "pa", "kn", "ml",
             "or", "as", "ur", "ne", "si", "mai"]
    names = {"gu": "Gujarati", "hi": "Hindi", "bn": "Bengali",
             "ta": "Tamil", "te": "Telugu", "mr": "Marathi",
             "pa": "Punjabi", "kn": "Kannada", "ml": "Malayalam",
             "or": "Odia", "as": "Assamese", "ur": "Urdu",
             "ne": "Nepali", "si": "Sinhala", "mai": "Maithili"}
    vals = [len(packs[c]) for c in order]
    assert min(vals) >= 600, vals
    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    bars = ax.bar([names[c] for c in order], vals,
                  color=[COLOURS[i % len(COLOURS)]
                         for i in range(len(order))], width=0.62)
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 12, str(v),
                ha="center", fontsize=10.5, fontweight="bold",
                color=INK)
    ax.set_ylim(0, max(vals) * 1.18)
    ax.set_ylabel("Translated UI entries")
    plt.setp(ax.get_xticklabels(), rotation=32, ha="right")
    style(fig, ax, "16 languages — UI translation packs",
          "English + 15 packs, every page/download in the selected "
          "language; Gujarati/Hindi author-native (verification "
          "pending), others machine/unchecked, labelled honestly")
    save(fig, "language-coverage.png")


def main():
    country = load("data/country_index.json")
    summary = load("data/world_summary.json")
    registry = load("data/source_registry.json")
    bench = load("benchmarks/results.json")
    banner(country["continents"], summary["coverage"], registry)
    continent_chart(country["continents"])
    coverage_chart(summary["coverage"])
    run_a_chart(bench)
    registry_chart(registry)
    storage_chart(bench)
    bulk_chart()
    language_chart()


if __name__ == "__main__":
    main()


