# KP26 World Ledger: checkable world-decision ledger package.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
# Dual-licensed: AGPL-3.0-only or commercial (see LICENSE, COMMERCIAL.md).
"""KP26 World Ledger package (local, private, unreleased).

Wraps the existing tools/ pipeline and adds chunk storage, exact
pack/restore, retrieval, forecast scoring and protocol-seal checks.
A hash seal proves files did not change after sealing; it does not
prove the contents are true.
"""

__version__ = "0.1.0"
__author__ = "KEYUR SHAILESHKUMAR PATEL"

__all__ = ["__version__", "__author__"]
