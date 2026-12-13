# P06-07 · Release checklist and draft notes

**HOLD · useful alpha, not a verified MVP.** This is a candidate review of
[548a9bf](https://github.com/fat2fast/mobile-web-ui-ux-skill/commit/548a9bf9be0c42171edbfa651c6930fbc59248dc)
on 2026-12-13. The [skill](../SKILL.md) declares **0.5.0**. This is not a
tag, release, authorization to publish, or change to [project licensing](../LICENSE).

## Draft candidate note · not published

Project-local instructions and playbooks for mobile web tasks. Synthetic
Chromium fixtures cover orders, comparisons, forms, navigation, catalog and
browser/PWA scenarios. The installer supports project-local upgrade and
rollback. **Not established:** reliable model activation and mode behavior,
physical-phone or installed-app behavior, accessibility conformance, or
superiority over an unaided agent. No consumer project change is requested.

## Evidence and release decision

| Check | What the evidence supports | What remains |
| --- | --- | --- |
| Package | Offline cloud [installation smoke](installation/installation-smoke.md) repeated at `548a9bf`: 30 files, 61 local links, fresh install and upgrade hashes identical. Restored all 21 v0.4.1 files; application and sibling skill unchanged. | Keep the [inventory and notice review](release-inventory.md) attached to the exact distribution. The source archive and installed package differ. |
| Agent | Historical v0.5.0 Codex CLI discovery passed. [Gate 2](installation/runtime-activation.md) did not demonstrate a completed model session on that source. | For each supported runtime, verify a project-local skill read, a task-specific reference read and task completion. Check **Audit** and **Verify** without writes; check **Improve** and **Build** in an approved disposable fixture. Do not transfer older Antigravity evidence. |
| Fixture suite | The [pinned report](../tests/reports/p06-05-evidence-verifier.md) covers `221a4bc`: 11 builds, 154/154 Chromium tests, 139 mandatory titles, 43 exact image pairs and 62 rejection probes. Only the report changed from there to `548a9bf`. | This is **not** a new browser run on `548a9bf`, GitHub Actions or the final release SHA. Repeat the full pinned replay on the selected candidate, not just a filtered test list. |
| Scope | The [roadmap](roadmap.md) separates useful alpha from original MVP completion. | Review the documented [navigation exception](../tests/reports/navigation-261213-browser-evidence.md) against the contract before claiming MVP. No real-project Gate 3 without [separate approval](installation/real-project-pilot.md). |

**Claim-specific checks:** [physical checks](../evals/results/pwa-device-matrix.md)
are **NOT RUN**. Record each OS, launch mode, keyboard, assistive technology
and native permission/delivery result separately before making those claims.
[FORM-03 preflight](../evals/tier-b/preflight.md) is not [Tier B](../evals/comparison-protocol.md):
require matched arms, an isolation boundary and independent review before any
comparative claim. These checks cannot be replaced by a packaging PASS.

## Maintainer sign-off, in order

1. **Freeze scope.** Record candidate SHA, clean tree, intended artifact and
   supported agent/version. Use [SemVer](https://semver.org/spec/v2.0.0.html)
   as a proposal: 0.x is development; describe maturity separately. Use a
   numeric triple in skill metadata because the [installer](../scripts/install-skill.py)
   only compares numeric parts. Do not reuse a published version for changed bytes.
2. **Review contents.** Check the [inventory](release-inventory.md) against the
   actual files, settle missing provenance/notice questions and record the
   reviewer. Exclude raw traces and private project evidence. Reconcile claims
   across the [English](../README.md) and [Vietnamese](../README.vi.md) guides.
3. **Run clean checks.** From a checkout named `mobile-web-ui-ux-skill`
   with the previous version in Git history, run the following offline checks.
   None invokes a live model or establishes activation:

   ```sh
   git rev-parse HEAD
   git status --porcelain
   python3 -B scripts/validate_skill.py
   python3 -B -m unittest discover -s scripts/tests -p 'test_*.py' -q
   python3 -B -m unittest discover -s evals/tier-b -p 'test_*.py' -q
   python3 -B scripts/tests/smoke_install.py
   ```

4. **Bind evidence to the release candidate.** Follow the [full replay](../tests/reports/p06-05-evidence-verifier.md#replay-on-a-clean-linux-checkout).
   Require the same SHA and fresh run ID on builds, report and manifest,
   zero skips, all mandatory evidence, verified image bytes and rejection
   probes. Preserve failed results. Do not relabel old artifacts or widen
   thresholds. Record actual Gate 2 results and limitations separately.
5. **Stop on missing evidence.** A maintainer must explicitly approve the
   version, release notes, artifact hashes, references and rollback target
   before any tag or publication. If a problem is found, stop distribution,
   preserve the original record and use the [documented rollback](installation/README.md)
   on an approved installation; verify the restored version and file hashes.
