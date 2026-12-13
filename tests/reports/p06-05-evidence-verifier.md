# P06-05: current-run evidence coverage

This is an inventory, **not** a passing run. The [gate policy](../../docs/mobile-task-acceptance.md#current-evidence-gate-policy)
requires zero skips across the full suite and named acceptance outcomes. Contrary to
the earlier [P06-05 gap note](../../docs/phases/p06-distribution-quality-scaling.md#p06-05--ci-gồm-metadata-content-lint-và-eval-smoke),
the verifier already checked both summary and nested skips, including a baseline outside
the named set. A missing test is different: a filtered report can omit a title without
recording a skip.

## Newly required Chromium outcomes

| Contract and owning spec | Exact title, with alternatives in braces | Evidence |
| --- | --- | --- |
| [Dashboard](../../evals/scenarios/dashboard.md) · [orders](../task-ux/order.spec.cjs) | `direct detail link, missing order, and desktop navigation remain available` | Direct detail fallback and desktop route |
| [Desktop preservation](task-ux-evidence.md) · [orders](../task-ux/order.spec.cjs) | `resizing from mobile to desktop closes navigation` | Menu dismissal and desktop navigation after resize |
| [Navigation](../../evals/scenarios/navigation.md) · [routes](../task-ux/navigation.spec.cjs) | `navigation direct links refresh and local role guards at {320,390}px` | Separate `ux-evidence` records; the existing unsuffixed title is 1280px only |
| [PWA matrix](../../evals/results/pwa-device-matrix.md) · [PWA](../task-ux/pwa-browser.spec.cjs) | `PWA mobile focus in {tab,mock standalone} at {320,375,390,430}px` | One `pwa-mobile` JSON per mode and viewport, same SHA/run, emulation flag and five focus states |

At input revision `5ce9c0f`, Playwright discovery listed 148 cases. The
[verifier's title map](../task-ux/verify-evidence.py) now matches 139 distinct cases
(127 prior + 12 above). Nine baseline observations remain unpinned by name but
cannot be skipped. No total-count assertion excludes additional passing tests.

The [rejection probes](../task-ux/check-evidence-rejections.py) start from a verified
full run, remove each new outcome in turn, and change identity or measurements on
copies only. The build, browser and invocation are each checked for both source and
run mismatches. Use the same five CLI arguments as the verifier. Listing tests,
running a focused subset or passing emulation does not establish a full-suite pass,
physical-device results or branch protection.

## Cloud check, 2026-12-13

Tested clean revision `095c9ed5d83fdb8f0c8cfe7dff3a06f3aedb9089` in run
`p06-05-cloud-1797154648`. Debian 13, Node 24.24.0, npm 11.21.3,
Python 3.12.16, Playwright 1.64.1, Linux Chromium headless shell 156.0.8078.4,
default runner font configuration. This was local fixture automation on a cloud
runner, not GitHub Actions.

- Structure, 36 tooling tests, 3 preflight tests and all 11 builds passed.
  All 12 newly required outcomes passed in the recorded browser report.
- **Full suite failed:** 104 passed, 44 failed, 0 skipped. The verifier rejected
  the run. The [full rejection script](../task-ux/check-evidence-rejections.py)
  correctly refused to start without a passing run. It has **not** passed end to end here.
- 43 exact-image checks differed. As a control, two cases reproduced identical
  mismatch counts at the unchanged base `5ce9c0f`: Orders 320 (6,470 pixels)
  and Comparison 320 (4,786 pixels). Check runner rendering parity before
  diagnosing a product regression. No baseline was regenerated.
- The comparison keyboard-focus contrast check failed. A separate three-run
  repeat passed once and failed twice on clipping or overlap. This is intermittent,
  not resolved. Do not discard the failed runs.
- Separate diagnostic: on copies of the failing report, compare the verifier's
  errors before and after **one** change at a time. Each of 12 omissions, 3
  provenance changes and 7 missing/invalid PWA records produced the expected
  additional error. Original errors remained. This does not replace the full gate.

## Replay on a clean Linux checkout

Use Bash from the repository root, with loopback ports 4173–4187 free. Use the
lockfile's Chromium headless shell via `PLAYWRIGHT_BROWSERS_PATH`, or install it
once with `tests/task-ux/node_modules/.bin/playwright install chromium --only-shell`
after installing dependencies. Keep each run directory separate, including
failed runs. The commands deliberately keep checking the report after a browser
failure, but never turn that failure into a success.

```bash
set -euo pipefail
test -z "$(git status --porcelain)"
export SHA="$(git rev-parse HEAD)" RUN_ID="p06-05-cloud-$(date -u +%s)"
out="$(mktemp -d)"
echo "Evidence: $out"
export TASK_UX_RESULTS="$out/test-results.json" TASK_UX_ARTIFACTS="$out/artifacts"
export TASK_UX_SCREENSHOTS="$out/screenshots"
python3 -B scripts/validate_skill.py
python3 -B -m unittest discover -s scripts/tests -p 'test_*.py' -q
python3 -B -m unittest discover -s evals/tier-b -p 'test_*.py' -q
python3 -B -c "import runpy; print(*runpy.run_path('tests/task-ux/collect-build-results.py')['PROJECTS'], 'tests/task-ux', sep='\n')" |
  xargs -n 1 -P 3 npm ci --ignore-scripts --no-audit --no-fund --prefer-offline --prefix
id_args=(--sha "$SHA" --run-id "$RUN_ID")
stamp=(--results "$TASK_UX_RESULTS" --manifest "$out/run-manifest.json" "${id_args[@]}")
check=(--build-results "$out/build-results.json" --test-results "$TASK_UX_RESULTS"
       --run-manifest "$out/run-manifest.json" "${id_args[@]}")
python3 -B tests/task-ux/collect-build-results.py --build-local --output "$out/build-results.json" "${id_args[@]}"
test -z "$(git status --porcelain)"
python3 -B tests/task-ux/stamp-test-results.py --begin "${stamp[@]}"
browser_rc=0
(cd tests/task-ux && node_modules/.bin/playwright test) || browser_rc=$?
python3 -B tests/task-ux/stamp-test-results.py "${stamp[@]}"
python3 -B tests/task-ux/verify-evidence.py "${check[@]}"
test "$browser_rc" = 0
python3 -B tests/task-ux/check-evidence-rejections.py "${check[@]}"
test -z "$(git status --porcelain)"
```

For discovery only, run `node_modules/.bin/playwright test --list --reporter=list`
from `tests/task-ux`. For a focused repeat, use the same directory and fresh
output paths with `node_modules/.bin/playwright test --grep 'rendered contrast matrix comparison' --repeat-each=3`.
Never submit either diagnostic as full evidence.
