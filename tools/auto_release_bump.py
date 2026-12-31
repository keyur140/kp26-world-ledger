# KP26 World Ledger: six-month auto patch-release bump.
# Author: KEYUR SHAILESHKUMAR PATEL
# SPDX-License-Identifier: AGPL-3.0-only
"""Bump patch version everywhere current, seal, renew SHA256SUMS.

Run only by .github/workflows/auto-release.yml (1 Jan / 1 Jul,
author-approved 2026-12-29) or by hand with the author's yes for
that exact version. Historical/dated records are never rewritten:
only current-version lines change, and the previous Zenodo DOI
stays labelled with its own version. Prints the new version.
"""
import datetime
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def write(rel, text):
    (ROOT / rel).write_text(text, encoding="utf-8")


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def main():
    today = datetime.date.today()
    pyproject = read("pyproject.toml")
    m = re.search(r'^version = "(\d+)\.(\d+)\.(\d+)"', pyproject, re.M)
    if not m:
        sys.exit("version not found in pyproject.toml")
    old = ".".join(m.groups())
    new = f"{m.group(1)}.{m.group(2)}.{int(m.group(3)) + 1}"

    # Package + citation version (exact lines only).
    write("pyproject.toml", pyproject.replace(
        f'version = "{old}"', f'version = "{new}"', 1))
    init = read("src/world_ledger/__init__.py")
    write("src/world_ledger/__init__.py", init.replace(
        f'__version__ = "{old}"', f'__version__ = "{new}"', 1))
    citation = read("CITATION.cff")
    write("CITATION.cff", re.sub(rf"^version: {re.escape(old)}$",
                                 f"version: {new}", citation,
                                 count=1, flags=re.M))

    # Current-version display lines only (badge, status row, PWA).
    readme = read("README.md")
    readme = readme.replace(f"status-public_v{old}-",
                            f"status-public_v{new}-", 1)
    readme = re.sub(rf"\*\*v{re.escape(old)} latest released\*\* \(\d{{4}}-\d\d-\d\d\)",
                    f"**v{new} latest released** ({today.isoformat()})",
                    readme, count=1)
    readme = re.sub(rf"> latest release v{re.escape(old)} \(\d{{4}}-\d\d-\d\d\)",
                    f"> latest release v{new} ({today.isoformat()})",
                    readme, count=1)
    readme = readme.replace(f"**v{old} snapshot release**",
                            f"**v{new} snapshot release**", 1)
    write("README.md", readme)
    for rel in ("index.html", "app/app.js"):
        write(rel, read(rel).replace(f"v{old}", f"v{new}"))

    # Changelog: prepend a dated entry; history untouched.
    changelog = read("CHANGELOG.md")
    entry = (f"## {new} - {today.isoformat()}\n\n"
             f"- Six-month auto snapshot release v{new} "
             f"({today.isoformat()}): patch bump by the "
             f"auto-release workflow (author-approved 2026-12-29), "
             f"tests gate green before release; GitHub release, "
             f"PyPI publish and Zenodo archive follow from the tag. "
             f"Previous Zenodo DOI stays labelled v{old} until the "
             f"new archive DOI is connected.\n\n")
    marker = "## " + old + " - "
    if marker not in changelog:
        sys.exit("changelog marker for current version not found")
    # What stood under "Unreleased" is released now: it moves into the
    # new section, and "Unreleased" starts empty.
    open_title = "## Unreleased\n"
    if open_title in changelog.split(marker, 1)[0]:
        head, waiting = changelog.split(marker, 1)[0].split(open_title, 1)
        changelog = (head + open_title + "\n" + entry + waiting.strip("\n")
                     + ("\n\n" if waiting.strip() else "")
                     + marker + changelog.split(marker, 1)[1])
    else:
        changelog = changelog.replace(marker, entry + marker, 1)
    write("CHANGELOG.md", changelog)

    # Service-worker cache bump so the PWA picks up new wording.
    sw = read("sw.js")
    sw = re.sub(r"(kp26-world-ledger-\d{4}-\d{2}-v)(\d+)",
                lambda m: m.group(1) + str(int(m.group(2)) + 1),
                sw, count=1)
    write("sw.js", sw)

    # Regenerate storage measurement + app data (index/app changed).
    for tool in ("tools/measure_storage.py", "tools/build_app_data.py"):
        subprocess.run([sys.executable, tool], cwd=ROOT, check=True,
                       capture_output=True, text=True)

    # New chained seal over the same canonical file set as the
    # latest existing seal (snapshots/LATEST pointer).
    latest_name = read("snapshots/LATEST").strip()
    prev = json.loads(read(f"snapshots/{latest_name}/MANIFEST.json"))
    month = f"{today:%Y-%m}-auto-release-v{new}"
    manifest = dict(prev)
    manifest["month"] = month
    manifest["files"] = {rel: sha(rel) for rel in prev["files"]}
    manifest["previous_manifest_sha256"] = prev["manifest_sha256"]
    body = {k: v for k, v in manifest.items() if k != "manifest_sha256"}
    manifest["manifest_sha256"] = hashlib.sha256(
        json.dumps(body, sort_keys=True).encode()).hexdigest()
    seal_dir = ROOT / "snapshots" / month
    seal_dir.mkdir(parents=True, exist_ok=True)
    (seal_dir / "MANIFEST.json").write_text(
        json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    write("snapshots/LATEST", month + "\n")

    # SHA256SUMS last: every tracked file except itself.
    subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
    tracked = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, check=True,
        capture_output=True, text=True).stdout.splitlines()
    lines = [f"{sha(rel)}  {rel}" for rel in sorted(tracked)
             if rel != "SHA256SUMS"]
    write("SHA256SUMS", "\n".join(lines) + "\n")
    subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
    print(new)
    return 0


if __name__ == "__main__":
    sys.exit(main())
