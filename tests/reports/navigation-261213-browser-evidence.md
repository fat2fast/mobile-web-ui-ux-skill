# Scenario C: Navigation browser evidence, 2026-12-13

**Result: 8/8 focused checks passed twice.** [Scenario C](../../evals/scenarios/navigation.md) says “execution pending”, but [the executable suite](../task-ux/navigation.spec.cjs) already passed 6/6 at base `59ff9512ddd3fcec9ee88b44ab04368e5423c5a6`. This change extends that suite, not the application or the baseline.

## What the browser established

| Target | Width × height (CSS px) | Observed checks |
| --- | --- | --- |
| Candidate task workflow | 320, 390, 1280 × 844 | Overview → Tasks, mixed-case title/ID search, detail, modified link, cancel, whitespace error, correction, save, Back to identical list URL/query and Back to Overview. Tasks stays current on detail/edit. Overview, Tasks and Documents expose a single current link with a non-color style distinction in the relevant navigation. |
| Candidate destinations | Same three widths | Checked actual link targets for 12 editor/10 viewer destinations, including the open mobile dialog. Traversed to Documents using Tab/Enter on mobile; checked Escape, close, backdrop, focus return and resize to desktop. Checked desktop sidebar navigation. No document overflow at the sampled states. |
| Candidate routes | Same three widths | Direct viewer Billing/Admin/edit denied before and after reload; role retained on links and Back. Direct editor cancel/save preserves exact entered spaces on save, reload restores fixture data. Unknown route recovery and unknown ID fallback. |
| Baseline | 320 × 844 | All 12 editor links in the menu and a successful task status save. No claim of a full baseline matrix. |
| Candidate accessibility | 390 × 844 | axe on Overview, open menu, edit error and restricted states: 0 violations and 0 incomplete in both final runs. Restricted recovery link: keyboard focus and rendered text/focus contrast checks passed. |

The destination count is a link-URL check, **not** an end-to-end visit to every landing. The local role selector does not test production authorization. No visual baseline approval, physical devices, screen readers, full WCAG conformance, full-repo browser gate or skill comparison is claimed.

**Source discrepancy:** the baseline and candidate share identical `navigation-data.js` bytes but not identical `main.jsx` bytes. In `0a9218e` the [candidate](../../evals/implementations/task-first/navigation/src/main.jsx) started clearing a stale validation error after nonblank input; the [baseline](../../evals/fixtures/navigation/src/main.jsx) does not. The original byte-parity statement is therefore not satisfied. This test change leaves the replay input intact and checks user-visible behavior rather than forcing identical JSX.

## Run identity and limits

- Clean test revision `1e24642244c8d6a5656495cf197545904e3ab3e5`; navigation spec SHA-256 `0b62aeb449bd176925c6e82832f54f0cbcc85644f72ac79102b8f18781648c28`.
- Cloud Linux, Node 24.24.0, npm 11.21.3, Playwright 1.64.1, one worker. Used a cached headless Chromium **158.0.8127.0** (@sparticuz/chromium 158.0.1), not Playwright's stock 156.0.8078.4. Viewport emulation, not Android/iOS.
- `nav-261213-1e24642` (08:43:23 UTC, 19.3 s) and `nav-261213-repeat-1e24642` (08:43:47 UTC, 22.4 s): each 8 expected, 0 unexpected, 0 skipped, 0 flaky. A prior test revision read the previous search URL too soon in two workflows; the final test awaits the actual URL change before saving the Back target.
- For each final run, the [attachment checker](../task-ux/verify-evidence.py) verified 7 candidate evidence records and 8 referenced PNG hashes against the run ID and revision. The baseline emits a test result only. Raw run output is temporary, not committed. This is **not** the full CI verifier.
- Both Vite builds, Node syntax, skill structure and all 36 Python tooling tests passed. The structural and Python checks used a tracked export named `mobile-web-ui-ux-skill`, as the validator requires the directory to match the skill name.

## Reproduce the focused browser run

From a clean repository root with Node, npm and Chromium dependencies available. The temporary config selects only this scenario's two strict loopback servers. The standard Playwright install below uses its stock Chromium build; record the browser version on any rerun.

```sh
set -eu
for dir in evals/fixtures/navigation evals/implementations/task-first/navigation; do
  npm --prefix "$dir" ci --ignore-scripts
  npm --prefix "$dir" run build
done
export SHA="$(git rev-parse HEAD)" RUN_ID="navigation-$(date -u +%Y%m%dT%H%M%SZ)"
out="$(mktemp -d)"
export TASK_UX_RESULTS="$out/results.json" TASK_UX_ARTIFACTS="$out/artifacts"
cd tests/task-ux
npm ci --ignore-scripts
npx playwright install chromium
node --check navigation.spec.cjs
cat > "$out/nav.config.cjs" <<'CONFIG'
const testDir = process.cwd();
const config = require(testDir + '/playwright.config.cjs');
const webServer = config.webServer.filter(s => /:418[56]$/.test(s.url)).map(s => ({...s, cwd: testDir}));
module.exports = {...config, testDir, webServer};
CONFIG
npm test -- --config="$out/nav.config.cjs" navigation.spec.cjs
echo "Run output: $out"
```

Follow-up: [paired title correction and source parity review](navigation-contract-parity.md). The frozen app byte-parity criterion remains unmet; the paired checks are standalone diagnostics.
