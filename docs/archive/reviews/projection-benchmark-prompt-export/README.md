# Review record: projection benchmark prompt export (pull request 1158)

The owner selected no command-line reviewer for this pull request; the Advisor reviewed it last. The Advisor read
commit `84426178bd5e5b93bb330b75fe0b48951f256538`: the changed lines of `scripts/projection_identifiability_benchmark.py` (fixtures, export, pairing,
leak check, parsing, grading and the command line). It did not read the test file line by line.

## Findings and resolution

| Finding | Verdict against the source | Resolution |
|---|---|---|
| The prompt file and the key store one digest of the sorted item-id list, and the ids are positional (`item-01` to `item-06`), so any six-item key pairs with any six-item prompt file | Confirmed: `check_pair` compared the two id digests and the id lists only | The key carries `prompt_items_sha256`, the sha256 of the canonical prompt items, and `check_pair` recomputes it; a test edits one observed value under unchanged ids and requires the refusal |
| A submitted `1/0` matches the rational pattern, and `Fraction("1/0")` raises `ZeroDivisionError`, which neither `grade_against_key` nor `main` catches | Confirmed by reading `_parse_rational` and the two `except` clauses; the traceback was not executed before the fix | `_parse_rational` returns no value for a zero denominator, so the item scores 0; a test requires that and that the other five items still pass |
| The 5D prompt items carry `witness_affine_rank`, the grader enforces it, and the question text said "no further constraint on X" without defining it | Confirmed: `grade_submission` checks `affine_rank(witness) == required_affine_rank` | The question states the requirement on the witnesses |
| Whether a valid witness pair other than the reference pair scores 1 | Not covered by a test | A test submits the reference witness b with 3b - 2a and requires a pass |

## Hosted Codex round

Codex reviewed commit `9ef0930b4e` and posted two findings; both are fixed in `ef970f22f`.

| Finding | Verdict against the source | Resolution |
|---|---|---|
| P1: the per-item grading loop is a serial loop over independent CPU-bound items, which the repository guide routes through `parallel.py` | Confirmed: the loop of `grade_against_key` called `_grade_key_item` directly | `_grade_key_item_worker` runs through `ordered_map` with `min_items=8`, in sorted item order; a key defect still propagates |
| P2: a twist-map key `1/0` passes the pattern and `Fraction(k)` raises `ZeroDivisionError` past both handlers | Confirmed: `_parse_twist_map` built the key with `Fraction` directly | keys parse through `_parse_rational`; a test requires score 0 on that item and a pass on the other five |

## Limits

The public script holds every fixture, so the export blinds only a solver that sees the prompt file alone. The digests
prove that a prompt file and a key were exported together, not who exported them. Three benchmark families are left
out because no grading rule scores them.
