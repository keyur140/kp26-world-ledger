# KP26 World Ledger: turn docs/wiki/ into the pages of the GitHub wiki.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
"""python3 tools/wiki_pages.py OUTDIR

docs/wiki/ is the only place where the wiki is edited. In the repository a
link reads "Home.md" or "../COUNTRIES.md"; in the wiki the first must be the
page "Home" and the second an address in the repository. Nothing else
changes. A link to a file that does not exist stops the copy.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WIKI = ROOT / "docs" / "wiki"
BLOB = "https://github.com/keyur140/kp26-world-ledger/blob/main/"


def convert(text):
    def link(m):
        target = m.group(1)
        if re.match(r"[a-z]+:|#", target):
            return m.group(0)
        path = (WIKI / target).resolve()
        if not path.exists():
            raise SystemExit(f"docs/wiki links to a missing file: {target}")
        if path.parent == WIKI:
            return f"]({path.stem})"
        return f"]({BLOB}{path.relative_to(ROOT).as_posix()})"
    return re.sub(r"\]\(([^)]+)\)", link, text)


def pages():
    return {p.name: convert(p.read_text(encoding="utf-8"))
            for p in sorted(WIKI.glob("*.md"))}


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name, text in pages().items():
        (out / name).write_text(text, encoding="utf-8")
    print(f"{len(pages())} wiki pages written")
