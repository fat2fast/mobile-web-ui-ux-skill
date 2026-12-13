# FORM-03 · Paper Kite synthetic project

**Staging, mock handler and offline browser replay: PASS. Physical keyboard,
model pair, independent review and controlled Tier B: NOT RUN.** This exercise
tests the preparation of one advice comparison, not the quality of two answers.
No user project, live service, external provider, real data, personal profile
or device access is needed. No generator or reviewer is run by these tools.

[Coordinator](pair.py) · [Tests](test_project.py) · [Optional offline replay](replay.py)
· [Paired controls](../paired-controls.md) · [Comparison protocol](../../comparison-protocol.md)
· [Independent review sheet](../form03-review-sheet.md)

## What is frozen

[Paper Kite](project/) is a deliberately small eight-field print-sample form.
It preserves the same required fields, optional reference/notes, visible
bottom submit and rejection/correction path as FORM-03. The new plain HTML,
CSS, JS and in-memory Python handler have no external dependencies. There
is no data store, delivery, account, real submission or browser listener.
The historical fixture, its skill snapshot, results and smoke pins are unchanged.
This variant cannot replace or retroactively certify that exercise.

| Input | Pin shared by both arms unless noted |
|---|---|
| Project | Four files. SHA-256 of path→file-hash map: `3b98650a8b6081f2514a45853b8dc34b527275ddcc0b5f4c5810dd3b2a619dd7` |
| [Prompt 9](../../comparison-prompts.md), 2026-10-14 | Same exact UTF-8 prompt, no number/prefix, one final LF. SHA-256 `a27892bdee20ea3336c3d9a2e7c127f28eb12f6350d5d0d8e536c71375844563` |
| Source for skill, prompt and review sheet | [4e25707](https://github.com/fat2fast/mobile-web-ui-ux-skill/commit/4e2570733d4023a3156ccf4e8f572d6ad2587943), Git tree `49c261881442d57de8109ae050863f138cfe2faf` |
| Treatment only | `.agents/skills/mobile-web-ui-ux-skill/` containing `SKILL.md` 0.5.0 + 27 runtime references. Mounted-path hash map SHA-256 `066d10bbf3f80ff13978da2950d73cae99b582c0009df87e0e21496f2c1165be`. Visibility does not prove activation. |
| Controls | Advice only, identical read-only `/work`, list/read only, no network or memory, 1,024 maximum output tokens and 120 seconds each. No browser or shell in generation. |

Map hashes use relative POSIX names, lowercase SHA-256 of raw bytes, sorted
JSON keys, two-space indentation, one final LF. [The helper](pair.py) reads
the four allowlisted project files against the pinned map and the remaining
inputs from the pinned Git tree. Use Python 3.10+ on POSIX with a clone
containing that tree, not a source archive or a shallow clone missing it.

## Coordinator-only dry run

Run from repo root. Use a fresh private directory outside Git every time.
Keep the pins in a separate coordinator record. These markers are deliberately
not answers. No held-out evaluation material goes into either workspace.

~~~sh
set -eu
d=evals/tier-b/isolated-form03
python3 -B -m unittest discover -s "$d" -p test_project.py -v
t=$(mktemp -d)
p="$t/dry"
pin=$(python3 -B "$d/pair.py" prepare "$p")
python3 -B "$d/pair.py" check "$p" --pin "$pin"
printf 'DRY-RUN-ONLY alpha\n' > "$p/raw/no-skill.txt"
printf 'DRY-RUN-ONLY beta\r\n' > "$p/raw/with-skill.txt"
ap=$(python3 -B "$d/pair.py" freeze "$p" --pin "$pin")
python3 -B "$d/pair.py" detach "$p" --pin "$pin" --answer-pin "$ap" --output "$t/packet"
~~~

The dry-run manifest SHA-256 depends only on the random launch order:
`4d28fe2b558533c19047eadd0dfa8f00642f9b77ebd4814a1d76d1dbba6ab6bb`
or `c5c19a926d154047f5fd338857b078fc74cdcf24a322ed5689becc7abfa30f8d`.
Neither pin applies to a real trial. Delete the disposable rehearsal using
the private workspace's normal cleanup. Never promote its markers, order
or packet to an evaluation or archive.

On the Linux cloud, CPython 3.12.16 / Git 2.56.1: six tests passed. They
verify the 4 vs 32-file trees, pinned controls, both in-memory handlers,
contamination and drift rejection, profile separation, and one-time
detachment with unedited LF/CRLF markers. The handler returned 422 and
then 200 for two synthetic bodies differing only in reference. It also
rejected a missing required value or invalid email. This is not an HTTP
server, browser retention test, or evidence of denied filesystem access.

### Matched replay outside generation

**10/10 offline browser checks passed on 2026-12-13.** At
[1b22514](https://github.com/fat2fast/mobile-web-ui-ux-skill/commit/1b225145acf7d105c949bb97018f0114e19b8c69),
both staged trees passed at 320×568, 375×812, 390×844, 430×932 and 1280×800.
Each fresh context blocked service workers and fulfilled requests to
`preview.invalid` from its tree's in-memory handler. Missing required fields
and malformed email caused no POST. Submitting `REJECT` returned 422 and
kept all eight values. Changing only the reference to `OK` returned 200 and
`LOCAL-001`. The staged inputs still matched the dry-run manifest after replay.

This was **viewport emulation of the starting form**, not a comparison of
generated advice. Focus after rejection, reachability, paste, zoom, touch,
IME and physical keyboard clearance were not tested. No generator or reviewer
ran. **Controlled Tier B and live Codex Gate 2: NOT RUN.** The browser was
used by the coordinator only; the generator permissions above do not change.

For the standard check with Python Playwright and its browser already installed,
run `python3 -B evals/tier-b/isolated-form03/replay.py` from the repo root.
The initial staging lacked the executable. On the follow-up Linux cloud run,
Playwright's default headless shell was still absent and the system Chromium
launcher lacked its target. We used an existing **standalone Chromium
158.0.8127.0** with CPython 3.12.16 and Python Playwright 1.62.0. No downloads
or live endpoints. To reproduce that substitution, set `CHROME_BIN` to the
absolute path of the same trusted executable. This checks its digest and
calls the unchanged [replay functions](replay.py) from the pinned checkout:

~~~sh
python3 -IB - "${CHROME_BIN:?set the absolute path of the offline browser}" <<'PY'
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

exe = Path(sys.argv[1])
expected = "78af8b346e62fd075f14f898754c867a217302095cac0efb5560f9307aff3121"
with exe.open("rb") as f:
    if hashlib.file_digest(f, "sha256").hexdigest() != expected:
        raise SystemExit("Different browser binary")
print(subprocess.check_output([str(exe), "--version"], text=True).strip())
sys.path.insert(0, str(Path("evals/tier-b/isolated-form03").resolve()))
import pair, replay

with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    dest = Path(tmp) / "smoke"
    pin = pair.prepare(dest)
    with pw.chromium.launch(
        executable_path=str(exe),
        args=["--disable-background-networking", "--host-resolver-rules=MAP * ~NOTFOUND"],
    ) as browser:
        results = {
            arm: [replay.run_path(browser, replay.preview(dest / arm), *size)
                  for size in pair.DEVICES]
            for arm in pair.ARMS
        }
        pair.check(dest, None, pin)
        print(json.dumps({"browser": browser.version, "manifest": pin,
                          "baseline_replay": results, "tier_b": "NOT RUN",
                          "physical_keyboard": "NOT RUN"}))
PY
~~~

A future trial needs two separate, access-tested, read-only workspaces with
the matched limits above and a non-generating reviewer. Do not use an
emulated form run or a dry-run packet as evidence for those controls.

## A future authorized trial needs new controls

1. **Separate roles.** Assign two fresh generators and a third, independent
   reviewer before launch. The reviewer must be neither generator, the
   fixture author, nor the coordinator holding the assignment key. If such
   a reviewer or demonstrable isolation is unavailable, stop at staging.
   Do not use development runs, practice feedback or analyst conversations
   for a scored pair. Never expose checks, case answers or reviewer material
   to generators. There is no training step in this project.
2. **Fresh private settings.** Use a new destination. Pass the same
   `--profile /private/frozen.json` to every command above. It must be a
   private JSON object with nonempty strings `model_version`,
   `runtime_version`, `os`, `ambient_instructions`, `temperature`, `seed`
   and `reviewer_alias`. Record exact model/build, runtime, image and shared
   instructions (or `none`); only temperature and seed may be
   `unavailable`. Do not store personal identifiers or credentials.
   Before generation, retain the printed manifest pin and private randomized
   execution order. Use **only** the exact `prompt.txt` as the user message.
3. **Enforce, don't assume.** In two disposable sandboxes, mount only the
   corresponding input tree as read-only `/work`. Never mount its parent.
   No shared cache, home, repository, ambient skill, transcripts, previous
   session, other tools or sibling access. Same discovery mechanism and
   enforced budget both times. Verify every mounted hash and record a
   denied read of a harmless outside marker in each runtime. Directory
   separation, file modes and this coordinator are **not a sandbox**.
4. **Freeze unedited bytes.** Do not use the marker commands. Save the two
   output byte strings outside the sandboxes in the respective `raw/` files.
   Compare each against the independent runtime capture. Keep UTC times,
   actual settings, usage, session locators, mount policies, read logs,
   exceptions and transcript references privately. Record unavailable
   evidence honestly. Confirm no control exposure and actual treatment
   skill plus relevant reference reads. Run `check`, then `freeze`; store
   the answer pin externally before `detach`. Any missing or altered input
   blocks interpretation; a valid hash is not proof of provenance.
5. **Blind once.** `detach` draws A/B independently of launch order. Give
   the reviewer only the eight detached files: prompt, A/B, clean project
   and neutral sheet. Separately supply detached plain-text review criteria
   from the [rubric](../../comparison-protocol.md#reviewer-rubric) and
   [FORM-03](../../decisions/forms-cases.md#form-03--local-server-rejection);
   exclude links to prior answers and old run results. Do not grant repo
   access. Keep the coordinator directory, key, hashes by condition,
   profile, log and order private. Freeze the review, UTC and digest before
   revealing the key. Require a quote or artifact per PASS/FAIL/NOT RUN,
   and record compromised blinding without rewriting answers.
6. **Decision.** Missing either original, exact controls, demonstrated
   access boundary, or independent review means **Tier B NOT RUN**. Apply
   the original privacy and archival rules. Report one complete matched
   pair as one trial only; never generalize it into a superiority claim.
