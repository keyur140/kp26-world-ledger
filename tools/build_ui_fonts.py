# SPDX-License-Identifier: AGPL-3.0-only
"""Build app/ui-fonts.css: embedded UI fonts for every script.

Author phone QA: some words showed tofu boxes. The app relied on
phone system fonts, which do not cover every script/symbol. This
tool subsets the Noto families (SIL Open Font License 1.1, see
docs/FONT_LICENCES.md) to each script block plus the UI symbols,
keeps OpenType layout features (Indic shaping / Arabic joining),
and emits base64 WOFF2 @font-face rules with unicode-range, so the
browser uses the embedded font exactly for those codepoints,
offline, on any phone/tablet/laptop.

Run: python3 tools/build_ui_fonts.py [--fonts-dir /usr/share/fonts/truetype/noto]
"""
import argparse
import base64
import io
import pathlib

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parents[1]

# family name -> (font file, unicode ranges, source dir key)
FACES = {
    "KP26 Devanagari": ("NotoSansDevanagari-Regular.ttf", "0900-097F", "noto"),
    "KP26 Bengali": ("NotoSansBengali-Regular.ttf", "0980-09FF", "noto"),
    "KP26 Gurmukhi": ("NotoSansGurmukhi-Regular.ttf", "0A00-0A7F", "noto"),
    "KP26 Gujarati": ("NotoSansGujarati-Regular.ttf", "0A80-0AFF", "noto"),
    "KP26 Oriya": ("NotoSansOriya-Regular.ttf", "0B00-0B7F", "noto"),
    "KP26 Tamil": ("NotoSansTamil-Regular.ttf", "0B80-0BFF", "noto"),
    "KP26 Telugu": ("NotoSansTelugu-Regular.ttf", "0C00-0C7F", "noto"),
    "KP26 Kannada": ("NotoSansKannada-Regular.ttf", "0C80-0CFF", "noto"),
    "KP26 Malayalam": ("NotoSansMalayalam-Regular.ttf", "0D00-0D7F", "noto"),
    "KP26 Sinhala": ("NotoSansSinhala-Regular.ttf", "0D80-0DFF", "noto"),
    "KP26 Arabic": ("NotoNaskhArabic-Regular.ttf",
                    "0600-06FF,0750-077F,FB50-FDFF,FE70-FEFF", "noto"),
    "KP26 Hebrew": ("NotoSansHebrew-Regular.ttf", "0590-05FF", "noto"),
    "KP26 Thai": ("NotoSansThai-Regular.ttf", "0E00-0E7F", "noto"),
    "KP26 Ethiopic": ("NotoSansEthiopic-Regular.ttf", "1200-137F", "noto"),
    # Latin Extended + Cyrillic + Greek (selector names, country names).
    "KP26 Latin": ("NotoSans-Regular.ttf",
                   "00A0-024F,02C6,02DC,0370-03FF,0400-04FF,1E00-1EFF,200C,200D,2013,2014,2018-201A,201C-201E,2021,2026,2039,203A,20AC,20B9,2122,00A7",
                   "noto"),
    # UI symbols: nav icons, check/star/arrows, compare, theme.
    "KP26 Symbols": ("NotoSansSymbols-Regular.ttf",
                     "2020,2022,2030,2190-2194,2197,21C4,221E,2248,2260,2264,2265,2302,2605,2713,2714", "noto"),
    "KP26 Symbols2": ("NotoSansSymbols2-Regular.ttf",
                      "25A0,25A4,25A6,25B2,25BC,25CE,25D0,2665", "noto"),
    "KP26 Math": ("NotoSansMath-Regular.ttf", "21C4", "noto"),
    # CJK selector names only (subset to the exact characters used).
    "KP26 CJK": ("NotoSansCJK-Regular.ttc", "4E2D,6587,65E5,672C,8A9E,"
                 "D55C,AD6D,C5B4", "opentype"),
}


def parse_ranges(spec):
    out = set()
    for part in spec.split(","):
        if "-" in part:
            lo, hi = part.split("-")
            out.update(range(int(lo, 16), int(hi, 16) + 1))
        else:
            out.add(int(part, 16))
    return out


USED_SOURCES = ["app/i18n-dict.js", "app/i18n.js", "app/app.js",
                "index.html", "app/data.js"]


def used_codepoints():
    chars = set()
    for rel in USED_SOURCES:
        chars.update((ROOT / rel).read_text(encoding="utf-8"))
    return {ord(c) for c in chars}


def build_one(path, ranges, used):
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["abvm", "abvs", "akhn", "blwf", "blws",
        "ccmp", "dist", "half", "haln", "init", "isol", "liga", "locl",
        "mark", "medi", "mkmk", "nukt", "pres", "psts", "rlig", "rphf",
        "vatu", "fina"]  # Indic shaping / Arabic joining, no extras
    opts.hinting = False
    opts.name_IDs = [1, 2, 4, 6]
    if str(path).endswith(".ttc"):
        opts.font_number = 0
    font = subset.load_font(str(path), opts)
    # Subset to every character the UI/data actually uses in this
    # script (full-block subsets with shaping closure are ~10x
    # larger); unicode-range stays the whole block so browser
    # fallback still reaches this face first for the script.
    wanted = parse_ranges(ranges) & used
    if "NotoSans-Regular" in str(path):
        wanted |= set(range(0x20, 0x7F))
    ss = subset.Subsetter(options=opts)
    ss.populate(unicodes=wanted)
    ss.subset(font)
    buf = io.BytesIO()
    font.save(buf)
    cmap = TTFont(io.BytesIO(buf.getvalue())).getBestCmap() or {}
    return buf.getvalue(), cmap


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fonts-dir",
                    default="/usr/share/fonts/truetype/noto")
    ap.add_argument("--opentype-dir",
                    default="/usr/share/fonts/opentype/noto")
    args = ap.parse_args()
    dirs = {"noto": pathlib.Path(args.fonts_dir),
            "opentype": pathlib.Path(args.opentype_dir)}
    lines = [
        "/* SPDX-License-Identifier: AGPL-3.0-only */",
        "/* Embedded UI fonts (generated by tools/build_ui_fonts.py):",
        "   Noto families, SIL Open Font License 1.1 (docs/FONT_LICENCES.md),",
        "   subset WOFF2 per script + UI symbols, unicode-range scoped,",
        "   so no word renders as tofu boxes on any device, offline. */",
    ]
    total = 0
    used = used_codepoints()
    for family, (fname, ranges, dkey) in FACES.items():
        data, cmap = build_one(dirs[dkey] / fname, ranges, used)
        total += len(data)
        print(family, len(data), "bytes", len(cmap), "codepoints")
        urange = ",".join(
            "U+" + (p if "-" not in p else p.replace("-", "-U+"))
            for p in ranges.split(","))
        lines.append(
            "@font-face{font-family:\"%s\";font-style:normal;"
            "font-weight:400;font-display:swap;"
            "src:url(data:font/woff2;base64,%s) format(\"woff2\");"
            "unicode-range:%s;}"
            % (family, base64.b64encode(data).decode("ascii"), urange))
    dest = ROOT / "app/ui-fonts.css"
    dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", dest, dest.stat().st_size, "chars, fonts", total)


if __name__ == "__main__":
    main()
