#!/usr/bin/env python3
"""Opt-in release smoke: GNU Make on real public payloads, optional Codex discovery.

Run from a checkout with v0.4.1 history. Never targets an existing user project.
The optional native probe issues no model request and does not prove activation.
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PREVIOUS = "344d9d464a8eb4d769ea1f061d3e579d230f8ab7"
NAME = "mobile-web-ui-ux-skill"
SKILLS = Path(".agents/skills")
INSTALL = SKILLS / NAME
BACKUP = SKILLS / f".{NAME}.bak"


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def snapshot(root, exclude=()):
    """Compare names, types, modes, timestamps and file bytes, including hidden paths."""
    result = {}
    for path in (root, *root.rglob("*")):
        rel = path.relative_to(root)
        if any(rel.is_relative_to(prefix) for prefix in exclude):
            continue
        check(not path.is_symlink(), f"Unexpected symlink: {rel}")
        stat = path.stat()
        digest = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        result[rel] = (stat.st_mode, stat.st_mtime_ns, digest)
    return result


def verify_payload(source, dest):
    paths = [source / name for name in ("SKILL.md", "LICENSE", "scripts/pilot-evidence.py")]
    paths.extend(p for p in (source / "references").rglob("*") if p.is_file())
    expected = {p.relative_to(source): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    actual = {p: entry[2] for p, entry in snapshot(dest).items() if entry[2] is not None}
    check(actual == expected, f"Unexpected payload paths or hashes in {dest.name}")
    links = 0
    for md in dest.rglob("*.md"):
        for link in re.findall(r'\[[^\]\n]*\]\(([^)\s]+)', md.read_text(encoding="utf-8")):
            path = link.split("#")[0].split("?")[0]
            if path and not path.startswith(("https:", "http:", "mailto:")):
                target = (md.parent / path).resolve()
                check(target.is_relative_to(dest) and target.relative_to(dest) in actual,
                      f"Broken or external local link: {md.name} -> {link}")
                links += 1
    manifest = "".join(f"{actual[p]}  {p.as_posix()}\n" for p in sorted(actual))
    print(f"{len(actual)} files; {links} local links; SHA256 {hashlib.sha256(manifest.encode()).hexdigest()}")


async def codex_discovery(tmp, control, project):
    """Query a fresh CLI with isolated homes and an uninstalled negative control."""
    home = tmp / "home"
    home.mkdir()
    (home / ".codex").mkdir()
    env = {"PATH": os.environ["PATH"], "HOME": str(home), "CODEX_HOME": str(home / ".codex")}
    for cwd in (control, project):
        subprocess.run(["git", "init", "-q"], cwd=cwd, check=True, env=env)
    proc = await asyncio.create_subprocess_exec(
        "codex", "app-server", "--stdio", "-c", "analytics.enabled=false",
        "-c", "check_for_update_on_startup=false", cwd=project, env=env,
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, limit=1024 * 1024)

    async def rpc(method, params, request_id=None):
        message = {"method": method, "params": params}
        if request_id is not None:
            message["id"] = request_id
        proc.stdin.write(json.dumps(message).encode() + b"\n")
        await proc.stdin.drain()
        while request_id is not None:
            line = await proc.stdout.readline()
            check(line, f"Codex exited before responding to {method}")
            response = json.loads(line)
            if response.get("id") == request_id:
                check("result" in response, f"Codex rejected {method}")
                return response["result"]

    try:
        info = await rpc("initialize", {"clientInfo": {"name": "install_smoke", "version": "1"}}, 1)
        await rpc("initialized", {})
        result = await rpc("skills/list", {"cwds": [str(control), str(project)], "forceReload": True}, 2)
        rows = {Path(row["cwd"]): row for row in result["data"]}
        for cwd in (control, project):
            check(not rows[cwd]["errors"], "Codex reported skill errors")
            matches = [(s["scope"], s["enabled"], Path(s["path"]))
                       for s in rows[cwd]["skills"] if s["name"] == NAME]
            expected = [] if cwd == control else [("repo", True, project / INSTALL / "SKILL.md")]
            check(matches == expected, f"Wrong discovery result in {cwd.name}")
        print(f'{info["userAgent"].split()[0]}: discovery PASS (control 0, installed 1); activation NOT RUN')
    finally:
        proc.stdin.close()
        if proc.returncode is None:
            proc.terminate()
        await proc.wait()


def smoke(tmp, codex):
    def export(directory, rev, *paths):
        data = subprocess.check_output(["git", "archive", rev, *paths], cwd=ROOT)
        subprocess.run(["tar", "-x", "-C", str(directory)], input=data, check=True)

    previous = tmp / "previous"
    previous.mkdir()
    export(previous, PREVIOUS, "Makefile", "scripts/install-skill.py",
           "SKILL.md", "LICENSE", "references", "scripts/pilot-evidence.py")
    # Exclude local edits, untracked files, credentials and build output.
    export(tmp, "HEAD", "evals/fixtures/order-dashboard")
    fixture = tmp / "evals/fixtures/order-dashboard"
    fresh = shutil.copytree(fixture, tmp / "fresh install")
    project = shutil.copytree(fixture, tmp / "order dashboard")
    (project / SKILLS / "sibling").mkdir(parents=True)
    (project / SKILLS / "sibling" / "keep.txt").write_text("untouched", encoding="utf-8")

    def make(target, expected, source=ROOT, dest=project):
        before = snapshot(dest)
        output = subprocess.check_output(["make", target, f"DEST={dest}"], cwd=source, text=True)
        check(expected in output, f"{target}: expected {expected!r}, got {output!r}")
        if target.endswith("dry-run") or target == "check-version":
            check(before == snapshot(dest), f"{target} changed the project")
            return
        after = snapshot(dest, (INSTALL, BACKUP))
        # Directory mtimes may change when adding the skill or backup.
        for path in (Path("."), SKILLS.parent, SKILLS):
            mode = after.pop(path)[0]
            if path in before:
                check(before.pop(path)[0] == mode, f"{path} mode changed")
        protected = {k: v for k, v in before.items() if not k.is_relative_to(INSTALL)
                     and not k.is_relative_to(BACKUP)}
        check(after == protected, f"{target} touched app or sibling")

    make("install-dry-run", "[dry-run] Validated", dest=fresh)
    make("install", f"Installed {NAME}", dest=fresh)
    make("check-version", "Status: UP_TO_DATE", dest=fresh)
    verify_payload(ROOT, fresh / INSTALL)
    check(not (fresh / BACKUP).exists(), "Unexpected backup after clean install")
    print("Fresh install PASS")
    make("install", f"Installed {NAME} v0.4.1", previous)
    verify_payload(previous, project / INSTALL)
    make("check-version", "Status: UPDATE_AVAILABLE")
    make("update-dry-run", "[dry-run] Update")
    make("update", f"Updated {NAME} from v0.4.1")
    make("check-version", "Status: UP_TO_DATE")
    verify_payload(ROOT, project / INSTALL)
    verify_payload(previous, project / BACKUP)
    make("rollback", f"Rolled back {NAME} to v0.4.1")
    make("check-version", "Status: UPDATE_AVAILABLE")
    verify_payload(previous, project / INSTALL)
    print("Upgrade, backup and rollback PASS; app and sibling unchanged")
    if codex:
        asyncio.run(asyncio.wait_for(codex_discovery(tmp, fixture, fresh), timeout=20))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex", action="store_true", help="probe native CLI discovery, not activation")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        smoke(Path(directory).resolve(), args.codex)
