# SPDX-License-Identifier: AGPL-3.0-only
"""The monthly data run: its rules without the network, and the month that is
in the repository, restored and rebuilt."""
import json
import pathlib
import sys
import unittest
from datetime import datetime, timezone
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
try:
    import brotli  # noqa: F401
except ImportError:
    brotli = None
import monthly_run as run  # noqa: E402


class Rules(unittest.TestCase):
    def test_missed_months_are_named_and_the_present_one_is_not(self):
        with mock.patch.object(run, "done_months", lambda: ["2027-01", "2027-03"]):
            self.assertEqual(run.missed_months("2027-04"), ["2027-02"])
        with mock.patch.object(run, "done_months", lambda: ["2026-12"]):
            self.assertEqual(run.missed_months("2027-01"), [])
        self.assertEqual(run.months_between("2027-11", "2028-02"),
                         ["2027-11", "2027-12", "2028-01", "2028-02"])

    def test_compare_finds_new_revised_and_withdrawn_values(self):
        # 2022: one number written in two ways is not a revision
        now = {"X": {"IN": {"2022": 38856661687911300, "2023": 1, "2024": 5,
                            "2025": 3}}}
        before = {"X": {"IN": {"1990": 9, "2022": 3.88566616879113e+16,
                               "2023": 1, "2024": 2},
                        "PK": {"2024": 7}}}
        self.assertEqual(run.compare(now, before, lambda c: 2018), [
            ["X", "IN", 2024, 2, 5], ["X", "IN", 2025, None, 3],
            ["X", "PK", 2024, 7, None]])

    def test_a_changed_licence_or_owner_is_refused(self):
        licences = {"source": [{"concept": [{"variable": [
            {"id": c, "metatype": [{"value": v}]} for c, v in (
                ("A", "CC BY-4.0"), ("B", "SIPRI terms and conditions"),
                ("C", "CC BY-4.0"))]}]}], "pages": 1}
        owners = [{"id": c, "sourceOrganization": o} for c, o in (
            ("A", "Staff estimates, World Bank (WB), note: uses United "
                  "Nations data"),
            ("B", "Staff estimates, World Bank (WB)"),
            ("C", "World Health Organization (WHO)"))]
        with mock.patch.object(run.wb, "fetch_json", lambda url: licences), \
                mock.patch.object(run.wb, "fetch_all_pages",
                                  lambda url: ({}, owners)):
            self.assertEqual(set(run.licence_gate("ABCD")), {"B", "C", "D"})

    def test_a_short_project_list_is_not_taken_for_whole(self):
        one = {"id": "P1", "project_name": "n", "status": "Active",
               "boardapprovaldate": "2026-12-24T00:00:00Z",
               "countrycode": ["ET"], "totalamt": "160000000"}
        reply = {"total": "1", "projects": {"P1": one}}
        with mock.patch.object(run.wb, "fetch_json", lambda url: reply):
            row = run.read_projects("2026-12-31")[0]
            self.assertEqual((row["totalcommamt"], row["countries"]),
                             ("160,000,000", ["ET"]))
            reply["total"] = "2"
            with self.assertRaises(RuntimeError):
                run.read_projects("2026-12-31")

    def test_completeness_shows_both_numbers(self):
        h1 = run.completeness(datetime(2027, 1, 10, tzinfo=timezone.utc))
        self.assertEqual(h1["denominator"], 249)
        self.assertEqual(h1["numerator"], len(h1["countries_with_decision"]))
        self.assertFalse(run.claim_lines()["orphans"])


class Published(unittest.TestCase):
    def test_app_data_shows_the_newest_month(self):
        summary = run.load(run.MONTHLY / run.done_months()[-1] / "summary.json")
        text = (ROOT / "app/data.js").read_text(encoding="utf-8")
        data = json.loads(text[text.index("{"):text.rindex(";")])["monthly"]
        self.assertEqual(data["month"], summary["month"])
        self.assertEqual(data["latest"], summary["latest"])
        self.assertEqual(summary["additions_sha256"], run.sha(run.ADDITIONS))

    @unittest.skipUnless(brotli, "brotli is not installed")
    def test_every_month_restores(self):
        run.verify()


if __name__ == "__main__":
    unittest.main()
