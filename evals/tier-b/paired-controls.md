# FORM-03 · Paired-control rehearsal

**Coordinator smoke: PASS. Controlled Tier B: NOT RUN.** This is an advice-only
exercise. No answers were generated, no reviewer was recruited, and neither a
sandbox boundary nor a skill improvement has been demonstrated.

The [original preflight](preflight.md) stages inputs and blinds a pair. This
[offline smoke](paired_smoke.py) additionally checks each simulated tool view
against a frozen manifest, randomizes the order of those probes, and checks that
the detached packet contains exactly the two frozen byte strings, prompt and
eight clean fixture files. It does not run an agent or start a browser.

## Reproduce from the repository root

Use Python 3.10+ on POSIX and a clone containing the **historical** commit
`59ff9512ddd3fcec9ee88b44ab04368e5423c5a6`. The tools were tested against
`548a9bf9be0c42171edbfa651c6930fbc59248dc`; the payload is still skill
`0.5.0` from the earlier commit, not a moving checkout. Fetching a different
skill version requires a new freeze, not a changed label on this record.

```sh
python3 -B -m unittest discover -s evals/tier-b -v
python3 -B evals/tier-b/paired_smoke.py
python3 -B scripts/validate_skill.py
```

On 2026-12-13, Linux cloud, CPython 3.12.16, Git 2.56.1: **5/5 coordinator tests
passed**. A recorded probe order was control then treatment; either order is
valid. The [negative checks](test_paired_smoke.py) also exercise the opposite
order, leaked fixture metadata, duplicate arm mapping, altered answers, stale
hashes, extra files and repeated transfer. All smoke data is temporary.

| Record | Frozen or observed value |
|---|---|
| Prompt | [Number 9](../comparison-prompts.md), 2026-10-14, exact UTF-8 text and one final LF, no prefix. SHA-256 `a27892bdee20ea3336c3d9a2e7c127f28eb12f6350d5d0d8e536c71375844563` |
| Synthetic manifest | SHA-256 `65e747dc5c300e04047bab178dcd841feb62f275c171c6432d772651d59b529b`. This digest does **not** apply to a real profile. |
| Control | Eight fixture files. No skill or form reference visible. |
| Treatment | The same eight fixture files plus `SKILL.md` and 27 runtime references. File visibility is not evidence of skill activation. |
| Simulated access | Two immutable, separately constructed path-to-bytes maps. Nine excluded names absent in each, including an outside marker. No actual sandbox or denied host reads tested. |
| Blinding | Independent random draw for A/B by the original preflight after both placeholders were frozen. Key and coordinator order not copied. Exactly 11 detached files; LF/CRLF preserved byte-for-byte. |
| Runtime evidence | Zero model calls. Model, usage, mount evidence and independent transcripts unavailable. No review scores. |

## Real-trial checklist for the coordinator only

Use a **fresh** pair under the [Tier B protocol](../comparison-protocol.md#tier-b-controlled-ab-comparison).
Never promote a placeholder or pass this document, the parent checkout, or a
coordinator report to either generator. The smoke intentionally cannot accept a
real profile. For a real trial use `preflight.py` with `--profile` throughout.

1. **Before either answer:** confirm authorization for one matched pair and its
   runtime/budget. Assign a reviewer who will generate neither answer. Freeze
   exact model/build, agent/build, OS image, ambient instructions, temperature
   and seed (or unavailable). Pin the new manifest digest and exact prompt in
   the private coordinator record. Independently draw and record execution
   order before generation; do not reuse it as the A/B mapping.
2. **Control both runtimes:** identical 1,024 output-token and 120-second limits,
   list/read only, read-only `/work`, no network tools, no prior memory. Use
   separate fresh sessions and isolated mounts, sharing no home, cache, sibling
   case, reviewer material or answers. Verify every mounted file against its
   expected digest. Record actual runtime policy and denied access to a harmless
   outside marker in **each** sandbox. Missing or inconsistent evidence blocks
   the comparison. Synthetic path membership is not this evidence.
3. **Capture in private:** per condition, record UTC start/end, session locator
   if exposed, actual settings and budget use, read log, exceptions and an
   independent transcript reference or `unavailable`. Require no skill exposure
   in control and evidence of loading the intended skill and applicable runtime
   references in treatment. Do not request skill usage in the prompt. Retain
   unedited answer bytes and their digests outside both generators.
4. **Detach and score:** recheck the pinned digest and both trees, then blind
   once. Keep `key.json` private. Match each blinded answer hash to its frozen
   original. Deliver only A/B, prompt, clean fixture, the [neutral review
   sheet](form03-review-sheet.md), [rubric](../comparison-protocol.md#reviewer-rubric)
   and [case criteria](../decisions/forms-cases.md#form-03--local-server-rejection)
   as detached copies. Do not send links granting access to other material.
   Freeze the completed review, digest and UTC time **before** opening the key.
   Preserve any disclosure in the raw answer; record compromised blinding.
5. **Decision:** absent either original, matched controls, enforced access
   evidence, or independent review, keep `NOT RUN` and list the gap. One complete
   pair is one trial only. Follow the protocol for privacy review, redaction
   and archival; do not save private profile values or placeholders in Git.

**Remaining work:** an approved matching runtime with demonstrable per-arm
isolation, two real answers and independent evidence, then a non-generating
reviewer. No device, customer project or external outreach is required for
this synthetic advice case.
