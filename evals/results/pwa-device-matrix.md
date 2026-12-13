# PWA device evidence (P05-08)

## Physical devices

**NOT RUN**: no physical test phone or approved native install, permission or delivery session in the cloud run. The following rows are independent. Use the [manual steps](../tests/pwa-device-manual.md); do not transfer results between a browser tab and an installed app.

| Check | iOS Safari tab | iOS Home Screen | Android Chrome tab | Android installed |
| --- | --- | --- | --- | --- |
| V · Rotation, chrome and safe area | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| K · OS keyboard, zoom and validation | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| A · VoiceOver / TalkBack | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| H · History, deep link and account switch | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| O · Offline and reconnect | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| U · Worker update with draft | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| I · Install or relaunch | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| P · OS permission | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| S · Push subscription | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| D · Push delivery and open | NOT RUN | NOT RUN | NOT RUN | NOT RUN |

For each executed cell, link a [run record](../../references/evidence-template.md) with check ID, actual launch mode, date, build SHA, device, OS, browser/version, viewport, network, observed result and sanitized artifact. Split partial results instead of marking an entire cell PASS. For a blocked step, keep NOT RUN and state what would unblock it.

**Open device issues:** none observed because no physical checks ran. Highest-impact unknowns are blocked submission, lost edits and account isolation. For each finding record `ID | impact | OS/browser/mode | steps | expected vs actual | artifact | status/retest SHA`.

## Chromium evidence, not device results

The [PWA suite](../../tests/task-ux/pwa-browser.spec.cjs) exercises four touch viewports (320×568, 375×667, 390×844 and 430×932 CSS px) in a tab and with a mocked standalone media query. These eight cases check:

- Draft → Save keyboard focus at 220 px height, visible bounds and hit testing.
- Swapped dimensions and a 2× Chromium page scale, checking the focused draft after scroll against the visual viewport including its pan offset.
- Named menu dialog, close focus, return to the trigger, preserved draft and a successful save with a status role.

Replay from a clean checkout with Node and npm, using the repository lockfile:

```sh
cd tests/task-ux
npm ci
npx playwright install chromium
export SHA="$(git rev-parse HEAD)" RUN_ID="pwa-$(date -u +%Y%m%dT%H%M%SZ)"
npm test -- --config=pwa-browser.config.cjs --grep 'PWA mobile focus' --output="test-results/$RUN_ID"
```

Keep the runner output and the per-case `pwa-mobile.json` (revision, run, browser, mode, viewport measurements) and `menu.png` in that run directory. Each passing case produces five focused-control measurements. A screenshot alone cannot establish focus or a pass. Keep failed runs too. As in [browser evidence](pwa-browser-evidence.md), use a fresh clean run for each revision; dirty or unversioned results are exploratory.

Height changes are not an OS keyboard. Page scale is not a physical pinch gesture. The media query does not install an app. Role and focus assertions do not test speech. No platform support or accessibility conformance claim follows from these checks.
