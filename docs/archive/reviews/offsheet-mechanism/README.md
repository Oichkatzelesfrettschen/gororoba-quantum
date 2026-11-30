# Review record: cokernel mechanism of the reciprocal ratio rule (MATH-299, ledger A5-721)

The owner chose `codex` on gpt-daybreak-blue-latest at high effort, and agy on gemini-4-hydrogen-high, on 2026-11-30. Both ran read-only at 43748c34d. codex could not reach the workstation from its sandbox (an ssh configuration ownership error), so it read the code and the record. agy reran `--check` and `--self-test` on the compute workstation (bytes equal, 0 failures). The parent reran both there too, at 155 s and 6 s. The Advisor reviewed last.

## Findings and dispositions

1. `pass` omitted the held predictions P-A4, P-C1, P-C2, P-C5 and P-C6, so a regenerated record with failed central claims would still pass `--check` (codex). Fixed: `pass` requires every held prediction. P-C3, recorded as failed, stays out.
2. The pair (y_8, y_24) is the coordinates that carry mu, not mu itself, which is (y_24, -y_8) after the phase -i of `split_coordinates` (codex). The rotation is invertible, so every dimension holds. Fixed in the docstring and in ledger row A5-721.
3. The self-test runs four mutants, but the documentation said three (codex, agy). Fixed in the docstring and the ledger row; `PREDICTIONS-mechanism.md` keeps its pre-run text.
4. The exchanged-rank guard passed through P-A0 alone, so P-A1 and P-A2 went unchecked (agy). Fixed: the mutant must fail P-A1 and P-A2 on their own. The 1 + u t t0 control gains its known-good partner: 1 - u t t0 divides an invariant factor of the real family.
5. Scope (agy): the Smith-form test covers 12 of 1344 families at six t0. The universal statement and the two-variable form over Q(i)(r, s) remain hypotheses, as the record states.

6. Advisor, last:
   - `pass` still omitted P-A3. Fixed: `verdict_pass` joins every held prediction, P-A0 to P-A4 and P-C1, P-C2, P-C4, P-C5 and P-C6.
   - Nothing showed the gate failing closed. Fixed: the self-test sets each held prediction false in turn and requires `pass` to be false.
   - Ledger row A5-721 now states the Smith-form scope: 12 of the 1344 families.

## Validation at the fixed head

On the compute workstation, under an 8G scope:
- `--out` regenerates the record; only `script_sha256` changes, and `pass` is true.
- `--self-test`: 0 failures.
- ruff format, ruff check and mypy are clean.
