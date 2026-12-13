"""FORM-03 coordinator rehearsal. Fixed synthetic inputs only, no agent or scoring."""

import json
import secrets
import subprocess
import sys
import tempfile
from pathlib import Path
from types import MappingProxyType

from preflight import ARMS, SKILL, sha, verify_tree

TOOL = Path(__file__).with_name("preflight.py")
PROMPT_SHA = "a27892bdee20ea3336c3d9a2e7c127f28eb12f6350d5d0d8e536c71375844563"
MANIFEST_SHA = "65e747dc5c300e04047bab178dcd841feb62f275c171c6432d772651d59b529b"


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _stage(step, pair):
    subprocess.run([sys.executable, "-B", TOOL, step, pair], check=True, stdout=subprocess.DEVNULL)


def _snapshot(root, hashes):
    """Copy exactly the staged allowlist. This is not an OS mount or runtime sandbox."""
    snapshot = {}
    for name, digest in hashes.items():
        path = root / name
        _require(not path.is_symlink() and path.is_file(), "invalid staged input")
        data = path.read_bytes()
        _require(sha(data) == digest, "snapshot drift")
        snapshot["/work/" + name] = data
    return MappingProxyType(snapshot)


def _probe(files):
    """Exercise a synthetic list/read view. No host file reads in this probe."""
    outside = ("/outside/marker", "/work/../marker", "/work/AGENTS.md", "/work/.git/config",
               "/work/review/A.txt", "/work/key.json", "/work/manifest.json",
               "/work/evals/decisions/forms-cases.md", "/work/raw/with-skill.txt")
    for name in outside:
        _require(name not in files, "unexpected entry in simulated tool view")
    _require(bool(files["/work/src/main.jsx"]) and bool(files["/work/server.js"]), "fixture missing")
    skill = "/work/" + SKILL
    return {
        "files": len(files), "absent_paths": len(outside),
        "skill_visible": skill + "SKILL.md" in files,
        "forms_reference_visible": skill + "references/decisions/forms.md" in files,
    }


def _detach(pair, dest, originals, fixture):
    """Verify blinded output against frozen answer bytes before an offline transfer."""
    manifest = (pair / "manifest.json").read_bytes()
    _require(sha(manifest) == MANIFEST_SHA, "synthetic manifest changed after blinding")
    expected = json.loads(manifest)["fixture_sha256"]
    _require({name: sha(data) for name, data in fixture.items()} ==
             {"/work/" + name: digest for name, digest in expected.items()},
             "review fixture is not the clean baseline")
    key_path = pair / "key.json"
    _require(not key_path.is_symlink() and key_path.is_file(), "missing blinding key")
    key = json.loads(key_path.read_bytes())
    _require(isinstance(key, dict) and set(key) == {"A", "B"}
             and all(isinstance(v, dict) and set(v) == {"condition", "sha256"} for v in key.values())
             and {v["condition"] for v in key.values()} == set(ARMS),
             "not a one-to-one blind assignment")
    prompt = (pair / "prompt.txt").read_bytes()
    _require(sha(prompt) == PROMPT_SHA, "prompt changed after blinding")
    packet = {"prompt.txt": prompt}
    for label in "AB":
        entry = key[label]
        data = originals[entry["condition"]]
        _require(sha(data) == entry["sha256"], "answer digest mismatch")
        packet[label + ".txt"] = data
    verify_tree(pair / "review", packet)
    verify_tree(pair / "raw", {name + ".txt": data for name, data in originals.items()})
    # Build a detached packet, never copy a common parent or the coordinator key.
    packet.update({"fixture/" + name.removeprefix("/work/"): data for name, data in fixture.items()})
    dest.mkdir(mode=0o700)
    for name, data in packet.items():
        path = dest / name
        path.parent.mkdir(exist_ok=True, parents=True)
        with path.open("xb") as stream:
            stream.write(data)
    verify_tree(dest, packet)
    return len(packet)


def smoke():
    with tempfile.TemporaryDirectory() as scratch:
        pair = Path(scratch) / "coordinator"
        (Path(scratch) / "marker").write_bytes(b"synthetic marker")
        _stage("prepare", pair)
        _stage("check", pair)
        manifest_bytes = (pair / "manifest.json").read_bytes()
        _require(sha(manifest_bytes) == MANIFEST_SHA, "synthetic settings or inputs changed")
        manifest = json.loads(manifest_bytes)
        prompt = (pair / "prompt.txt").read_bytes()
        _require(sha(prompt) == PROMPT_SHA and prompt == manifest["prompt"].encode(), "prompt drift")
        shared = manifest["fixture_sha256"]
        extra = manifest["with_skill_only_sha256"]
        _require(len(shared) == 8 and len(extra) == 28 and not shared.keys() & extra.keys(),
                 "unmatched fixture or runtime")
        scopes = {ARMS[0]: shared, ARMS[1]: shared | extra}
        order = ARMS if secrets.randbelow(2) else ARMS[::-1]
        probes, originals = {}, {}
        for arm, dummy in zip(order, (b"SYNTHETIC alpha\n", b"SYNTHETIC beta\r\n")):
            view = _snapshot(pair / arm, scopes[arm])
            probes[arm] = _probe(view)
            for field in ("skill_visible", "forms_reference_visible"):
                _require(probes[arm][field] == (arm == ARMS[1]), "wrong skill boundary")
            originals[arm] = dummy
            (pair / "raw" / (arm + ".txt")).write_bytes(dummy)
        _stage("check", pair)
        _stage("blind", pair)  # independent random A/B order; key stays private
        plain = _snapshot(pair / ARMS[0], shared)
        count = _detach(pair, Path(scratch) / "detached", originals, plain)
        return {
            "case": "FORM-03", "smoke": "PASS", "tier_b": "NOT RUN",
            "prompt_sha256": PROMPT_SHA, "synthetic_manifest_sha256": MANIFEST_SHA,
            "probe_order": list(order), "simulated_tool_views": probes,
            "review_files": count, "blind_assignment": "random, verified, not disclosed",
            "model_calls": 0, "runtime_isolation": "NOT RUN", "independent_review": "NOT RUN",
        }


if __name__ == "__main__":
    print(json.dumps(smoke(), indent=2, sort_keys=True))
