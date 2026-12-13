# Reproducing Chromium visuals and comparison keyboard focus

Two failures had different causes. This report covers the Linux cloud fixtures,
not a device review, a new approval of screenshots, or a GitHub Actions run.

## Verified 2026-12-13

Clean [code revision](https://github.com/fat2fast/mobile-web-ui-ux-skill/commit/3e2904ac3d2c113a4b20059dc011b8a1f7758acf)
`3e2904ac3d2c113a4b20059dc011b8a1f7758acf` based on `3c2b0cb`.
Debian 13, Node 24.24.0, npm 11.21.3, Python 3.12.16, Playwright 1.64.1,
Chromium headless shell 156.0.8078.4 and Fontconfig RGB.

- `profile-cloud-1797155421` (09:51:02 UTC): **154/154** passed, zero
  skipped, flaky or unexpected. All 43 current images matched their registered
  SHA-256 exactly. Structure, 36 tooling tests, 3 preflight tests, 11 builds,
  the [verifier](../task-ux/verify-evidence.py) and its
  [rejection probes](../task-ux/check-evidence-rejections.py) passed.
- `repro-focused-1797155461`: **8/8** passed across four repeats of the
  keyboard journey and the unmodified comparison contrast check. Both runs
  used one worker and independent fresh outputs. The focused run started only
  the candidate servers on ports 4177 and 4178.
- Results apply to that revision's verifier, not to changes in other branches.
  Run artifacts stayed temporary. Byte agreement does not supply missing
  [independent approval provenance](phase-04-image-review-r2.md).

## What changed

- **Rendering environment.** The pinned [DejaVu webfonts](../task-ux/visual-fonts.cjs)
  and Chromium 156 alone did not reproduce the [reviewed PNG bytes](../task-ux/visual-baselines.json).
  Debian's default Fontconfig setting was `rgba=5` (none). At `5ce9c0f` and
  `095c9ed`, Orders 320 and Comparison 320 differed by 6,470 and 4,786 pixels,
  respectively. The latter run failed all 43 image comparisons. With the same
  control sources at `7e84e49`, changing only the runner's subpixel order to
  RGB reproduced both controls exactly. The [opt-in profile](../task-ux/linux-rgb.conf)
  inherits system fonts and changes that property only in the process using it.
  No image, registry entry, tolerance, retry or workflow changed.
- **Real keyboard defect.** RGB did not resolve comparison focus. At 390px,
  four of eight rapid keyboard traversals still left the Starter control obscured
  after 24 further animation frames. In one case its x bounds were −59…43px;
  the sticky label ended at 153px and the center was not a hit. Setting scroll
  padding alone did not consistently reveal every action. The [candidate](../../evals/implementations/task-first/comparison-table/src/main.jsx)
  now reveals keyboard targets immediately at the nearest edge, accounting for
  the [sticky column and ring](../../evals/implementations/task-first/comparison-table/src/style.css).
  Pointer swipes keep their native behavior.
- **Regression.** The [keyboard check](../task-ux/comparison.spec.cjs) failed on
  the original Standard button at 320px. At 320 and 390px it now traverses
  the 24 metric cells, tabs to all four buttons and reverses to Starter, checks
  each focus ring against the label and scrollport, measures the rendered edge,
  and presses Enter to verify the selection. It does not wait out or disable
  animations to hide clipping.

## Clean replay

Use Bash on Linux with Fontconfig, Node and Python, starting from the repository
root. Keep loopback ports 4173–4187 free. Use the lockfile's Chromium headless
shell with its OS dependencies; if it is already cached, export the matching
`PLAYWRIGHT_BROWSERS_PATH` before running. The subshell scopes the font profile
to this run. Do **not** install this profile system-wide.

```bash
(
set -euo pipefail
test -z "$(git status --porcelain)"
export SHA="$(git rev-parse HEAD)" RUN_ID="profile-cloud-$(date -u +%s)"
export FONTCONFIG_FILE="$PWD/tests/task-ux/linux-rgb.conf"
test "$(fc-match -f '%{rgba}' Arial)" = 1
out="$(mktemp -d)"
echo "Evidence for $SHA / $RUN_ID: $out"
export TASK_UX_RESULTS="$out/test-results.json" TASK_UX_ARTIFACTS="$out/artifacts"
export TASK_UX_SCREENSHOTS="$out/screenshots"
python3 -B scripts/validate_skill.py
python3 -B -m unittest discover -s scripts/tests -p 'test_*.py' -q
python3 -B -m unittest discover -s evals/tier-b -p 'test_*.py' -q
python3 -B -c "import runpy; print(*runpy.run_path('tests/task-ux/collect-build-results.py')['PROJECTS'], 'tests/task-ux', sep='\n')" |
  xargs -n 1 -P 3 npm ci --ignore-scripts --no-audit --no-fund --prefer-offline --prefix
# First use only, if the pinned shell is not already installed:
# tests/task-ux/node_modules/.bin/playwright install chromium --only-shell
identity=(--sha "$SHA" --run-id "$RUN_ID")
stamp=(--results "$TASK_UX_RESULTS" --manifest "$out/run-manifest.json" "${identity[@]}")
check=(--build-results "$out/build-results.json" --test-results "$TASK_UX_RESULTS"
       --run-manifest "$out/run-manifest.json" "${identity[@]}")
python3 -B tests/task-ux/collect-build-results.py --build-local --output "$out/build-results.json" "${identity[@]}"
test -z "$(git status --porcelain)"
python3 -B tests/task-ux/stamp-test-results.py --begin "${stamp[@]}"
(cd tests/task-ux && node_modules/.bin/playwright test)
python3 -B tests/task-ux/stamp-test-results.py "${stamp[@]}"
python3 -B tests/task-ux/verify-evidence.py "${check[@]}"
python3 -B tests/task-ux/check-evidence-rejections.py "${check[@]}"
test -z "$(git status --porcelain)"
)
```

For the focused stress check only, use a **fresh directory and run identity**,
replacing the browser command with the one below. Stop after the focused run;
its output is not a full-suite report.

```bash
(cd tests/task-ux && node_modules/.bin/playwright test --repeat-each=4 \
  --grep 'keyboard traversal navigates cells|rendered contrast matrix comparison')
```

If images differ, keep the actual, expected and diff artifacts. Check the browser
version, resolved RGB mode, pinned webfont bytes and rendered faces before
investigating layout. Do not update references to make a new environment pass.
