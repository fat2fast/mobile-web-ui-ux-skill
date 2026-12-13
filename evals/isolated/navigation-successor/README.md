# Scenario C2 · isolated navigation successor

**Result (2026-12-13): 5/5 source checks and 6/6 browser rows passed.**
Both throwaway projects use the corrected task editor. This controls the stale-error difference in [Scenario C](../../scenarios/navigation.md) **only in C2**. The original [parity finding](../../../tests/reports/navigation-contract-parity.md) remains open. Do not substitute these results for historical evidence, a reviewed release gate or a skill comparison.

## What is matched

[Pair builder](pair.cjs) materializes two new projects in a temporary directory from the synthetic fixtures at `4e2570733d4023a3156ccf4e8f572d6ad2587943`. It copies a single reviewed entry page, app (including role checks, route/history handling, editor and validation) and synthetic two-task registry to both. Only the navigation JSX and CSS vary:

- **menu:** all mobile destinations under Open navigation.
- **direct:** Overview and Tasks exposed, other links under More destinations, stronger mobile current-link styling.

This is a comparison of those **bundles**, not an estimate of a single design effect. Both sides keep the desktop sidebar. The replay uses navigation links rather than the common in-content Tasks shortcut.

| Staged source | menu SHA-256 | direct SHA-256 |
| --- | --- | --- |
| `src/main.jsx` | `755516eb89b67caf6151c89c6cbcf24cf78b7e44e66db79798df6adea54d740d` | `755516eb89b67caf6151c89c6cbcf24cf78b7e44e66db79798df6adea54d740d` |
| `src/navigation-data.js` | `c7b0f7eae4ef78216f6ec72cb863b3776d61985bc008fd2412474e8382d7581c` | `c7b0f7eae4ef78216f6ec72cb863b3776d61985bc008fd2412474e8382d7581c` |

The builder checks every file against a fixed digest, compares all shared bytes directly and rejects unexpected source files **before** building. [Negative controls](verify.cjs) independently demonstrate rejection of one-sided data drift, the same stale editor on both sides, identical navigation in both arms and an extra module. Do not refresh these pins just to make a test pass.

## Reproduce in a disposable checkout

Use an LF checkout, Node 24 and the committed dependency locks. From the repository root:

```sh
set -eu
lab=evals/isolated/navigation-successor
node --test "$lab/verify.cjs"
npm --prefix evals/fixtures/navigation ci --ignore-scripts
(cd tests/task-ux && npm ci --ignore-scripts && npx playwright install chromium)
node --test "$lab/replay.cjs"
```

Only dependency setup needs downloads on a cold machine. [Replay](replay.cjs) builds both temporary roots with one toolchain, without fixture Vite configs or env files. Each preview binds only to 127.0.0.1 on an OS-assigned port. Browser contexts are fresh per row, block service workers and reject off-origin page requests. The runner closes previews and removes temporary projects on completion. No customer checkout, credentials, live service, persisted profile or real-device access is needed.

## Matched observations

| Project | 320 × 844 touch | 390 × 844 touch | 1280 × 844 desktop |
| --- | --- | --- | --- |
| menu | pass | pass | pass |
| direct | pass | pass | pass |

- On both sides, editor/viewer menus exposed the expected 12/10 link targets. Checked current links, keyboard open/Escape/focus return, Tab/Enter to Documents and menu closure on resize for mobile; used the sidebar for desktop. No document overflow at sampled states.
- Each row exercised Overview → Tasks, mixed-case task search, detail, Cancel, invalid Save, correction and Save. Empty title retained focus; whitespace retained the error. Nonblank text removed the stale alert and error association **before** save. The title `  Bàn giao — North  ` kept its outer spaces and Done status. Back restored the exact list URL and search, then Overview.
- Direct viewer Billing/Admin/edit restrictions survived reload. Viewer recovery retained role, a direct editor save returned to detail, reload reset the in-memory record, and an unknown task recovered to Tasks. These are local route checks, not production authorization.

Cloud Linux, Node 24.24.0, npm 11.21.3, cached lock-matched dependencies, Vite 7.3.7, Playwright 1.64.1, Chromium headless shell 156.0.8078.4. Two builds; six browser subtests plus one parent test (Node reports 7 passes), no skips. Browser replay SHA-256 `d560657f15869a2b41de2d3e4816d20cc87959e63d911d830f363b84d1f1f8b3`.

This standalone emulation does not test physical iOS/Android, assistive tech, every landing, task speed, real user preference or model behavior. No snapshot, CI title, evidence threshold or original fixture is changed.
