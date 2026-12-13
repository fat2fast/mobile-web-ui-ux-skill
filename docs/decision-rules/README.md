# Reviewing a mobile UX decision

[Decision pilot](pilot.json) · [JSON Schema](pilot.schema.json) · [Feedback form](../../.github/ISSUE_TEMPLATE/mobile-ux-feedback.yml) · [P06-01 and P06-08](../phases/p06-distribution-quality-scaling.md)

Use these pairs to check whether a proposal changes when the **task** changes.

| Decision | First case | Counterexample |
| --- | --- | --- |
| [Data display](../../references/decisions/data-display.md) | [DATA-01](../../evals/decisions/data-display-cases.md): locate one order | [DATA-02](../../evals/decisions/data-display-cases.md): compare the same metric across products |
| [Forms](../../references/decisions/forms.md) | [FORM-01](../../evals/decisions/forms-cases.md): send a short message | [FORM-02](../../evals/decisions/forms-cases.md): revisit a checkout stage without losing state |

The playbooks and [decision contract](../../references/decision-contract.md) remain authoritative. This snapshot is for maintainers, not an installed rule engine, browser support matrix or framework guide. Removing it does not change skill behavior.

## Read the evidence

Each ID names a heading in its evidence file. Read `when` and `unless` together. Check that `reject` explains why a feasible alternative is weaker **in that case**, then review `limits` before applying the choice elsewhere. If both recommendations seem to apply, confirm the primary task rather than choosing by rule order.

All records summarize this repository's own [MIT-licensed material](../../LICENSE) at `source_revision`. The shared `reviewed_on` date records this review, not a test run. The assessment is always `INFERRED`: historical fixture results do not verify a different build or a real device. This is not a repository-wide license audit. Keep external material out of this pilot; check origin, license and attribution separately before proposing reuse.

## Check a change

Run from a checkout named `mobile-web-ui-ux-skill`. The second check needs Python with `jsonschema` 4.x supporting Draft 2020-12, only for reviewing this pilot. It rejects missing fields, duplicate IDs, mismatched references and missing case headings. It cannot decide whether the trade-off is sound. On refresh, review both sides of each pair against the same revision before updating the date and SHA.

```bash
python3 scripts/validate_skill.py
python3 - <<'PY'
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

folder = Path("docs/decision-rules")
data = json.loads((folder / "pilot.json").read_text(encoding="utf-8"))
schema = json.loads((folder / "pilot.schema.json").read_text(encoding="utf-8"))
Draft202012Validator.check_schema(schema)
validator = Draft202012Validator(schema, format_checker=FormatChecker())
validator.validate(data)
if validator.is_valid({**data, "assessment": "PASS"}):
    raise ValueError("A design review must not count as an executed test")
seen = set()
for row in data["rules"]:
    key, category = row["id"], row["category"]
    if key in seen:
        raise ValueError(f"Duplicate decision: {key}")
    seen.add(key)
    if row["source"] != f"references/decisions/{category}.md" or not Path(row["source"]).is_file():
        raise ValueError(f"Check the playbook for {key}")
    if row["evidence"] != f"evals/decisions/{category}-cases.md":
        raise ValueError(f"Wrong case file for {key}")
    cases = Path(row["evidence"]).read_text(encoding="utf-8-sig").splitlines()
    if sum(line.startswith(f"## {key} ") for line in cases) != 1:
        raise ValueError(f"Missing or ambiguous case: {key}")
print(f"Checked {len(seen)} decisions; no UI tests run.")
PY
```

## Triage public feedback

Use the same form for bugs, new scenarios and rule proposals so each report identifies a task, version, environment, reproduction and check scope. A checked box is not a privacy review.

1. **Protect private data first.** Do not quote or copy sensitive material into fixtures. Request a synthetic example instead. A public issue does not authorize access to a consumer project or bypass the [separate pilot review](../installation/cross-project-feedback.md).
2. **Reproduce before generalizing.** If steps or version are missing, mark `NEEDS_REPRO`. If the claim goes beyond the observations, mark `INSUFFICIENT_EVIDENCE` and name the missing check. Prioritize blocked tasks, lost work and inaccessible controls over preferences.
3. **Decide what should change.** Separate decision errors from implementation or verification failures. Keep product-specific constraints local. For a reproducible skill defect, record the failing case and a nearby case that must not change. For a proposal, identify when to reject it. Follow [Contributing](../../CONTRIBUTING.md) and report untested behavior as `NOT RUN`.
