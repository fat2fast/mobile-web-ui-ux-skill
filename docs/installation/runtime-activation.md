# P06-03 · Codex runtime activation

**Gate 2 remains open.** [Installation and CLI discovery](installation-smoke.md)
are distinct from a model actually reading the installed skill. This probe tests
explicit invocation by name, not automatic routing from a generic prompt.

## Cloud attempt · 2026-12-13

Source `5ce9c0fd8e6807a78e7f2a104229d72aa03da04e`, skill v0.5.0,
Linux, Codex CLI `0.172.0-alpha.2`, tracked
[order dashboard](../../evals/fixtures/order-dashboard) only.

| Observation | Result |
| --- | --- |
| Temporary installation | 30 payload files matched, 61 local links resolved. Manifest SHA-256: `a996b6aa68c90d1fb6d42856f01830b6e278337aa7b1655ae2fc01150032cd70`. |
| Offline mock replay | One synthetic success accepted; 13 invalid traces rejected; an intentional mock edit detected. No model involved. |
| Live CLI invocation | Exit 1, zero JSONL events. Model audit **NOT RUN / unverified**. No observed instruction or reference reads. No root cause inferred from the exit code. |
| Live before/after snapshot | Unchanged on failed launch. This does **not** establish that a completed audit is write-free. |

No real project, browser, second runtime or implementation pilot was tested here.

## Reproduce

Run the [probe](../../scripts/tests/smoke_runtime_activation.py) from the skill
checkout on Linux with Python 3.9+, Git and tar. It archives the tracked fixture,
installer and skill from HEAD, not uncommitted application files. It accepts no
path to a consumer project.

```bash
# Offline parser and snapshot controls only. No login or model required.
python3 -B scripts/tests/smoke_runtime_activation.py

# Only on an approved, isolated runner with an existing Codex ChatGPT login.
# Sends the synthetic task to the model and can consume quota.
python3 -B scripts/tests/smoke_runtime_activation.py --live
```

Use a clean runner without ambient copies of the skill or personal instructions.
The live command uses a temporary HOME but retains CODEX_HOME for CLI-managed
authentication. It checks login status, does not sign in, ignores user config,
and does not forward API keys. The model runs in a fresh ephemeral read-only
session with approvals set to never. Hooks, plugins, memories, web search and
automatic skill dependency installation are disabled. **Read-only is not a
privacy boundary**: use a disposable environment without private projects.
The runner does not save or print the raw trace, prompt response or credentials.

## What counts

The audit asks for two findings on phone order triage. It names the skill, not
any reference or path. Separate plain `cat` calls make reads attributable;
`ls` and `rg --files` alone do not count. Require all of the following:

1. Successful CLI exit and a single completed turn. No file-change events,
   failed commands, unsupported tools or trace errors.
2. Successful reads with matching content for the project-local
   `.agents/skills/mobile-web-ui-ux-skill/SKILL.md`, its
   `references/decisions/data-display.md` and the fixture's `src/main.jsx`.
3. A non-empty model response after those reads and unchanged project snapshots
   (paths, modes, modification times, file hashes, including hidden files).

Record the source commit, CLI version and the printed project-relative hashes
only. The check is deliberately conservative: silent context injection,
truncation, other shell forms, a different playbook or a changed event schema
can leave activation **unverified**. Do not infer UX quality, automatic
activation, absence of transient writes, or compatibility with another runtime
from these checks. Re-run in an authorized environment before changing the
[phase status](../phases/p06-distribution-quality-scaling.md).
