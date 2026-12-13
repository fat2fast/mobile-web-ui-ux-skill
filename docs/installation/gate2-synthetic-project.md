# Gate 2 · Synthetic dispatch queue preflight

**Offline checks passed. Model invocation NOT RUN; activation unverified.**
The normal cloud CLI state directory was searchable but not writable. The
[earlier startup constraint](codex-gate2-isolated-261213.md) remained, so this
check stopped before login status or model execution. No sign-in, copied CLI
state, API keys, changed permissions or replacement authentication directory.
This does not diagnose the earlier exit or establish a working login.

## Scope

On 2026-12-13, Linux x86_64, Python 3.12.16, Git 2.56.1. The
[fixture revision](https://github.com/fat2fast/mobile-web-ui-ux-skill/commit/4e1a220b955b56aa96a0a531a52fc728ba3d5dff)
adds a small [JSX view](../../examples/gate2-order-triage/src/main.jsx) and
[stylesheet](../../examples/gate2-order-triage/src/style.css) to
[4e25707](https://github.com/fat2fast/mobile-web-ui-ux-skill/commit/4e2570733d4023a3156ccf4e8f572d6ad2587943).
It is a **source-only** sample, not a built app, consumer project or browser
test. No package installation or server is needed. Three invented pickup
orders exercise single-order triage. Two share the same status but only one
allows follow-up. The wide table and short buttons are intentional audit
inputs, not recommended production patterns.

Only the fixture, skill payload, installer and two test helpers were needed.
The cloud checkout contained those verified blobs, not a full repository.
An initial archive reported an unrelated missing object in that partial
checkout. The recorded verification below reads only the listed Git blobs,
not an archive. It installs v0.5.0 inside a fresh temporary Git project,
checks the original source snapshot, and runs mock detection on a second
temporary copy. Both are discarded.

- **Installation:** 30/30 files matched, 61 local links resolved. Manifest
  SHA-256: `a996b6aa68c90d1fb6d42856f01830b6e278337aa7b1655ae2fc01150032cd70`.
- **Offline verifier:** 1 positive control accepted, 13 negative controls
  rejected. A deliberate CSS edit on the control copy was detected.
  The primary project's snapshot stayed unchanged, including hidden paths,
  modes, modification times and file hashes. This was **not** a live audit.
- **CLI precondition:** the access check used the normal execution context,
  not an elevated one, and did not read any state files.

| Project-relative path | Expected SHA-256, not evidence of a model read |
|---|---|
| `.agents/skills/mobile-web-ui-ux-skill/SKILL.md` | `5b28918c175114da9cb6d12b204a10034a5cbd6428c8763a72508008bdbb5438` |
| `.agents/skills/mobile-web-ui-ux-skill/references/decisions/data-display.md` | `4a622972c0d3545ff4ad498f38e9c2bc96d7b51477a9a4fbce7e5b125589ccd2` |
| `src/main.jsx` | `1a94fb198a45c516949af1a2ceb672f3cba094b6247870a629a37afe93965068` |
| `src/style.css` | `10491c583c28dc19acced2f08fc76f91f2d0b98ea817e7c7077273e3cbcf898b` |

## Reproduce offline

From the clean fixture revision or an unchanged successor, run the following
in a disposable Linux environment. No model command or personal project path
is accepted. This uses the [existing mock verifier](../../scripts/tests/smoke_runtime_activation.py)
and [installer checks](../../scripts/tests/smoke_install.py), with the new
sample instead of the original dashboard.

~~~bash
git rev-parse HEAD
python3 -IB - <<'PY'
from hashlib import sha256
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import subprocess, sys

sys.path.insert(0, str(Path("scripts/tests").resolve()))
import smoke_runtime_activation as probe
from smoke_install import verify_payload

fixture = "examples/gate2-order-triage"
with TemporaryDirectory() as directory:
    root = Path(directory).resolve()
    source = root / "source"
    source.mkdir()
    paths = [fixture, "SKILL.md", "LICENSE", "references",
             "scripts/install-skill.py", "scripts/pilot-evidence.py"]
    # Only materialize named blobs, never other projects or untracked files.
    entries = subprocess.check_output(["git", "ls-tree", "-rz", "HEAD", "--", *paths])
    for entry in entries.rstrip(b"\0").split(b"\0"):
        header, name = entry.decode().split("\t", 1)
        mode, kind, oid = header.split()
        probe.check(mode in ("100644", "100755") and kind == "blob", "Non-file entry")
        path = source / name
        probe.check(path.resolve().is_relative_to(source), "Path outside source")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(subprocess.check_output(["git", "cat-file", "blob", oid]))
    project = copytree(source / fixture, root / "audit")
    subprocess.run(["git", "init", "-q", "--template="], cwd=project, check=True)
    app = probe.snapshot(project / "src")
    subprocess.run([sys.executable, "-B", "scripts/install-skill.py",
                    "--project", str(project)], cwd=source, check=True, stdout=subprocess.PIPE)
    probe.check(app == probe.snapshot(project / "src"), "Application changed on install")
    verify_payload(source, project / probe.INSTALL)
    before = probe.snapshot(project)
    for path in (*probe.REQUIRED, Path("src/style.css")):
        print(sha256((project / path).read_bytes()).hexdigest(), path)
    # The edit detector intentionally changes CSS only on a second disposable copy.
    probe.offline(copytree(project, root / "control"))
    probe.check(before == probe.snapshot(project), "Primary snapshot changed")
    print("Primary offline snapshot unchanged; model NOT RUN")
PY
~~~

## What would count next

Follow the [isolated runner prerequisites](codex-gate2-isolated-261213.md#handoff-to-an-authorized-isolated-runner)
and [live evidence contract](runtime-activation.md#what-counts). A restricted
runner must stop. The default probe still targets the original dashboard.
To target this sample in a **separately approved** session, set the probe's
in-memory `FIXTURE` constant to `"examples/gate2-order-triage"` before its
`prepare` step on a complete clean checkout. Keep the prompt and verifier
unchanged. Require a successful turn with three matching reads (skill,
data-display guidance and JSX), followed by a non-empty answer and an
unchanged audit snapshot. The CSS hash is extra preparation evidence.
Do not count this rehearsal as CLI discovery, runtime activation, automatic
routing, a usability result or release approval.
