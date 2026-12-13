# Development Roadmap

**Useful alpha · release on HOLD.** Reconciled through `47ac1f8` (PR #26), 2026-12-13. The revisions below identify the inputs each report actually checked. No full-suite result is claimed for this snapshot. The [original MVP](mvp-scope.md) still requires Dashboard, Navigation and Form; the additional journeys do not replace those commitments.

## Evidence and open work

The [skill](../SKILL.md) uses direct playbook references. The [decision pilot](decision-rules/README.md) and [Tier A record](../tests/reports/regression-261015-tier-a.md) support targeted review, not a general performance claim.

| Work and evidence | Checked revision | Result and limit |
| --- | --- | --- |
| #21 [Comparison focus and RGB replay](../tests/reports/mobile-repro-browser-profile-261213.md) | `3e2904a` | Fixed keyboard focus hidden by the sticky label. 8/8 focused repeats and 154/154 Chromium cases passed with the Linux RGB profile. This run predates the expanded verifier. |
| #20 [Integrated evidence gate](../tests/reports/p06-05-evidence-verifier.md) | `221a4bc` | 11 builds, 154/154 Chromium cases, 139 mandatory titles, 43 exact image pairs and 62 rejection probes passed. Zero skips, including unpinned titles. This ran on a cloud checkout, **not** in [GitHub Actions](../.github/workflows/validate.yml). |
| #22 [Codex Gate 2](installation/codex-gate2-isolated-261213.md) | `548a9bf` | **NOT RUN**: exit 1, zero events. [Packaging and discovery](installation/installation-smoke.md) do not prove model reads or mode behavior. The earlier Antigravity observation is not a v0.5.0 retest. |
| #23 [FORM-03 paired controls](../evals/tier-b/paired-controls.md) | Tools checked against `548a9bf`; fixture and skill frozen at `59ff951` | 5/5 coordinator tests, zero model calls. **Tier B NOT RUN**: no enforced isolation evidence, generated pair or independent review. |
| #24 [Release review](release-process.md) | `548a9bf` | Installation smoke repeated: 30 files, 61 local links, upgrade and rollback checked. [Inventory](release-inventory.md) distinguishes the installed payload from source and development materials. No clearance to publish. |
| #25 [Navigation diagnostic](../tests/reports/navigation-contract-parity.md) | App inputs at `548a9bf` | Standalone 7/7 twice; existing navigation suite 8/8 separately. Shared data match, but only the candidate clears a stale title error. **Strict app byte parity NOT MET**. Do not rank navigation using that correction. |
| #26 [Font notices](release-inventory.md#dejavu-sans-fixtures) | Font bytes checked at `22440ab` | [Embedded notices](../tests/task-ux/fonts/EMBEDDED-NOTICES.txt) now include Arev. Keep them with the [packaging notice](../tests/task-ux/fonts/LICENSE) when distributing the fonts. Neither font is installed with the skill. Artifact review remains open. |

**Physical devices: NOT RUN.** The [PWA matrix](../evals/results/pwa-device-matrix.md) separates four Chromium touch viewports in tab and mocked standalone modes from actual iOS and Android sessions. No native keyboard, picker, screen reader, installation, permission or delivery result follows from emulation. Human task discovery and real zoom remain separate [verification work](../references/verification-criteria.md).

## External-project reporting (P04/P06)

The [cross-project evidence contract](../references/external-pilot-evidence.md) and [operator runbook](installation/cross-project-feedback.md) provide a portable text-only handoff for future approved pilots. Export/import integrity and privacy heuristics do not prove UX quality or authorize TabDo Gate 3. Review each imported record before any skill-rule change.

## Next work, in order

1. **Freeze the next candidate.** Record the clean SHA, artifact and supported runtimes. Run the [offline checks](release-process.md) and [full pinned replay](../tests/reports/p06-05-evidence-verifier.md#replay-on-a-clean-linux-checkout) with fresh evidence. Preserve failures. Run [navigation parity](../tests/reports/navigation-contract-parity.md#reproduce-the-diagnostic) separately; it is outside default discovery.
2. **Verify activation on an authorized isolated runner.** Follow the [Gate 2 handoff](installation/codex-gate2-isolated-261213.md). Require actual project-local skill and task-reference reads and a completed audit, not CLI discovery. Check each claimed agent and mode separately.
3. **Run independent checks as resources become available.** The [P05 device handoff](phases/p05-mobile-browser-pwa-specialization.md#device-handoff) and [controlled FORM-03 trial](../evals/tier-b/paired-controls.md) can proceed separately with their own approvals and evidence. Keep the original navigation pair frozen. A strict comparison needs a reviewed successor pair with the same corrected editor on both sides.
4. **Decide what can ship.** Reconcile claims against the actual evidence, review notices and provenance for the exact artifact, and obtain [maintainer sign-off](release-process.md). Do not tag or publish on the strength of a fixture run.

## Release boundaries

- **Useful alpha:** scoped fixture and packaging evidence exists. This is the supported description.
- **Original MVP:** keep open while the [navigation contract](../evals/scenarios/navigation.md) still requires byte parity. Desktop preservation and [task acceptance](mobile-task-acceptance.md) remain part of verification.
- **Broader claims:** require evidence matching the device, agent or comparison. A comparative claim requires [Tier B](../evals/comparison-protocol.md); a real-project pilot requires [separate approval](installation/real-project-pilot.md).
- **Scaling:** keep direct references unless measurement justifies a retrieval engine, new stack or component library.

## Phase references

[Scope](phases/p00-product-scope-evaluation-design.md) · [Foundation](phases/p01-agent-skill-foundation.md) · [Decisions](phases/p02-mobile-ux-decision-intelligence.md) · [Implementation](phases/p03-mobile-ux-implementation-workflow.md) · [Verification](phases/p04-verification-regression-skill-evaluation.md) · [Browser/PWA](phases/p05-mobile-browser-pwa-specialization.md) · [Distribution](phases/p06-distribution-quality-scaling.md)
