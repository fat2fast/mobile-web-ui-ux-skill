# P05-06 · Offline draft recovery in the same tab

[Scenario](../scenarios/pwa-offline-push.md) · [Worker and recovery guidance](../../references/pwa/sw-updates-recovery.md) · [Test](../../tests/task-ux/pwa-browser.spec.cjs) · [Device matrix](pwa-device-matrix.md)

The existing offline mutation check navigates away after a failed save. The expired-form check retries after a form refresh. Neither follows a nonempty draft edited **while still offline** through an ordinary reconnect in the same document.

## Expected behavior

1. At 390 × 844 CSS px, start in an actual service-worker-controlled Chromium tab. Record the loopback server's write count and last saved draft. Go offline and try to save a nonempty draft. A visible status says `Not saved`; the draft survives.
2. Change the text while disconnected. On the browser's `online` event, complete a network-only count read from that tab. No new write request or server-side change is allowed. The edited text and failure status remain until the person retries.
3. Press **Save** once. The visible result is `Saved`, the editor empties, and the server must have exactly one additional write with the latest text, not the first attempt.
4. Reload the tab, disconnect and reconnect again. Verify the cleared editor survived reload, the server still has that same text and count, and exactly one POST carrying the edited text was observed across recovery. Counting requests and server writes separately detects both a replay attempt and duplicate acceptance.

## Reproduce

Use a clean checkout, Node and npm, the locked Playwright package and its matching Chromium headless shell. Install dependencies once if not already cached (`npm ci`, then `npx playwright install chromium` in `tests/task-ux`). The tests run against the fixture on `127.0.0.1:4187` with one worker. Leave that port free. From the repository root in Bash:

```bash
export SHA="$(git rev-parse HEAD)" RUN_ID="pwa-recovery-$(date -u +%Y%m%dT%H%M%SZ)"
git status --porcelain
cd tests/task-ux
npm test -- --config=pwa-browser.config.cjs --retries=0 --repeat-each=3 \
  -g 'offline edits require' --output="test-results/$RUN_ID/focused"
npm test -- --config=pwa-browser.config.cjs --retries=0 \
  -g 'offline edits require|waiting update preserves draft|saving does not discard edits|PWA mobile focus' \
  --output="test-results/$RUN_ID/related"
npm test -- --config=pwa-browser.config.cjs --retries=0 --repeat-each=5 \
  -g 'waiting update preserves draft' --output="test-results/$RUN_ID/rollback"
```

Record the revision, source status, browser version and console summary alongside the run directory. The first command selects one case three times. The second selects that case, waiting-update and pending-edit checks, and eight existing focus simulations. The third isolates the rollback state transition. The new case uses no snapshot updates, request interception or artificial successful responses.

## Evidence and limits

Dot cloud Linux, 2026-12-13 UTC: Node 24.24.0, npm 11.21.3, Playwright 1.64.1, Chromium headless shell 156.0.8078.4. Scoped inputs came from `47ac1f8d23f5750a0cb53ef9b136f3216df59217` with the new spec blob `7f4b08798afd775441da9e8ebc36e6224fab169c`; unchanged fixture, config and dependency manifests were checked against Git blobs. **3/3 focused runs and 11/11 related checks passed**, with retries disabled. In a disposable test copy, an extra Save click on the first online event caused the expected failure before retry (server write count 1 instead of 0). No such listener ships in the healthy case.

**Why check rollback status too?** An initial run of the existing rollback path timed out polling the controller version even though the failure snapshot showed `Update active`. A version request sent before the controller change can target the retiring worker. The test now observes `Update ready` before the explicit click and `Update active` afterwards, then checks the original version, saved draft and unrelated cache as before. No timeout was increased. The strengthened rollback check passed 5/5 isolated runs.

This is a bounded regression for immediate replay, not a guarantee against arbitrarily delayed background jobs, a server idempotency test, or proof of protection against two intentional taps. Neither device radios nor an installed app were exercised. Physical iOS Safari and Android Chrome: **NOT RUN**. This focused check does not close P05, replace the full evidence gate or certify a release.
