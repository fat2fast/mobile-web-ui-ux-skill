# P04-07/08: Vietnamese labels and keyboard workflows

**66/66 focused Chromium tests passed** on 2026-12-13, including six [new cases](../task-ux/localized-desktop.spec.cjs). This covers Orders and Request Form, not all P0 journeys or the full CI gate.

## Regression found and fixed

At 1280 × 844 CSS pixels with the root font doubled, both native date controls showed only `/2026` beside the correct ISO text fields. An initial screenshot exposed this even though document overflow checks passed. The added width check failed on the original candidate: 132 px instead of at least 264 px. The [candidate CSS](../../evals/implementations/task-first/request-form/src/style.css) now scales the picker in rem and allows the pair to wrap. Both controls measured 132 → 264 px; the follow-up screenshot showed full dates `10/12/2026` and `10/14/2026`. Width is a regression proxy, not proof of rendering for every browser or locale. No baseline or screenshot reference was changed.

## What was exercised

| Candidate | 320 and 390 × 844, default font | 1280 × 844, 2× root font |
| --- | --- | --- |
| Orders | Long Vietnamese reset label wraps to two lines. Search → Tab across filters → select ORD-1002 by Space → Shift+Tab back to reset → Enter. Four cards return; only ORD-1002 remains checked. | Same path in the ten-column desktop table, with the mobile list hidden. Reset text grew from 16 to 32 px. The table may scroll internally. |
| Request Form | Long Vietnamese reason label wraps to two lines. Date fields stack. Tab and type two ISO dates, submit without a reason, check real fixture HTTP 422, focus and error description, enter Vietnamese text, resubmit and check HTTP 200, retained values and receipt. | Same path with dates in two columns; reason label grew from 14 to 28 px. Native and manual dates agree. |

The tests substitute a text node per page, not a translation bundle. They check page/pane overflow at sampled states and focus hit testing plus rendered focus contrast at the checked order (5.17:1) and invalid reason (4.94:1). Reduced motion was requested via emulation. No claim of physical zoom, text-only browser settings, native date picker operation, Vietnamese IME, virtual keyboard behavior, screen reader review, full WCAG conformance or new visual approval. Further device and assistive-technology review remains open.

## Run and reproduction

- Source commit `dcaf092ce6174e4227b521d7945de7a7021332cd` (tested clean tree `e34ccac8dffc9d66fbbcf92ce38132866e336d43`), run `localized-261213-dcaf092`, 09:37:11 UTC. Linux cloud, Node 24.24.0, Playwright 1.64.1, pinned Chrome Headless Shell 156.0.8078.4, isolated RGB Fontconfig profile, two workers.
- 6 new + 17 Orders + 17 Request Form + 3 accessibility + 2 contrast + 21 visual/reflow cases, including 18 exact existing snapshots. No skips, flaky or unexpected results. Checked 32 evidence attachments and 117 artifact hashes with the repository attachment verifier; raw output stayed temporary. The six new cases run by default but are not separately required by the shared verifier.
- Both candidate builds, structure validation, 36 Python tooling tests in a clean named export and 3 Tier B preflight tests in a clone with history passed. These are preflight tests, not a Tier B evaluation.

From a clean clone with all [browser suite dependencies](../../.github/workflows/validate.yml) installed, use a fresh output directory. Run only the six additions with `npx playwright test localized-desktop.spec.cjs` in `tests/task-ux`, or reproduce the broader selection below. Exact reviewed snapshots additionally depend on the pinned Linux font/render environment.

```sh
export SHA="$(git rev-parse HEAD)" RUN_ID="localized-$(date -u +%Y%m%dT%H%M%SZ)"
out="$(mktemp -d)"
export TASK_UX_RESULTS="$out/results.json" TASK_UX_ARTIFACTS="$out/artifacts"
cd tests/task-ux
npx playwright test order.spec.cjs request-form.spec.cjs localized-desktop.spec.cjs \
  accessibility.spec.cjs contrast.spec.cjs visual-states.spec.cjs --workers=2 \
  --grep 'order.spec.cjs|request-form.spec.cjs|localized-desktop.spec.cjs|scoped accessibility states (order|form)|order selection action|rendered contrast matrix (order|form)|visual (normal|state) (orders|form) |text resize proxies (orders|form)|order long-content and desktop'
```
