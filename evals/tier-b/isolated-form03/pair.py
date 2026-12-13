"""Prepare a new FORM-03 pair; never invoke a model, certify a sandbox or score answers."""

import argparse
import json
import secrets
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from preflight import ARMS, ROOT, SKILL, blind, encode, git, sha, verify_tree

BASE = "4e2570733d4023a3156ccf4e8f572d6ad2587943"
TREE = "49c261881442d57de8109ae050863f138cfe2faf"
PROJECT_SHA = "3b98650a8b6081f2514a45853b8dc34b527275ddcc0b5f4c5810dd3b2a619dd7"
PAYLOAD_SHA = "066d10bbf3f80ff13978da2950d73cae99b582c0009df87e0e21496f2c1165be"
PROMPT_SHA = "a27892bdee20ea3336c3d9a2e7c127f28eb12f6350d5d0d8e536c71375844563"
PROJECT = ("index.html", "request.js", "server.py", "style.css")
DEVICES = ((320, 568), (375, 812), (390, 844), (430, 932), (1280, 800))
DUMMIES = (b"DRY-RUN-ONLY alpha\n", b"DRY-RUN-ONLY beta\r\n")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path):
    require(not path.is_symlink() and path.is_file() and path.stat().st_nlink == 1, "invalid input file")
    return path.read_bytes()


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as out:
        out.write(data)


def hashes(files):
    return {p: sha(b) for p, b in files.items()}


def blob(name):
    return git("cat-file", "blob", f"{TREE}:{name}")


def inputs():
    # Both source sets are locked by content. No broad export of the repository.
    root = HERE / "project"
    require(root.is_dir() and not root.is_symlink(), "invalid project")
    project = {name: read(root / name) for name in PROJECT}
    verify_tree(root, project)
    require(sha(encode(hashes(project))) == PROJECT_SHA, "project drift")
    paths = git("ls-tree", "-r", "--name-only", TREE, "--", "SKILL.md", "references")
    payload = {SKILL + p: blob(p) for p in paths.decode().splitlines()}
    require(len(payload) == 28 and sha(encode(hashes(payload))) == PAYLOAD_SHA, "skill drift")
    source = blob("evals/comparison-prompts.md")
    prompt, = [line[3:] for line in source.splitlines(keepends=True) if line.startswith(b"9. ")]
    require(sha(prompt) == PROMPT_SHA, "prompt drift")
    return project, payload, prompt


def freeze_record(profile, order, project, payload, prompt):
    require(order in (list(ARMS), list(reversed(ARMS))), "invalid order")
    if profile is not None:
        keys = {"model_version", "runtime_version", "os", "ambient_instructions",
                "temperature", "seed", "reviewer_alias"}
        require(type(profile) is dict and profile.keys() == keys
                and all(type(v) is str and v.strip() for v in profile.values())
                and all(profile[k].strip().lower() not in {"unknown", "unavailable"}
                        for k in keys - {"temperature", "seed"}), "incomplete trial profile")
    return encode({
        "case": "FORM-03", "variant": "paper-kite-v1",
        "mode": "dry-run" if profile is None else "trial", "execution_order": order,
        "profile": profile, "skill_commit": BASE, "skill_version": "0.5.0",
        "fixture_sha256": hashes(project), "with_skill_only_sha256": hashes(payload),
        "prompt_version": "2026-10-14", "prompt_number": 9, "prompt_sha256": sha(prompt),
        "controls": {"task": "advice only", "tools": ["list", "read"], "workspace": "/work",
                     "read_only": True, "network": False, "memory": False,
                     "max_output_tokens": 1024, "wall_seconds": 120},
        "coordinator_replay_only": {"viewports": DEVICES, "route": "/", "post": "/api/submit"},
    })


def prepare(dest, profile=None):
    require(not dest.is_symlink() and not dest.resolve().is_relative_to(ROOT), "use an external directory")
    project, payload, prompt = inputs()
    order = list(ARMS)
    secrets.SystemRandom().shuffle(order)
    record = freeze_record(profile, order, project, payload, prompt)
    dest.mkdir(mode=0o700)
    write(dest / "manifest.json", record)
    write(dest / "prompt.txt", prompt)
    (dest / "raw").mkdir()
    for arm, tree in zip(ARMS, (project, project | payload)):
        for name, data in tree.items():
            path = dest / arm / name
            write(path, data)
            path.chmod(0o444)
    pin = sha(record)
    check(dest, profile, pin)
    return pin


def check(dest, profile, pin):
    require(dest.is_dir() and not dest.is_symlink() and not dest.resolve().is_relative_to(ROOT),
            "invalid coordinator directory")
    project, payload, prompt = inputs()
    record = read(dest / "manifest.json")
    require(sha(record) == pin, "wrong external pin")
    order = json.loads(record).get("execution_order")
    require(record == freeze_record(profile, order, project, payload, prompt)
            and read(dest / "prompt.txt") == prompt, "frozen record drift")
    for arm, tree in zip(ARMS, (project, project | payload)):
        verify_tree(dest / arm, tree)
        for name in tree:
            path = dest / arm / name
            require(read(path) == tree[name] and not path.stat().st_mode & 0o222, "input protection drift")
    return project, prompt


def answer_bytes(dest, profile):
    raw = dest / "raw"
    require(not raw.is_symlink() and raw.is_dir(), "invalid raw directory")
    answers = {arm: read(raw / (arm + ".txt")) for arm in ARMS}
    verify_tree(raw, {arm + ".txt": data for arm, data in answers.items()})
    if profile is None:
        require(tuple(answers.values()) == DUMMIES, "dry runs accept only fixed markers")
    else:
        require(all(data.strip() and not data.startswith(b"DRY-RUN-ONLY") for data in answers.values()),
                "empty or synthetic trial input")
    return answers


def freeze_answers(dest, profile, pin):
    check(dest, profile, pin)
    record = encode({"manifest": pin, "answers": hashes(answer_bytes(dest, profile))})
    write(dest / "answers.json", record)
    return sha(record)


def detach(dest, profile, pin, answer_pin, output):
    project, prompt = check(dest, profile, pin)
    require(not output.exists() and not output.is_symlink()
            and not output.resolve().is_relative_to(dest.resolve())
            and not output.resolve().is_relative_to(ROOT), "choose a separate new packet directory")
    answers = answer_bytes(dest, profile)
    record = read(dest / "answers.json")
    require(sha(record) == answer_pin and record == encode({"manifest": pin, "answers": hashes(answers)}),
            "frozen answers changed")
    blind(dest, prompt)  # Fresh random assignment, unrelated to the launch order.
    key = json.loads(read(dest / "key.json"))
    require(set(key) == {"A", "B"} and {v["condition"] for v in key.values()} == set(ARMS),
            "invalid blind map")
    packet = {"prompt.txt": prompt}
    for label, entry in key.items():
        data = answers[entry["condition"]]
        require(sha(data) == entry["sha256"], "incorrect answer hash")
        packet[label + ".txt"] = data
    verify_tree(dest / "review", packet)
    packet.update({"fixture/" + name: data for name, data in project.items()})
    packet["review-sheet.md"] = blob("evals/tier-b/form03-review-sheet.md")
    output.mkdir(mode=0o700)
    for name, data in packet.items():
        write(output / name, data)
    verify_tree(output, packet)
    return sha(encode(hashes(packet)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("prepare", "check", "freeze", "detach"))
    parser.add_argument("dest", type=Path)
    parser.add_argument("--profile", type=Path)
    parser.add_argument("--pin")
    parser.add_argument("--answer-pin")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    profile = json.loads(read(args.profile)) if args.profile else None
    if args.profile and profile is None:
        parser.error("trial requires a profile object")
    if args.step == "prepare":
        digest = prepare(args.dest, profile)
    elif args.step == "check":
        check(args.dest, profile, args.pin)
        digest = args.pin
    elif args.step == "freeze":
        digest = freeze_answers(args.dest, profile, args.pin)
    else:
        if not args.output or not args.answer_pin:
            parser.error("detachment needs --output and --answer-pin")
        digest = detach(args.dest, profile, args.pin, args.answer_pin, args.output)
    print(digest)
    print(("dry-run" if profile is None else "trial") + " staging only; Tier B NOT RUN", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"staging failed: {exc}")
