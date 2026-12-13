"""Exercise the coordinator CLI with temporary synthetic copies only."""

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).with_name("preflight.py")
PROMPT_SHA = "a27892bdee20ea3336c3d9a2e7c127f28eb12f6350d5d0d8e536c71375844563"


class PreflightTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.pair = Path(temp.name) / "pair"

    def cli(self, step, *extra, reject=False):
        result = subprocess.run([sys.executable, CLI, step, self.pair, *extra],
                                capture_output=True, text=True)
        if reject:
            self.assertNotEqual(result.returncode, 0)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Tier B NOT RUN", result.stdout)

    def test_matched_inputs_and_blind_handoff(self):
        self.cli("prepare")
        self.cli("check")
        prompt = (self.pair / "prompt.txt").read_bytes()
        self.assertEqual(hashlib.sha256(prompt).hexdigest(), PROMPT_SHA)
        manifest = json.loads((self.pair / "manifest.json").read_bytes())
        self.assertEqual(manifest["prompt"].encode(), prompt)
        self.assertEqual(manifest["prompt_sha256"], PROMPT_SHA)
        plain, trial = self.pair / "no-skill", self.pair / "with-skill"
        shared = {p.relative_to(plain) for p in plain.rglob("*") if p.is_file()}
        self.assertEqual(shared, set(map(Path, ("README.md", "index.html", "package-lock.json",
                                              "package.json", "src/main.jsx", "src/style.css",
                                              "server.js", "vite.config.js"))))
        for path in shared:
            self.assertEqual((plain / path).read_bytes(), (trial / path).read_bytes())
        treatment = {p.relative_to(trial) for p in trial.rglob("*") if p.is_file()} - shared
        skill = Path(".agents/skills/mobile-web-ui-ux-skill")
        self.assertEqual(len(treatment), 28)
        self.assertIn(skill / "SKILL.md", treatment)
        for path in treatment - {skill / "SKILL.md"}:
            self.assertTrue(path.is_relative_to(skill / "references"))

        raw = self.pair / "raw"
        (raw / "no-skill.txt").write_bytes(b"synthetic alpha\n")
        self.cli("blind", reject=True)
        self.assertFalse((self.pair / "key.json").exists())
        (raw / "with-skill.txt").write_bytes(b"synthetic beta\r\n")
        self.cli("blind")
        review = self.pair / "review"
        self.assertEqual({p.name for p in review.iterdir()}, {"A.txt", "B.txt", "prompt.txt"})
        self.assertEqual((review / "prompt.txt").read_bytes(), prompt)
        key = json.loads((self.pair / "key.json").read_bytes())
        self.assertEqual({e["condition"] for e in key.values()}, {"with-skill", "no-skill"})
        for label in "AB":
            data = (review / f"{label}.txt").read_bytes()
            self.assertEqual(data, (raw / (key[label]["condition"] + ".txt")).read_bytes())
            self.assertEqual(hashlib.sha256(data).hexdigest(), key[label]["sha256"])
        self.cli("blind", reject=True)

    def test_drift_stops_before_handoff(self):
        self.cli("prepare")
        self.cli("prepare", reject=True)
        for name in ("no-skill/AGENTS.md", "with-skill/src/main.jsx", "prompt.txt", "manifest.json",
                     "with-skill/.agents/skills/mobile-web-ui-ux-skill/SKILL.md"):
            with self.subTest(name=name):
                path = self.pair / name
                original = path.read_bytes() if path.exists() else None
                path.write_bytes(b"altered")
                self.cli("check", reject=True)
                if original is None:
                    path.unlink()
                else:
                    path.write_bytes(original)
        self.cli("check")
        (self.pair / "no-skill/reviewer").symlink_to(self.pair / "raw", target_is_directory=True)
        self.cli("check", reject=True)

    def test_settings_must_match(self):
        profile = self.pair.parent / "settings.json"
        options = ("--profile", profile)
        settings = dict.fromkeys(("runtime_version", "os", "model_version",
                                  "ambient_instructions", "temperature", "seed"), "synthetic")
        profile.write_text(json.dumps(settings))
        self.cli("prepare", *options)
        self.cli("check", *options)
        settings["model_version"] = "another model"
        profile.write_text(json.dumps(settings))
        self.cli("check", *options, reject=True)
        self.cli("check", reject=True)


if __name__ == "__main__":
    unittest.main()
