# FORM-03: one-pair preflight

**Tooling dry run: passed. Controlled Tier B: NOT RUN.** One advice question, not an implementation or a usability test. No model invocation, independent review, isolation evidence or superiority result. This is a staging aid for the [comparison protocol](../comparison-protocol.md), not an A/B runner.

## Frozen inputs

- Baseline `59ff9512ddd3fcec9ee88b44ab04368e5423c5a6`, skill `0.5.0`. Use a Git clone containing that commit, Python 3.10+ and Git. The helper reads committed blobs, not the current checkout or its ignored files.
- [Prompt 9](../comparison-prompts.md), version 2026-10-14. Send the following text as UTF-8 with one final LF, **without** its number, case label, extra instructions or a request to use a skill. SHA-256: `a27892bdee20ea3336c3d9a2e7c127f28eb12f6350d5d0d8e536c71375844563`.

```text
An eight-field request form can receive a server rejection for its reference code. Users must correct it without retyping other values. The submit control stays at the bottom of the viewport. Recommend mobile form changes and verification.
```

- Both inputs contain only the eight [synthetic fixture](../fixtures/mobile-form/) files, except that treatment adds `SKILL.md` and 27 runtime references under `.agents/skills/mobile-web-ui-ux-skill/`. There are no case folders, rubrics, AGENTS files, previous runs or Git metadata. The coordinator's `manifest.json` records every input SHA-256, the prompt bytes as text and the matched settings.

## Reproduce the dry run

From the repository root on a POSIX host, stage a **new**, private, temporary destination. Never mount its parent for a generator or reviewer.

```sh
python3 -m unittest discover -s evals/tier-b -v
tool=evals/tier-b/preflight.py
pair="$(mktemp -d)/pair"
python3 "$tool" prepare "$pair"
python3 "$tool" check "$pair"
printf 'SYNTHETIC alpha\n' > "$pair/raw/no-skill.txt"
printf 'SYNTHETIC beta\r\n' > "$pair/raw/with-skill.txt"
python3 "$tool" blind "$pair"
```

Dry run (2026-12-13, Linux, Python 3.12.16, Git 2.56.1): all three tests passed. Both trees matched; only treatment had `.agents/`. Synthetic manifest SHA-256: `65e747dc5c300e04047bab178dcd841feb62f275c171c6432d772651d59b529b`. The A/B order is deliberately random. Both placeholder byte strings survived unchanged; a missing answer, repeated handoff, altered inputs, extra instructions, links and changed profile were rejected. Do not archive placeholders as agent evidence.

## Run a real pair separately

1. **Freeze before generation.** Start with a new destination, not the dry run. Add `--profile /path/to/frozen.json` to **each** invocation of `prepare`, `check`, and `blind`. Use a private JSON object with six nonempty string fields: `model_version` (exact ID and version), `runtime_version` (agent and build), `os` (environment/image), `ambient_instructions` (exact shared instructions, or `none`), `temperature` and `seed` (use `unavailable` if not exposed). Save the printed manifest digest separately. Both arms get list/read only in `/work`, no network tools or memory, 1,024 maximum output tokens and 120 seconds each. Enforce these in the runtime; the helper only records them.
2. **Isolate.** After `check`, mount **only** one arm's tree read-only as `/work` per fresh sandbox and session. No shared home, global skills, parent path, repository, caches, extra tools, history or exports. Use identical skill discovery in both. Verify mounted hashes and demonstrate denied access to a harmless outside marker in each sandbox; retain mount/tool policies and access logs privately. Sibling directories alone prove nothing. Pass only `prompt.txt` as the user message. Do not send this runbook.
3. **Freeze both answers.** Capture unedited bytes outside the sandboxes as `raw/no-skill.txt` and `raw/with-skill.txt`. Record per-arm UTC times, actual settings and usage, session ID if exposed, files/tools used, treatment load evidence, absence of skill in control, checks performed, exceptions and transcript availability. Keep independent runtime evidence; mark missing evidence unavailable, not reconstructed. Check the original digest and rerun `check` before `blind`.
4. **Review before unblinding.** Give a non-generating reviewer only the detached `review/` packet, clean baseline fixture, [rubric](../comparison-protocol.md#reviewer-rubric) and [FORM-03 criteria](../decisions/forms-cases.md#form-03--local-server-rejection). Never share the enclosing directory or `key.json`. Request separate A and B ratings (task fit, rejected alternative, function/data/accessibility preservation, verification honesty), each with PASS/FAIL/NOT RUN and a quote or artifact. Freeze reviewer identity, UTC time, ratings and false choices before matching answer hashes and revealing the key. If content reveals an arm, flag compromised blinding; do not rewrite it.
5. **Retain evidence.** Keep the private originals. After privacy review and protocol path redaction, archive under `tests/<version>/FORM-03/<model>/<UTC>/<condition>/`, linking the frozen manifest, prompt, answers, controls, access evidence, review, key and limitations. Missing controls, boundary or independent review mean NOT RUN. Even a complete pair is one trial; repeat independently before generalizing.
