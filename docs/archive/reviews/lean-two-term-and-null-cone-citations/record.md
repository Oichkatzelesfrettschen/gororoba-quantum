# Lean citations of the two-term law and the null-cone rule: review record

The change appends Lean citations to rows A5-629, A5-630 and A5-631 of `docs/evidence/a5-exceptional-fibers/ledger.tsv`
and adds row A5-766. `workspace/review_tier.py` reads tier T2 (ledger data, one file). Both readers of the pair read
e0c29dea5 on one brief that quoted the diff and the Lean statements; the brief stays in the ignored `docs/local/`.

## Checks behind the rows

- The Lean files and their digests are those of gororoba-math 9a8b4f0ff9c992d75f1946d251137ba530ca4a73, which is
  fully gated: `sh ci/check.sh` passed on it on the compute workstation (463 modules replayed, commit status
  `lean-full-gate`), and the `rocq` workflow passed on the same commit through a dispatch on a temporary branch, since the
  push run of `main` was replaced by a later merge while it waited.
- The sign table of the Lean tower equals `cd_core.cd_sign` on every index pair of levels 1 to 6 (5,460 pairs), by
  `lean/audit/SignTable.lean` and the Python half of `ci/compare_signs.sh` of gororoba-math; a table with its first entry
  negated is rejected at each level. The Rocq half of that script did not run.
- `docs/evidence/a5-exceptional-fibers/ledger.py --check` exits 0.

## Readers

| Reader | Route | Outcome |
|---|---|---|
| agy `gemini-4-neon-low` | `workspace/agy-review.sh` | report, 3 findings; exhaustive check of A5-766 over F_3 (D = 2, 4, 8), F_5 (D = 2, 4) and F_7 (D = 2) |
| opencode `opencode/subq-savant-1.4-free#high` | `workspace/opencode-redteam.sh --visibility public` | report, 3 findings; its shell denied Python and `git show`, so it checked by reading |
| Advisor | `advisor` tool, 7a85d185b | no fault named in the rows; it asked that the push wait for both gate verdicts and that the row id be checked again. It did not rule on the four dispositions one by one |
| Codex | hosted round on PR 1361, 51707c81d | 1 finding |

## Dispositions

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | agy, Savant | A5-766 lists nullities 4, 6, 8 and 10 over complexified A_4, which no file of this repository supports | Fixed: the sentence now cites the null operands e_a + i e_b of A5-629 at D = 16. Savant's proposed text, a real zero divisor of nullity 4, is not taken: that operand has nonzero norm and does not test the rule |
| 2 | agy | A5-766 names conj(x) (x y) for the inclusion of the range of L_(conj x) in the kernel of L_x; that identity gives the opposite inclusion | Fixed: x (conj(x) y) gives the inclusion, and the polarization of conj(x) (x y) the converse |
| 3 | agy, Savant | A5-630 and A5-631 pass from the real nullity to the nullity over C without a reason | Fixed: both rows state that a real matrix keeps its rank over C |
| 4 | Savant | the primes field of A5-766 reads any, although the exact half is stated for characteristic other than 2 | Fixed: `odd`, which `ledger.py` defines as every field of characteristic other than 2 |
| 5 | Codex | the record has no row in the review index | Fixed: the row is added to `docs/archive/reviews/README.md` |
