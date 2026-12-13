"""Stage and blind one FORM-03 advice pair. No model calls, sandboxing or scoring."""

import argparse
import hashlib
import json
import secrets
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "59ff9512ddd3fcec9ee88b44ab04368e5423c5a6"
FIXTURE = "evals/fixtures/mobile-form/"
SKILL = ".agents/skills/mobile-web-ui-ux-skill/"
ARMS = ("no-skill", "with-skill")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return (json.dumps(obj, sort_keys=True, indent=2) + "\n").encode()


def inputs(profile):
    # Read committed blobs, never copy the operator's working tree or ignored files.
    paths = git("ls-tree", "-r", "--name-only", BASE, "--", FIXTURE, "SKILL.md", "references")
    blobs = {p: git("cat-file", "blob", f"{BASE}:{p}") for p in paths.decode().splitlines()}
    fixture = {p[len(FIXTURE):]: b for p, b in blobs.items() if p.startswith(FIXTURE)}
    payload = {SKILL + p: b for p, b in blobs.items() if not p.startswith(FIXTURE)}
    source = git("cat-file", "blob", f"{BASE}:evals/comparison-prompts.md")
    prompt, = [line[3:] for line in source.splitlines(keepends=True) if line.startswith(b"9. ")]
    manifest = {
        "case": "FORM-03", "source_commit": BASE, "skill_version": "0.5.0",
        "prompt_version": "2026-10-14", "prompt_number": 9,
        "prompt": prompt.decode(), "prompt_sha256": sha(prompt),
        "fixture": "mobile-form", "fixture_sha256": {p: sha(b) for p, b in fixture.items()},
        "with_skill_only_sha256": {p: sha(b) for p, b in payload.items()},
        "controls": {
            "mode": "advice only", "workspace": "/work", "tools": ["list", "read"],
            "max_output_tokens": 1024, "wall_seconds": 120, "network": False,
            "memory": False, "profile": profile,
        },
    }
    return encode(manifest), prompt, {ARMS[0]: fixture, ARMS[1]: fixture | payload}


def verify_tree(directory, expected):
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError(f"invalid input directory: {directory.name}")
    folders = {parent.as_posix() for name in expected for parent in Path(name).parents}
    found = set()
    for path in directory.rglob("*"):
        name = path.relative_to(directory).as_posix()
        if path.is_symlink():
            raise ValueError(f"unexpected link: {name}")
        if path.is_dir() and name in folders:
            continue
        if name not in expected or not path.is_file() or path.read_bytes() != expected[name]:
            raise ValueError(f"unexpected or altered input: {name}")
        found.add(name)
    if found != expected.keys():
        raise ValueError(f"missing inputs: {sorted(expected.keys() - found)}")


def blind(dest, prompt):
    # Never pass runtime metadata or filenames identifying the condition to the reviewer.
    raw = dest / "raw"
    review = dest / "review"
    if raw.is_symlink() or review.exists() or review.is_symlink():
        raise ValueError("invalid raw directory or review already exists")
    answers = {}
    for arm in ARMS:
        path = raw / f"{arm}.txt"
        if path.is_symlink() or not path.is_file() or not (answer := path.read_bytes()).strip():
            raise ValueError(f"missing or invalid answer: {arm}")
        answers[arm] = answer
    order = ARMS if secrets.randbelow(2) else ARMS[::-1]
    key = {label: {"condition": arm, "sha256": sha(answers[arm])}
           for label, arm in zip("AB", order)}
    with (dest / "key.json").open("xb") as file:
        file.write(encode(key))
    review.mkdir()
    (review / "prompt.txt").write_bytes(prompt)
    for label, entry in key.items():
        (review / f"{label}.txt").write_bytes(answers[entry["condition"]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("prepare", "check", "blind"))
    parser.add_argument("dest", type=Path, help="new coordinator directory outside the repo")
    parser.add_argument("--profile", type=Path, help="frozen runtime JSON; omit for synthetic checks")
    args = parser.parse_args()
    dest = args.dest.resolve()
    if dest.is_relative_to(ROOT):
        parser.error("choose an external destination")
    profile = "synthetic only; no model or runtime"
    if args.profile:
        profile = json.loads(args.profile.read_text(encoding="utf-8"))
        fields = {"model_version", "runtime_version", "os", "ambient_instructions", "temperature", "seed"}
        if not isinstance(profile, dict) or set(profile) != fields or any(
            not isinstance(v, str) or not v.strip() for v in profile.values()
        ):
            parser.error(f"profile needs nonempty strings for {sorted(fields)}")

    manifest, prompt, trees = inputs(profile)
    records = {"manifest.json": manifest, "prompt.txt": prompt}
    if args.step == "prepare":
        dest.mkdir(mode=0o700)
        (dest / "raw").mkdir()
        for name, data in records.items():
            (dest / name).write_bytes(data)
        for arm, files in trees.items():
            for name, data in files.items():
                path = dest / arm / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
    for name, data in records.items():
        path = dest / name
        if path.is_symlink() or not path.is_file() or path.read_bytes() != data:
            raise ValueError(f"frozen record mismatch: {name}")
    for arm, files in trees.items():
        verify_tree(dest / arm, files)
    if args.step == "blind":
        blind(dest, prompt)
    print(f"{args.step}: inputs matched; manifest SHA-256 {sha(manifest)}; Tier B NOT RUN")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"preflight failed: {exc}")
