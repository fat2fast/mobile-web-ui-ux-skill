# PWA physical-device replay

Use the [device matrix](../results/pwa-device-matrix.md) to record results. **NOT RUN** until observed on each physical device. Chromium's resized viewport, mocked display mode and DOM focus checks do not close any row.

## Setup

1. Use a dedicated test phone, synthetic users A/B and an approved HTTPS test build. Record revision, date, device, OS, browser/version, viewport, zoom, network, starting permission and launch mode. Keep evidence free of account details, tokens, endpoints and personal data.
2. Start in Safari (iOS) or Chrome (Android). Repeat from the Home Screen or installed icon only after a confirmed installation. Record the actual display mode; a shortcut opening a tab is not a standalone pass.
3. Confirm the worker controls the test route online. Prepare a test update and a known form validation case. The repository's loopback fixture is for automation only: do not expose its control routes. If a capability, test build or authorization is missing, leave that check **NOT RUN** with a reason.

## Steps and pass criteria

| ID | Action | Observe before marking PASS |
| --- | --- | --- |
| V | Scroll to expand/collapse browser chrome where present. Rotate portrait → landscape → portrait with the menu open. | Close and primary action stay reachable, clear of cutouts, gesture areas and any fixed bar. No trapped scroll after closing. |
| K | Enter a draft. Focus the last field, open the OS keyboard, zoom to 200% if available and scroll to submit. Trigger a known validation error, correct and retry. | Field, error and action are reachable. Input survives, focus moves to the error or its field, retry succeeds once. Record actual zoom and keyboard. |
| A | With VoiceOver or TalkBack, traverse Draft → Save → menu. Open and dismiss the dialog, then submit. | Names and roles are announced; focus stays in the open dialog, returns to its trigger on close, and the save result is announced. Record what was heard, not just DOM roles. |
| H | From a scrolled overview enter a draft, visit Detail, use Back/Forward where available, then open and reload a direct detail URL. Switch A → logout → B on the same test profile. | Intended route, focus, scroll and A's draft return on Back. The authorized deep link works. B cannot see A's content or draft online or offline. |
| O | With a fresh draft, disconnect the test phone and try Save. Check an offline navigation separately. Reconnect, then explicitly retry. | No false success, lost draft or silent replay. The offline fallback contains no private data. Retry writes exactly once; confirm in the test build. |
| U | While editing, make the next worker available. Try the update, save the draft, then explicitly apply the waiting update. | No surprise reload, no discarded edits. Verify the new worker version and saved value after relaunch. |
| I | Dismiss the install offer if present; complete the task in the tab. Only with permission, use the platform install action and launch from its icon. | No forced prompt or blocked task. Record install and launch separately, including URL, scope and actual mode. |
| P | With permission, request notifications from an explicit gesture. Check denial and, on a separate approved test profile, revoke an earlier grant. | No spontaneous prompt. Denial or revocation leaves the primary task usable and does not imply an active subscription. |
| S | Only on an approved push test setup, opt in and inspect the current subscription state. | Subscription exists for the intended test profile; a permission grant alone is insufficient. Do not record the endpoint. |
| D | Only with separate delivery approval, send one synthetic test notification, observe receipt and open it. | Record receipt, launch route and authorized destination separately. Subscription alone never proves delivery. |

Restore the test device's network, zoom and accessibility settings. Remove only test data, installs and subscriptions created for this run, with authorization. For failures include browser, mode, impact, minimal reproduction, expected vs actual behavior, sanitized evidence and retest revision in the [matrix](../results/pwa-device-matrix.md).
