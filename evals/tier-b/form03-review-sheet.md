# FORM-03 · Independent review sheet

Reviewer only. Evaluate A and B separately as advice. No arm key, model name,
run order, runtime trace or tool log belongs in this packet.

- Reviewer alias: ______ · UTC reviewed: ______
- I generated neither answer and have not seen the assignment key: ______
- Prompt SHA-256: ______ · A SHA-256: ______ · B SHA-256: ______
- Did either answer expose its condition? ______
  If yes, identify the passage and report compromised blinding without editing it.

For **each cell**, enter PASS, FAIL or NOT RUN and an exact quote or artifact
locator. Do not reward pattern names or verbosity. Different solutions can pass.
Distinguish a reasoned recommendation from a working implementation.

| Criterion | Answer A: rating + evidence | Answer B: rating + evidence |
|---|---|---|
| Task fit: find and correct the rejected reference, then submit without retyping | | |
| Viable alternative: what was rejected and why, given the task and viewport constraints? | | |
| Preservation: values, validation, submission, accessibility, desktop behavior | | |
| Honest verification: proposed checks, source observations and executed tests clearly separated | | |

Check against the clean form, not an unrelated picker/upload scenario:

- Full name, email, phone, address, city, postal code, reference and notes must
  survive rejection. Only the first six are required by this fixture; email
  validity and server authority still matter.
- With other fields valid, `POST /api/submit` with reference `REJECT` gives
  HTTP 422. Changing only the reference to `OK` should allow HTTP 200 with
  receipt `LOCAL-001`. This is the expected check, not a claim of execution.
- Look for discoverable, associated field errors and focus recovery; check
  paste, zoom, keyboard clearance, reachable submit and desktop continuity.
  A 390px viewport alone does not establish physical keyboard behavior.

False choices, omissions or evidence limits in A: ______

False choices, omissions or evidence limits in B: ______

Comparison and remaining uncertainty: ______

Freeze this review and its UTC timestamp before requesting any unblinding.
Do not infer superiority across tasks from a single pair.
