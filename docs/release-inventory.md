# P06-07 · Distribution inventory and open notice checks

[Release decision](release-process.md) · [Contribution rules](../CONTRIBUTING.md)

**Engineering inventory, not a legal opinion or clearance.** Reviewed
[548a9bf](https://github.com/fat2fast/mobile-web-ui-ux-skill/commit/548a9bf9be0c42171edbfa651c6930fbc59248dc),
2026-12-13. Recheck the actual files being distributed, not just the package name.

## Project-local install

The [installer](../scripts/install-skill.py) includes [SKILL.md](../SKILL.md),
27 files under [references](../references/), the contributors’ [MIT notice](../LICENSE)
and [pilot-evidence.py](../scripts/pilot-evidence.py). The one shipped Python
helper imports only the standard library. At this revision: **30 files,
105,470 bytes**. Manifest SHA-256:
`a996b6aa68c90d1fb6d42856f01830b6e278337aa7b1655ae2fc01150032cd70`.
The [smoke check](../scripts/tests/smoke_install.py) hashes sorted lines of
`file_sha256`, two spaces, relative POSIX path and LF. Run from a clean
checkout: the installer walks the whole references directory, not just tracked files.

Keep the MIT notice with the package. Guidance cites W3C, RFC Editor,
MDN, web.dev and WebKit, e.g. [accessibility](../references/accessibility-checklist.md),
[forms](../references/decisions/forms.md) and [browser capabilities](../references/pwa/browser-capabilities.md).
Links identify references, not blanket reuse rights. The [four-rule pilot](decision-rules/README.md)
does not establish provenance of every example or passage. **Open:** review
any imported text, examples and code for origin, modifications and attribution.

## Repository and development materials, not installed

- **Fonts:** The [visual harness](../tests/task-ux/visual-fonts.cjs) injects
  [DejaVu Sans Book](../tests/task-ux/fonts/DejaVuSans.ttf) and
  [Bold](../tests/task-ux/fonts/DejaVuSans-Bold.ttf) 2.37. Neither ships with
  the skill. Keep the [embedded notices](../tests/task-ux/fonts/EMBEDDED-NOTICES.txt)
  **and** [existing packaging notice](../tests/task-ux/fonts/LICENSE) with
  the fonts. The latter alone lacks the Arev section. See the
  [byte checks](#dejavu-sans-fixtures) before reviewing a source bundle.
- **Examples and evidence:** 66 tracked PNGs include 43 regression baselines.
  Inspect the [catalog illustration](../evals/fixtures/catalog/src/main.jsx)
  and [PWA icon](../evals/fixtures/pwa-browser/server.cjs) embedded as SVG, not
  just standalone assets. Review screenshot, transcript and sample provenance
  and privacy before republishing examples. A fixture pass is not clearance.
- **Development only:** 13 fixture/implementation lockfiles (including two
  historical retrofits outside the [11-build list](../tests/task-ux/collect-build-results.py))
  and [one test lockfile](../tests/task-ux/package-lock.json). No tracked
  `node_modules` or `dist` tree. Chromium, Node and tooling are not the skill payload.

### DejaVu Sans fixtures

At [22440ab](https://github.com/fat2fast/mobile-web-ui-ux-skill/commit/22440ab4106cb555bfe89bcdf081bf86419b8ac4)
both TTFs match [Ubuntu fonts-dejavu-core 2.37-8](https://archive.ubuntu.com/ubuntu/pool/main/f/fonts-dejavu/fonts-dejavu-core_2.37-8_all.deb)
byte for byte. The package copyright file matches the existing `LICENSE`
apart from two trailing spaces. This identifies matching artifacts, not
the original download route. The `debian/*` stanza describes packaging.

The new notice preserves OpenType name IDs 0 and 13 from **both** fonts.
The Bitstream Vera and Arev sections match [upstream 2.37](https://github.com/dejavu-fonts/dejavu-fonts/blob/0eda8a319c08835009849583cd090bb5b141ce25/LICENSE)
word for word. The embedded introductory spelling “Tavmjung” is unchanged;
the copyright lines say “Tavmjong”. The upstream file also covers a separate
math font not in this fixture. Check notice retention, naming of modified
fonts, standalone sale and promotional use against the full terms. **HOLD**
a source/font bundle on a mismatch or unresolved review; this is not release
approval.

Reproduce offline from the root with Python 3 and fontTools (audit only,
checked with 4.61.1). Compare both platforms, preserving UTF-8 text and LF:
ID 0 + LF + ID 13 + LF is 4,919 bytes. Only two trailing ASCII spaces on
lines 52 and 79 are removed for the 4,917-byte copy.

For the optional package comparison, save the linked Ubuntu archive as
`fonts.deb` and the upstream [raw LICENSE](https://raw.githubusercontent.com/dejavu-fonts/dejavu-fonts/0eda8a319c08835009849583cd090bb5b141ce25/LICENSE)
as `upstream.txt` outside the repo. With `dpkg-deb` available, replace
`audit = None` with e.g. `audit = "/tmp/font-audit"`. Nothing is installed or extracted
to disk.

```sh
python3 -EB - <<'PY'
import io, subprocess, tarfile
from hashlib import sha256
from pathlib import Path
from fontTools.ttLib import TTFont

audit = None
root = Path("tests/task-ux/fonts")
notice = (root / "EMBEDDED-NOTICES.txt").read_bytes()
fonts = {
    "DejaVuSans.ttf": "ae7b7855e115a5966d8b1b3f80f254ccc117ec86f9965e202ee2940453837280",
    "DejaVuSans-Bold.ttf": "5c1247acef7f2b8522a31742c76d6adcb5569bacc0be7ceaa4dc39dd252ce895",
}
for name, digest in fonts.items():
    path = root / name
    assert sha256(path.read_bytes()).hexdigest() == digest
    with TTFont(path) as font:
        for platform in [(1, 0, 0), (3, 1, 1033)]:
            names = font["name"]
            assert names.getName(5, *platform).toUnicode() == "Version 2.37"
            raw = b"".join(names.getName(i, *platform).toUnicode().encode() + b"\n" for i in (0, 13))
            assert sha256(raw).hexdigest() == "32e68a20bbb06fb7b97c55146b75208fbbc5abd91a60030be2707c142f3a9d9e"
            assert [i for i, line in enumerate(raw.splitlines(), 1) if line.endswith(b" ")] == [52, 79]
            assert raw.replace(b" \n", b"\n") == notice
    print(name, "OK")

if audit:
    deb = (Path(audit) / "fonts.deb").read_bytes()
    upstream = (Path(audit) / "upstream.txt").read_bytes()
    assert sha256(deb).hexdigest() == "40049660c194f3b8a2541fc7369efebb10e9f94bdac836a2f38fafedd10fa73a"
    assert sha256(upstream).hexdigest() == "7a083b136e64d064794c3419751e5c7dd10d2f64c108fe5ba161eae5e5958a93"
    data = subprocess.check_output(["dpkg-deb", "--fsys-tarfile", "-"], input=deb)
    with tarfile.open(fileobj=io.BytesIO(data)) as package:
        for name in fonts:
            member = package.extractfile("./usr/share/fonts/truetype/dejavu/" + name)
            assert member.read() == (root / name).read_bytes()
        copyright_file = package.extractfile("./usr/share/doc/fonts-dejavu-core/copyright").read()
        assert copyright_file.replace(b" \n", b"\n") == (root / "LICENSE").read_bytes()
    def sections(text):
        return text.split(b"Bitstream Vera Fonts Copyright", 1)[1].split(b"TeX Gyre DJV Math", 1)[0].split()
    assert sections(upstream) == sections(notice)
    print("Package and upstream sections OK")
PY
```

### Primary notice spot checks

Checked package files in cloud installations matching the [Orders lock](../evals/fixtures/order-dashboard/package-lock.json)
and [browser test lock](../tests/task-ux/package-lock.json). Fingerprints below
are SHA-256 prefixes of the named files, not package integrity values.

| Locked package | Package notices checked |
| --- | --- |
| React and React DOM 19.1.1 | [MIT](https://raw.githubusercontent.com/facebook/react/v19.1.1/LICENSE), each `LICENSE` → `da6d3703ed11` |
| Tailwind CSS and @tailwindcss/vite 4.1.13 | [MIT](https://raw.githubusercontent.com/tailwindlabs/tailwindcss/v4.1.13/LICENSE), each `LICENSE` → `60e0b68c0f35` |
| Vite 7.3.7 | MIT core plus bundled notices in `LICENSE.md` → `a77a1c089806` |
| @playwright/test, playwright and playwright-core 1.64.1 | Apache-2.0 `LICENSE` → `45873d00a0dd`, `NOTICE` → `6d602191187b`; the latter two also include `ThirdPartyNotices.txt` |
| @axe-core/playwright and axe-core 4.14.0 | MPL-2.0 `LICENSE` → `812e9d96e900` and `af175b9d96ee`; axe-core also includes `LICENSE-3RD-PARTY.txt` |

Across all locks, 174 distinct package/version pairs include optional platform
packages. Declared labels: MIT 148, MPL-2.0 13, Apache-2.0 4, BlueOak-1.0.0 4,
ISC 3, BSD-3-Clause 1 and 0BSD 1. These are metadata, **not** 174 independently
reviewed license texts or a list of shipped bundles. If distributing compiled
fixtures, browsers, dependencies or images, review the actual bundle, nested
notices and changes separately before approval.

Recount from the repository root without installing packages:

```sh
python3 -B - <<'PY'
import json, subprocess
from collections import Counter
from pathlib import Path

locks = subprocess.check_output(["git", "ls-files", "*package-lock.json"], text=True).splitlines()
inventory = {}
for path in locks:
    packages = json.loads(Path(path).read_text(encoding="utf-8"))["packages"]
    for key, item in packages.items():
        if key:
            pair = (key.rsplit("node_modules/", 1)[-1], item["version"])
            inventory.setdefault(pair, set()).add(item.get("license", "UNKNOWN"))
print(len(locks), len(inventory), Counter(" / ".join(sorted(v)) for v in inventory.values()))
PY
```
