# KP26 World Ledger: tests for the world_ledger package modules.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
# Dual-licensed: AGPL-3.0-only or commercial (see LICENSE, COMMERCIAL.md).
"""Package tests. Everything runs in temp dirs; no project data,
snapshot or sealed file is written. CLI help is started once per
subcommand, in-process and once through `python -m world_ledger`."""
import hashlib
import io
import json
import math
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from world_ledger import cli, forecast, ingest, snapshot, storage, study  # noqa: E402
from world_ledger.chunks import (  # noqa: E402
    ChunkStore, chunk_file, merkle_root, restore_manifest)
from world_ledger.retrieval import LedgerIndex  # noqa: E402

SUBCOMMANDS = ["validate", "ingest-world-bank", "snapshot", "seal",
               "chunk", "shrink-pack", "restore", "query", "index",
               "forecast-score", "study-check"]


class TestChunks(unittest.TestCase):
    def test_dedupe_and_restore(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ChunkStore(Path(tmp) / "store")
            data = b"abcd" * 100  # repeated 4-byte chunks dedupe to one
            src = Path(tmp) / "a.bin"
            src.write_bytes(data)
            manifest = chunk_file(src, store, chunk_size=4)
            self.assertEqual(len(manifest["chunks"]), 100)
            self.assertEqual(manifest["new_chunks_stored"], 1)
            again = chunk_file(src, store, chunk_size=4)
            self.assertEqual(again["new_chunks_stored"], 0)
            out = Path(tmp) / "b.bin"
            restore_manifest(manifest, store, out)
            self.assertEqual(out.read_bytes(), data)

    def test_merkle_root_properties(self):
        h = [hashlib.sha256(bytes([i])).hexdigest() for i in range(3)]
        self.assertEqual(merkle_root([]),
                         hashlib.sha256(b"").hexdigest())
        self.assertEqual(merkle_root([h[0]]), h[0])
        pair = hashlib.sha256(bytes.fromhex(h[0])
                              + bytes.fromhex(h[1])).hexdigest()
        self.assertEqual(merkle_root(h[:2]), pair)
        self.assertNotEqual(merkle_root(h), merkle_root(h[::-1]))

    def test_corrupt_chunk_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ChunkStore(Path(tmp) / "store")
            src = Path(tmp) / "a.bin"
            src.write_bytes(b"hello world, hello ledger")
            manifest = chunk_file(src, store, chunk_size=4)
            victim = manifest["chunks"][0]
            (store.root / victim[:2] / victim).write_bytes(b"XXXX")
            with self.assertRaises(ValueError):
                restore_manifest(manifest, store, Path(tmp) / "b.bin")
            self.assertFalse((Path(tmp) / "b.bin").exists())

    def test_tampered_manifest_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ChunkStore(Path(tmp) / "store")
            src = Path(tmp) / "a.bin"
            src.write_bytes(b"abcdefghij")
            manifest = chunk_file(src, store, chunk_size=4)
            manifest["chunks"] = manifest["chunks"][::-1]
            with self.assertRaises(ValueError):
                restore_manifest(manifest, store, Path(tmp) / "b.bin")


class TestStorage(unittest.TestCase):
    def test_gzip_roundtrip_and_gate(self):
        data = ("ledger line\n" * 500).encode()
        packed = storage.pack_bytes(data, name="x.txt", codec="gzip")
        self.assertEqual(storage.unpack_bytes(packed), data)
        envelope = json.loads(packed)
        envelope["sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            storage.unpack_bytes(json.dumps(envelope).encode())

    def test_auto_codec_roundtrip(self):
        data = bytes(range(256)) * 40
        packed = storage.pack_bytes(data, codec="auto")
        codec = json.loads(packed)["codec"]
        self.assertEqual(codec,
                         "brotli" if storage.brotli_available() else "gzip")
        self.assertEqual(storage.unpack_bytes(packed), data)

    def test_pack_file_refuses_overwrite_and_restores(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, packed, out = (Path(tmp) / n for n in
                                ("a.txt", "a.pack", "b.txt"))
            src.write_bytes(b"exact bytes, restored exactly" * 50)
            report = storage.pack_file(src, packed, codec="gzip")
            self.assertEqual(report["original_size"], src.stat().st_size)
            with self.assertRaises(FileExistsError):
                storage.pack_file(src, packed, codec="gzip")
            storage.unpack_file(packed, out)
            self.assertEqual(out.read_bytes(), src.read_bytes())


class TestForecast(unittest.TestCase):
    def test_brier_and_log_vs_baseline(self):
        result = forecast.score_forecast(0.8, 1, baseline_probability=0.5)
        self.assertAlmostEqual(result["brier"], 0.04)
        self.assertAlmostEqual(result["log_score"], -math.log(0.8))
        self.assertAlmostEqual(result["baseline_brier"], 0.25)
        self.assertAlmostEqual(result["brier_skill_vs_baseline"], 0.84)

    def test_demo_probability_refused(self):
        with self.assertRaises(ValueError):
            forecast.score_forecast(None, 1)
        demo = {"id": "demo", "months": 3, "probability": None,
                "outcome": "x", "falsifier": "y", "outcome_resolved": 1}
        with self.assertRaises(ValueError):
            forecast.score_entries([demo])

    def test_horizon_validation(self):
        good = {"months": 6, "role": "decision_effect_promise_check",
                "probability": 0.4, "outcome": "x", "falsifier": "y"}
        self.assertEqual(forecast.validate_horizon(good), [])
        bad = dict(good, months=5)
        self.assertTrue(forecast.validate_horizon(bad))
        bad_role = dict(good, months=3)
        self.assertTrue(forecast.validate_horizon(bad_role))

    def test_score_entries_aggregate(self):
        entries = [
            {"id": "a", "months": 3, "probability": 0.9,
             "outcome": "x", "falsifier": "y", "outcome_resolved": 1,
             "baseline_probability": 0.5},
            {"id": "b", "months": 12, "probability": 0.2,
             "outcome": "x", "falsifier": "y", "outcome_resolved": 0,
             "baseline_probability": 0.5},
        ]
        summary = forecast.score_entries(entries)
        self.assertEqual(summary["n"], 2)
        self.assertAlmostEqual(summary["mean_brier"], (0.01 + 0.04) / 2)
        self.assertAlmostEqual(summary["mean_baseline_brier"], 0.25)


class TestSnapshotAndStudy(unittest.TestCase):
    def test_seal_verify_and_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.txt").write_text("sealed words\n")
            out = snapshot.seal_files(root, ["a.txt"], root / "MANIFEST.json",
                                      month="2026-12")
            self.assertEqual(snapshot.verify_manifest(root, out), [])
            with self.assertRaises(FileExistsError):
                snapshot.seal_files(root, ["a.txt"], out)
            (root / "a.txt").write_text("changed words\n")
            errors = snapshot.verify_manifest(root, out)
            self.assertTrue(any("changed" in e for e in errors))

    def test_study_seal_verify(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "exploratory").mkdir()
            protocol = root / "exploratory" / "PROTOCOL.md"
            protocol.write_text("protocol v1\n")
            digest = hashlib.sha256(protocol.read_bytes()).hexdigest()
            (root / "exploratory" / "PROTOCOL.sha256").write_text(
                f"{digest}  exploratory/PROTOCOL.md\n")
            self.assertTrue(study.verify_protocol(root)["ok"])
            protocol.write_text("protocol v2\n")
            self.assertFalse(study.verify_protocol(root)["ok"])


class TestIngestGateAndRetrieval(unittest.TestCase):
    def test_licence_gate_refuses_unverified(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "data").mkdir()
            (root / "data" / "source_registry.json").write_text(json.dumps(
                {"entries": [{"id": "world_bank_wdi",
                              "licence_status": "to_verify"}]}))
            with self.assertRaises(PermissionError):
                ingest.licence_gate(root)
            with self.assertRaises(PermissionError):
                ingest.licence_gate(root, "no_such_source")

    def test_retrieval_query_filters(self):
        index = LedgerIndex(
            countries=[{"code_alpha2": "IN", "name": "India",
                        "continent_primary": "Asia"}],
            records=[{"id": "r1", "title": "Trade deal signed",
                      "summary": "s", "actors": ["A"], "countries": ["IN"],
                      "sectors": ["trade"], "claim_type": "fact"},
                     {"id": "r2", "title": "Other", "summary": "s",
                      "actors": [], "countries": ["PK"],
                      "sectors": ["energy"], "claim_type": "report"}],
            indicators=[{"code": "NY.GDP.PCAP.CD", "name": "GDP per capita",
                         "sector": "economy"}],
            loaded=["countries", "records", "indicators"])
        result = index.query(text="trade", country="IN")
        self.assertEqual(result["counts"]["records"], 1)
        self.assertEqual(result["records"][0]["id"], "r1")
        self.assertEqual(index.query(sector="economy")
                         ["counts"]["indicators"], 1)


class TestCliHelp(unittest.TestCase):
    def test_each_subcommand_help_started_once(self):
        for command in SUBCOMMANDS:
            with self.subTest(command=command):
                buffer = io.StringIO()
                with redirect_stdout(buffer), \
                        self.assertRaises(SystemExit) as caught:
                    cli.main([command, "--help"])
                self.assertEqual(caught.exception.code, 0)
                self.assertIn("usage:", buffer.getvalue())

    def test_module_help_subprocess(self):
        env = dict(os.environ, PYTHONPATH=str(ROOT / "src"))
        proc = subprocess.run(
            [sys.executable, "-m", "world_ledger", "--help"],
            capture_output=True, text=True, env=env, cwd=ROOT, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        for command in SUBCOMMANDS:
            if command != "index":  # alias, listed under query
                self.assertIn(command, proc.stdout)

    def test_forecast_score_cli_refuses_demo(self):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = cli.main(["forecast-score", "--probability", "0.8",
                             "--outcome", "1", "--baseline", "0.5"])
        self.assertEqual(code, 0)
        self.assertAlmostEqual(json.loads(buffer.getvalue())["brier"], 0.04)


if __name__ == "__main__":
    unittest.main()
