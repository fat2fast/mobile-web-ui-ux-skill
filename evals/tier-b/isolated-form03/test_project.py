"""Input staging and mock endpoint tests only. No model, physical-device or UX result."""

import importlib.util
import json
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

import pair


class Fields(HTMLParser):
    def __init__(self):
        super().__init__()
        self.fields = {}

    def handle_starttag(self, tag, attrs):
        if tag in ("input", "textarea"):
            info = dict(attrs)
            self.fields[info["name"]] = info


def handler(project):
    spec = importlib.util.spec_from_file_location("preview", project / "server.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class SyntheticPair(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dest = Path(temp.name) / "pair"
        self.packet = Path(temp.name) / "detached"
        self.pin = pair.prepare(self.dest)

    def markers(self):
        for arm, data in zip(pair.ARMS, pair.DUMMIES):
            pair.write(self.dest / "raw" / (arm + ".txt"), data)

    def test_exact_frozen_views_and_budget(self):
        project, prompt = pair.check(self.dest, None, self.pin)
        self.assertEqual(pair.sha(prompt), pair.PROMPT_SHA)
        record = json.loads((self.dest / "manifest.json").read_bytes())
        self.assertEqual(record["controls"], {
            "task": "advice only", "tools": ["list", "read"], "workspace": "/work",
            "read_only": True, "network": False, "memory": False,
            "max_output_tokens": 1024, "wall_seconds": 120,
        })
        self.assertEqual(record["mode"], "dry-run")
        self.assertEqual(record["fixture_sha256"], pair.hashes(project))
        self.assertEqual(len(record["with_skill_only_sha256"]), 28)
        self.assertCountEqual(record["execution_order"], pair.ARMS)
        for arm in pair.ARMS:
            staged = self.dest / arm
            files = {p.relative_to(staged).as_posix() for p in staged.rglob("*") if p.is_file()}
            expected = set(pair.PROJECT)
            if arm == pair.ARMS[1]:
                expected.update(record["with_skill_only_sha256"])
                self.assertIn(pair.SKILL + "references/decisions/forms.md", files)
            self.assertEqual(files, expected)
            for name, data in project.items():
                self.assertEqual((staged / name).read_bytes(), data)

    def test_mock_form_contract_in_each_tree(self):
        # Coordinator only: none of these probe constants are mounted as a test file.
        fields = {"name": "Sample A", "email": "test@example.invalid", "phone": "00000000",
                  "address": "0 Sample Road", "city": "Example", "postal": "00000",
                  "reference": "REJECT", "notes": "Sample pack"}
        for arm in pair.ARMS:
            api = handler(self.dest / arm)
            page = Fields()
            page.feed(api.handle("GET", "/")[2].decode())
            self.assertEqual(page.fields.keys(), fields.keys())
            self.assertEqual({k for k, v in page.fields.items() if "required" in v}, set(api.REQUIRED))
            self.assertEqual(page.fields["email"]["type"], "email")

            def post(data):
                code, mime, result = api.handle("POST", "/api/submit", json.dumps(data).encode())
                self.assertEqual(mime, "application/json")
                return code, json.loads(result)

            code, result = post(fields)
            self.assertEqual((code, result["field"]), (422, "reference"))
            corrected = dict(fields, reference="OK")
            self.assertEqual(post(corrected), (200, {"receipt": "LOCAL-001"}))
            for field in api.REQUIRED:
                self.assertEqual(post(dict(corrected, **{field: ""}))[0], 422)
            self.assertEqual(post(dict(corrected, email="invalid"))[0], 422)
            self.assertEqual(post(dict(corrected, reference="", notes=""))[0], 200)
            self.assertEqual(api.handle("GET", "/manifest.json")[0], 404)

    def test_fail_closed_on_overwrite_or_unmatched_material(self):
        with self.assertRaises(FileExistsError):
            pair.prepare(self.dest)
        with self.assertRaises(ValueError):
            pair.check(self.dest, None, "0" * 64)
        for name in ("AGENTS.md", "review-sheet.md", ".git/config", "old-answer.txt"):
            path = self.dest / pair.ARMS[0] / name
            pair.write(path, b"excluded")
            with self.assertRaises(ValueError):
                pair.check(self.dest, None, self.pin)
            path.unlink()
            if path.parent.name == ".git":
                path.parent.rmdir()
        link = self.dest / pair.ARMS[1] / "marker"
        link.symlink_to(self.dest / "raw", target_is_directory=True)
        with self.assertRaises(ValueError):
            pair.check(self.dest, None, self.pin)

    def test_separate_trial_settings_and_no_dry_run_reuse(self):
        profile = dict.fromkeys(("model_version", "runtime_version", "os", "ambient_instructions",
                                 "temperature", "seed", "reviewer_alias"), "example only")
        other = self.dest.parent / "trial"
        with self.assertRaises(ValueError):
            pair.check(self.dest, profile, self.pin)
        with self.assertRaises(ValueError):
            pair.prepare(other, dict(profile, reviewer_alias=""))
        pin = pair.prepare(other, profile)
        with self.assertRaises(ValueError):
            pair.check(other, dict(profile, model_version="different"), pin)
        for arm, data in zip(pair.ARMS, pair.DUMMIES):
            pair.write(other / "raw" / (arm + ".txt"), data)
        with self.assertRaises(ValueError):
            pair.freeze_answers(other, profile, pin)

    def test_frozen_handoff_once_no_key_or_runtime_material(self):
        self.markers()
        digest = pair.freeze_answers(self.dest, None, self.pin)
        with self.assertRaises(ValueError):
            pair.detach(self.dest, None, self.pin, "0" * 64, self.packet)
        with self.assertRaises(ValueError):
            pair.detach(self.dest, None, self.pin, digest, self.dest / "leak")
        pair.detach(self.dest, None, self.pin, digest, self.packet)
        paths = {p.relative_to(self.packet).as_posix() for p in self.packet.rglob("*") if p.is_file()}
        self.assertEqual(paths, {"A.txt", "B.txt", "prompt.txt", "review-sheet.md"}
                         | {"fixture/" + name for name in pair.PROJECT})
        self.assertCountEqual([(self.packet / f"{label}.txt").read_bytes() for label in "AB"], pair.DUMMIES)
        with self.assertRaises(ValueError):
            pair.detach(self.dest, None, self.pin, digest, self.dest.parent / "repeat")

    def test_changed_answer_or_manifest_blocks_handoff(self):
        self.markers()
        digest = pair.freeze_answers(self.dest, None, self.pin)
        path = self.dest / "raw" / (pair.ARMS[0] + ".txt")
        path.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            pair.detach(self.dest, None, self.pin, digest, self.packet)
        path.write_bytes(pair.DUMMIES[0])
        (self.dest / "manifest.json").write_bytes(b"{}")
        with self.assertRaises(ValueError):
            pair.detach(self.dest, None, self.pin, digest, self.packet)
        self.assertFalse(self.packet.exists())


if __name__ == "__main__":
    unittest.main()
