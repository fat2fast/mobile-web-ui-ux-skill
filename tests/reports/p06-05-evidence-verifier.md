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
