# KP26 World Ledger: one list with the SHA-256 of every file of the repository.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
"""  python3 tools/sums.py            write SHA256SUMS (last step before a commit)
  python3 tools/sums.py --check    compare the repository with SHA256SUMS

The list covers every file git knows, itself excepted. The 152 bulk files are
not in the repository: data/bulk_index.json lists their hashes. The check
fails when a file differs, is gone, or is missing from the list.
"""
import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def current():
    names = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT, check=True, capture_output=True).stdout.decode().split("\0")
    return {n: hashlib.sha256((ROOT / n).read_bytes()).hexdigest()
            for n in sorted(set(names)) if n and n != "SHA256SUMS" and (ROOT / n).is_file()}


def listed():
    return {line[66:]: line[:64] for line in
            (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines() if line}


def problems():
    have, want = current(), listed()
    return ([f"not in SHA256SUMS: {n}" for n in have if n not in want]
            + [f"listed but gone: {n}" for n in want if n not in have]
            + [f"different: {n}" for n in have if n in want and have[n] != want[n]])


def main():
    if "--check" in sys.argv[1:]:
        found = problems()
        print("\n".join(found) or f"SHA256SUMS fits all {len(listed())} files")
        return 1 if found else 0
    files = current()
    (ROOT / "SHA256SUMS").write_text(
        "".join(f"{h}  {n}\n" for n, h in files.items()), encoding="utf-8")
    print(f"SHA256SUMS written: {len(files)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
