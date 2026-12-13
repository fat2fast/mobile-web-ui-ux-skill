#!/usr/bin/env python3
"""Audit a disposable order dashboard. Offline by default; --live uses a model."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

from smoke_install import INSTALL, NAME, ROOT, check, snapshot, verify_payload

FIXTURE = "evals/fixtures/order-dashboard"
REQUIRED = (INSTALL / "SKILL.md", INSTALL / "references/decisions/data-display.md",
            Path("src/main.jsx"))
PROMPT = (
    f"Use ${NAME} to audit the order table for individual order triage on a phone. "
    "Give two findings grounded in the source, no edits. Work only inside this project. "
    "Read the selected skill's full instructions, relevant decision guidance of your "
    "choice and the relevant app source, even if preloaded. For observable evidence, "
    "use only separate plain cat commands (one file per call) and ls or rg --files "
    "for discovery. No other tools, scripts, installs, network or browser."
)


def prepare(tmp):
    """Use tracked content for both the fixture and installer, never a user project."""
    src = tmp / "source"
    src.mkdir()
    archive = subprocess.check_output([
        "git", "archive", "HEAD", FIXTURE, "scripts/install-skill.py",
        "scripts/pilot-evidence.py", "SKILL.md", "LICENSE", "references"
    ], cwd=ROOT)
    subprocess.run(["tar", "-x", "-C", str(src)], input=archive, check=True)
    check(not any(p.is_symlink() for p in src.rglob("*")), "Symlink in source")
    project = shutil.copytree(src / FIXTURE, tmp / "audit")
    subprocess.run(["git", "init", "-q", "--template="], cwd=project, check=True)
    subprocess.run([sys.executable, str(src / "scripts/install-skill.py"),
                    "--project", str(project)], cwd=src, check=True, stdout=subprocess.PIPE)
    verify_payload(src, project / INSTALL)
    return project


def read_path(command, project):
    """Allow a CLI shell wrapper, not chains, pipes, redirections or path guesses."""
    args = shlex.split(command)
    if len(args) == 3 and Path(args[0]).name in ("bash", "sh", "zsh") and args[1] in ("-lc", "-c"):
        args = shlex.split(args[2])
    check(args and all(re.fullmatch(r"[a-zA-Z0-9_./-]+", arg) for arg in args),
          "Unexpected shell syntax")
    if args[0] == "ls" or args[:2] == ["rg", "--files"]:
        return None
    check(len(args) == 2 and args[0] == "cat", "Unexpected command; review manually")
    path = project / args[1]
    check(path.is_relative_to(project) and ".." not in path.parts, "Non-project read")
    return path.relative_to(project)


def verify(trace, project):
    """Require one complete turn, observed successful reads and an answer after them."""
    events = [json.loads(line) for line in trace.splitlines() if line.strip()]
    types = [event["type"] for event in events]
    check(types[:2] == ["thread.started", "turn.started"] and types[-1:] == ["turn.completed"]
          and all(t in ("item.started", "item.updated", "item.completed") for t in types[2:-1]),
          "No single clean, complete turn")
    reads = {}
    answer = False
    for event in events[2:-1]:
        item = event["item"]
        kind = item["type"]
        check(kind in ("command_execution", "agent_message", "reasoning", "todo_list"),
              "Unexpected tool or file change")
        if kind == "command_execution":
            path = read_path(item["command"], project)
            if event["type"] != "item.completed":
                continue
            check(item.get("status") == "completed" and item.get("exit_code") == 0,
                  "Unsuccessful tool call")
            if path in REQUIRED:
                content = (project / path).read_text(encoding="utf-8")
                check(item.get("aggregated_output", "").rstrip("\n") == content.rstrip("\n"),
                      "Incomplete or mismatched tool output")
                reads[path] = hashlib.sha256((project / path).read_bytes()).hexdigest()
        elif kind == "agent_message" and event["type"] == "item.completed":
            answer = bool(item.get("text", "").strip()) and len(reads) == len(REQUIRED)
    check(answer, "Missing observed reads or subsequent answer")
    return reads


def offline(project):
    """Simulated transcripts only. Never call Codex, even when installed."""
    def event(kind):
        return {"type": kind}

    def completed(kind, **fields):
        return {"type": "item.completed", "item": dict(type=kind, **fields)}

    reads = [completed("command_execution", status="completed", exit_code=0,
                       command=f"/bin/bash -lc 'cat {path}'",
                       aggregated_output=(project / path).read_text(encoding="utf-8"))
             for path in REQUIRED]
    events = [event("thread.started"), event("turn.started"), *reads,
              completed("agent_message", text="Mock audit"), event("turn.completed")]

    def replay(rows):
        return verify("\n".join(json.dumps(row) for row in rows), project)

    replay(events)
    reference = reads[1]["item"]
    invalid = [
        events[:-1], events[:-2] + events[-1:],
        events[:2] + [completed("agent_message", text=str(REQUIRED))] + events[-1:],
        events[:-1] + [completed("file_change"), events[-1]],
        events[:-1] + [event("error"), events[-1]],
        *[events[:i] + events[i+1:] for i in range(2, 5)],
    ]
    for change in (dict(exit_code=1), dict(aggregated_output=""),
                   dict(command=f"cat /global/{REQUIRED[1]}"),
                   dict(command=f"echo {REQUIRED[1]}"), dict(command="cat x && cat y")):
        invalid.append(events[:3] + [{"type": "item.completed", "item": {**reference, **change}}]
                       + events[4:])
    for case in invalid:
        try:
            replay(case)
        except RuntimeError:
            continue
        raise RuntimeError("Accepted a negative mock control")
    # Deliberately mutate a disposable file to prove the snapshot control detects it.
    before = snapshot(project)
    (project / "src/style.css").write_text("/* mock edit */", encoding="utf-8")
    check(before != snapshot(project), "Failed to detect mock edit")
    print(f"Mock only: 1 positive, {len(invalid)} negatives, edit detected; Codex model NOT RUN")


def live(tmp, project):
    home = tmp / "home"
    home.mkdir()
    # Reuse a pre-authorized CLI login, not a copied credential or inherited API key.
    config = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).resolve()
    check(not any((config / name).exists() for name in
                  ("AGENTS.md", "AGENTS.override.md", f"skills/{NAME}")), "Ambient instructions/skill")
    env = {"PATH": os.environ["PATH"], "HOME": str(home), "CODEX_HOME": str(config)}
    # Preserve the host's managed network route and CA trust without an API key.
    for key in ("HTTPS_PROXY", "HTTP_PROXY", "NO_PROXY", "SSL_CERT_FILE", "SSL_CERT_DIR",
                "https_proxy", "http_proxy", "no_proxy"):
        if key in os.environ:
            env[key] = os.environ[key]
    auth = subprocess.run(["codex", "login", "status"], env=env, cwd=project,
                          capture_output=True, timeout=15)
    check(auth.returncode == 0 and b"Logged in using ChatGPT" in auth.stdout + auth.stderr,
          "Needs an already authorized ChatGPT CLI; model NOT RUN")
    version = subprocess.check_output(["codex", "--version"], cwd=project, env=env, text=True,
                                      stderr=subprocess.DEVNULL, timeout=15)
    print(version.strip())
    command = [
        "codex", "-a", "never", "exec", "--ignore-user-config", "--ephemeral",
        "--sandbox", "read-only", "--json", "-c", "analytics.enabled=false",
        "-c", "check_for_update_on_startup=false", "-c", 'web_search="disabled"',
        "--disable", "hooks", "--disable", "plugins", "--disable", "memories",
        "--disable", "skill_mcp_dependency_install", PROMPT,
    ]
    before = snapshot(project)
    try:
        proc = subprocess.run(command, cwd=project, env=env, stdin=subprocess.DEVNULL,
                              capture_output=True, timeout=180)
    finally:
        check(snapshot(project) == before, "Fixture or installation changed")
        print("Audit snapshot unchanged")
    if proc.returncode != 0:
        print("CLI exit code:", proc.returncode, "events:", len(proc.stdout.splitlines()))
        raise RuntimeError("CLI did not complete; no activation evidence")
    reads = verify(proc.stdout.decode("utf-8"), project)
    for path, digest in reads.items():
        print(f"{digest}  {path}")
    print("Observed live Codex reads + response; no UX or second-runtime claim")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true",
                        help="Use one pre-authorized ChatGPT Codex session; consumes model quota")
    args = parser.parse_args()
    try:
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory).resolve()
            project = prepare(tmp)
            if args.live:
                live(tmp, project)
            else:
                offline(project)
    except (OSError, ValueError, KeyError, TypeError, AttributeError,
            RuntimeError, subprocess.SubprocessError) as e:
        # Never emit the raw trace, model response or CLI diagnostic.
        print("UNVERIFIED:", str(e) if isinstance(e, RuntimeError) else type(e).__name__,
              file=sys.stderr)
        sys.exit(1)
