# P06-03 · Isolated Codex Gate 2 follow-up · 2026-12-13

**Model audit: NOT RUN / activation unverified.** One live CLI launch on Linux
exited 1 with zero JSONL events. The installed fixture was unchanged at exit.
That is not a completed read-only audit. Do not close Gate 2 or infer that a
model saw the skill, produced an answer or used no quota.

## Scope and observations

The [probe](../../scripts/tests/smoke_runtime_activation.py) ran from clean
revision `548a9bf9be0c42171edbfa651c6930fbc59248dc`, skill v0.5.0,
Codex CLI `0.172.0-alpha.2`. Each run prepared a disposable copy of the
[tracked orders fixture](../../evals/fixtures/order-dashboard). No consumer
project, Windows session, browser or second runtime was involved.

| Check | Observation |
| --- | --- |
| Installation | 30/30 payload files matched; 61 local links resolved. Manifest SHA-256: `a996b6aa68c90d1fb6d42856f01830b6e278337aa7b1655ae2fc01150032cd70`. |
| Offline checks | One positive mock, 13 negative controls, and an intentional edit detected. Not live evidence. |
| Prerequisites | CLI advertised an existing ChatGPT login; option help succeeded. The duplicate skill and personal instruction checks were clear. Login status alone does not prove a working model session. |
| Live attempt | One ephemeral, read-only invocation, approvals set to never, 180-second bound. No complete turn or qualifying reads were observed. The before/after snapshot matched, including hidden files, modes, modification times and bytes. |
| Startup triage | Zero-event diagnostics matched generic filesystem and startup markers. Access checks in the same execution context reported a readable but non-writable CLI home. The temporary HOME and fixture were writable. This is a possible startup constraint, **not** proof of which resource failed. |

No credential files were inspected or copied. No login, trust, permission or
configuration change was attempted. Raw CLI diagnostics and model output are not
part of this evidence. See the [original attempt and verification contract](runtime-activation.md)
for why [native discovery](installation-smoke.md) does not count as activation.

## Expected file digests, not model-read evidence

These are fixture preparation checks only. The live verifier must independently
observe matching reads in one successful turn.

| Installed fixture path | Expected SHA-256 |
| --- | --- |
| `.agents/skills/mobile-web-ui-ux-skill/SKILL.md` | `5b28918c175114da9cb6d12b204a10034a5cbd6428c8763a72508008bdbb5438` |
| `.agents/skills/mobile-web-ui-ux-skill/references/decisions/data-display.md` | `4a622972c0d3545ff4ad498f38e9c2bc96d7b51477a9a4fbce7e5b125589ccd2` |
| `src/main.jsx` | `5c92bf9befa72c07b686741328428c17af9ea404be8f2b32a959951d0877c10c` |

## Handoff to an authorized isolated runner

Use a clean Linux checkout with Git, tar, Python 3.9+ and the intended Codex
CLI. First run the offline control and an access check. The latter reports
booleans only and does not open any CLI state files.

```bash
set -eu
test -z "$(git status --porcelain)"
git rev-parse HEAD
python3 -B scripts/tests/smoke_runtime_activation.py
python3 -B - <<'PY'
import os
from pathlib import Path
home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).resolve()
print("CLI home searchable:", os.access(home, os.X_OK))
print("CLI home writable:", os.access(home, os.W_OK))
PY
```

If the host is restricted, stop there. Use a separately approved disposable
runner whose **own existing** ChatGPT login and normal CLI state directory are
usable. Do not copy a login, inject API keys, edit permissions, turn off the
sandbox or use a private project as a workaround.

Only with authorization for one quota-consuming call on that runner:

```bash
python3 -B scripts/tests/smoke_runtime_activation.py --live
```

Require exit 0, the three observed project-relative digests, a subsequent
non-empty answer in the same clean turn, and an unchanged snapshot. Keep only
the sanitized summary and source revision. Any unmet condition stays unverified;
do not retry in a loop, save raw traces, or substitute offline controls for
activation. A successful explicit invocation still cannot establish automatic
routing, UX quality or a second runtime.
