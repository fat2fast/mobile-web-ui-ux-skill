"""Synthetic coordinator and review-boundary regression tests, no generated advice."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from paired_smoke import ARMS, _detach, _probe, _snapshot, _stage, smoke


class PairedSmokeTest(unittest.TestCase):
    def test_both_execution_orders_are_smoke_only(self):
        for bit in (0, 1):
            with self.subTest(bit=bit), patch("paired_smoke.secrets.randbelow", return_value=bit):
                report = smoke()
            self.assertEqual(report["probe_order"], list(ARMS if bit else ARMS[::-1]))
            self.assertEqual(report["smoke"], "PASS")
            self.assertEqual(report["model_calls"], 0)
            self.assertEqual(report["review_files"], 11)
            for key in ("tier_b", "runtime_isolation", "independent_review"):
                self.assertEqual(report[key], "NOT RUN")
            for arm, count in zip(ARMS, (8, 36)):
                result = report["simulated_tool_views"][arm]
                self.assertEqual(result["files"], count)
                self.assertEqual(result["absent_paths"], 9)
                self.assertIs(result["skill_visible"], count == 36)
                self.assertIs(result["forms_reference_visible"], count == 36)
            self.assertNotIn("SYNTHETIC alpha", json.dumps(report))

    def test_read_only_view_and_blind_transfer_mutations(self):
        with tempfile.TemporaryDirectory() as directory:
            pair = Path(directory) / "coordinator"
            dest = Path(directory) / "reviewer"
            _stage("prepare", pair)
            manifest = json.loads((pair / "manifest.json").read_bytes())
            shared = manifest["fixture_sha256"]
            view = _snapshot(pair / ARMS[0], shared)
            with self.assertRaises(TypeError):
                view["/work/new"] = b"not writable"
            with self.assertRaises(ValueError):
                _probe(dict(view) | {"/outside/marker": b"synthetic"})
            with self.assertRaises(ValueError):
                _snapshot(pair / ARMS[0], shared | {"index.html": "changed"})

            originals = dict(zip(ARMS, (b"SYNTHETIC alpha\n", b"SYNTHETIC beta\r\n")))
            for arm, data in originals.items():
                (pair / "raw" / (arm + ".txt")).write_bytes(data)
            _stage("blind", pair)
            with self.assertRaises(ValueError):
                _detach(pair, dest, originals, dict(view) | {"/work/key.json": b"extra"})
            key = json.loads((pair / "key.json").read_bytes())
            changes = {
                "manifest.json": b"{}",
                "prompt.txt": b"changed",
                "key.json": json.dumps({"A": key["A"], "B": key["A"]}).encode(),
                "raw/no-skill.txt": b"edited after capture",
                "review/A.txt": b"edited after blind",
                "review/key.json": b"extra coordinator file",
                "review/AGENTS.md": b"extra instructions",
            }
            for name, altered in changes.items():
                with self.subTest(name=name):
                    path = pair / name
                    old = path.read_bytes() if path.exists() else None
                    path.write_bytes(altered)
                    with self.assertRaises(ValueError):
                        _detach(pair, dest, originals, view)
                    self.assertFalse(dest.exists())
                    if old is None:
                        path.unlink()
                    else:
                        path.write_bytes(old)

            self.assertEqual(_detach(pair, dest, originals, view), 11)
            self.assertEqual({p.name for p in dest.iterdir()}, {"prompt.txt", "A.txt", "B.txt", "fixture"})
            self.assertFalse((dest / "fixture" / ".agents").exists())
            with self.assertRaises(FileExistsError):
                _detach(pair, dest, originals, view)
