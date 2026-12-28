# KP26 World Ledger: module entry point.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
# Dual-licensed: AGPL-3.0-only or commercial (see LICENSE, COMMERCIAL.md).
"""Run as: PYTHONPATH=src python3 -m world_ledger --help"""
import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
