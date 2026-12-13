# Scenario C: title correction and source parity, 2026-12-13

**Decision: retain the candidate's correction and freeze the baseline. Strict app byte parity is NOT MET.** This is a scoped diagnostic, not a new interpretation of the [original contract](../../evals/scenarios/navigation.md). The [existing workflow](../task-ux/navigation.spec.cjs) requires the candidate to remove the error, clear `aria-invalid` and remove the error association once the user corrects the title. Reverting its handler would restore an obsolete validation state. Patching the original would change the replay input.

## What differs

At `548a9bf9be0c42171edbfa651c6930fbc59248dc` the shared data files match. The [candidate](../../evals/implementations/task-first/navigation/src/main.jsx) differs from the [baseline](../../evals/fixtures/navigation/src/main.jsx) in one title handler: both store the exact input, but only the candidate clears a prior error on a nonblank value. The [standalone check](../task-ux/navigation-parity.check.cjs) pins the baseline and shared data, applies only the reviewed replacement **in memory** and compares every candidate app byte against that expectation. It does not normalize whitespace or modify either app. Any further drift requires a new review. This check does **not** prove the original files are equal.

| SHA-256 of LF source | Digest |
|---|---|
| Both `src/navigation-data.js` files | `c7b0f7eae4ef78216f6ec72cb863b3776d61985bc008fd2412474e8382d7581c` |
| Baseline `src/main.jsx` | `09cb53b4067bd87e0de9c3958992a630d84e90872b64c8e8667cb037bf1f32ee` |
| Candidate `src/main.jsx` | `755516eb89b67caf6151c89c6cbcf24cf78b7e44e66db79798df6adea54d740d` |

The editor is a confounder for comparisons that include invalid-input recovery. Do not attribute that improvement to navigation, rank the two designs using this journey, or close the original byte-parity criterion. For a strictly controlled comparison, define a separately reviewed successor pair using an identical corrected editor, record both source hashes and rerun the full required matrix. Keep this pair unchanged.

## Paired observations

Both arms ran at **320, 390 and 1280 × 844 CSS pixels**, using the same task and inputs. The baseline's stale error is an expected negative control, **not** desirable UX.

| Interaction | Frozen baseline | Candidate |
|---|---|---|
| Save empty; enter spaces including a nonbreaking space; change status; save again | Error stays associated, save refused, focus on title | Same |
| Enter a nonblank Vietnamese title with outer spaces | Stale alert, invalid state and description remain | Alert and description removed; `aria-invalid=false` |
| Change status to Done and cross the desktop breakpoint | Title and status retained, stale error remains | Title and status retained, no stale error |
| Clear to whitespace and resubmit | Save refused; focus and error present | Same; correction did not disable later validation |
| Correct again, save | Detail URL, exact outer spaces and Done retained | Same |

## Run identity and limits

- Linux cloud, Node 24.24.0, npm 11.21.3, cached lockfile-matched dependencies, Vite 7.3.7, Playwright 1.64.1, stock Chromium headless shell 156.0.8078.4, one worker. Both navigation builds passed. Scoped input files and lockfiles were verified against Git blobs at the base above; no full checkout gate was run.
- [Standalone config](../task-ux/navigation-parity.config.cjs): **7/7 twice** (8.0 s, 7.6 s): one source guard and six paired browser checks. Check SHA-256 `b26e1d755d0e908ea90cdbeb63d1537d2772ac82e0a1f3a650b799227e2078e6`; config `6ddec46651be8d2902352b58c8cc8e00f82bf15b4a1faa6d46230ecdf7f89e62`. An earlier diagnostic timed out matching the status label; the final test uses the visible combobox role and accessible name.
- Unchanged [navigation suite](../task-ux/navigation.spec.cjs), SHA-256 `c5995337df0977e5ffe36108544b5fddab9f7888985d537cb122daec8806679a`: **8/8**, 0 unexpected, skipped or flaky, 21.1 s, run `nav-parity-548a9bf`. Confirmed run ID, base SHA and browser version for seven evidence records and manually rehashed eight referenced PNGs. Temporary results only. This is not the full evidence verifier.
- The standalone file ends in `.check.cjs`, outside normal `.spec.cjs` discovery. No change to CI, required titles, app files or reviewed images. No physical-device, assistive-technology, full-destination, visual approval or skill-superiority claim.

## Reproduce the diagnostic

From the repository root with LF checkout and free loopback ports 4185 and 4186:

```sh
set -eu
for dir in evals/fixtures/navigation evals/implementations/task-first/navigation; do
  npm --prefix "$dir" ci --ignore-scripts
  npm --prefix "$dir" run build
done
cd tests/task-ux
npm ci --ignore-scripts
npx playwright install chromium
node --check navigation-parity.check.cjs
node --check navigation-parity.config.cjs
npm test -- --config=navigation-parity.config.cjs
```

Run the [original eight checks separately](navigation-261213-browser-evidence.md#reproduce-the-focused-browser-run). The standalone comparison neither replaces those checks nor counts toward CI evidence.
