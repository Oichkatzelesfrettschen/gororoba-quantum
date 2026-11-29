# Review record: rank dmu by boost-ratio pair off the sheets (MATH-298, ledger A5-719)

The owner chose the reviewers on 2026-11-29: `codex` on gpt-daybreak-blue-latest at low effort, and agy on gemini-4-neon-low as red team. Both ran read-only at head 547cacb31 on one brief, and `git status` was clean after the runs. The Advisor reviewed last.

## Findings and dispositions

1. The pass flag tested only "rank 26 iff r_P r_Q = 1". A rank of 27 or 29 off the reciprocal locus would have passed. Raised by codex and agy. Fixed: the rule now requires rank 26 on the locus and 28 everywhere else.
2. The counts behind the claim were asserted nowhere, and `open_boosted_points` counted only points that have partners. Raised by codex and agy. Fixed: `counts_as_stated` requires 1512 points, 108864 pairs and distinct pairs, and `pass` binds it.
3. The text called A5-715 a specialization or limit of the rule. Raised by codex and agy. Fixed: the docstring and ledger row now call the agreement heuristic. Along r_Q = c / r_P every c reaches the limit (0, infinity), and only c = 1 gives rank 26.
4. Both reviewers found the data invariant under conjugation: all 324 ratio-pair labels of the axis tally match their conjugates (computed). The rule is conjugation-invariant by algebra.
5. `--self-test` reruns the full enumeration (agy). Kept: it follows the pattern of the sibling records, and the cost is about 5 minutes.
6. Mechanism (hypothesis, open):
   - codex: two pivots of dmu carry the factor 1 - r_P r_Q.
   - agy: at r_P r_Q = 1 the two extra cokernel directions have nonzero mu component in the split coordinates, while at product -1 every cokernel vector has mu = 0.
   - Cheapest test: build dmu symbolically over Q(i, r, s) for one combinatorial family, or record dim pi_mu(coker dmu) at one pair per ratio pair.

7. Advisor, last, at 6c26b53a2:
   - The sentence "real points carry only the axis ratios" was false. The point x + x~1 + x~2, built from both twins of one u-sheet x, lies in VB with nullity 12 and ratio -1 - i (computed on the workstation). The sentence is removed from the docstring, ledger and record.
   - Prediction P-R4 was written in a6667646e, before the run, and names agy's spot check as its origin. It held: of the 118272 pairs with an off-axis factor, 2688 have rank 26, all with r_P r_Q = 1, and the rest have rank 28.
   - The ledger basis now cites the grok probe from its own review record and keeps its six ratio pairs.
   - `script_sha256` in the record matches the committed script.

Validation at the final head, on the compute workstation:
- `--out` gave 2184 points and 227136 pairs, with the axis subset equal to the first run.
- `--self-test` rejected 3 of 3 mutants at a6667646e. The later commits change only formatting and the docstring.
- `--check` found the bytes equal.
- ruff format, ruff check and mypy were clean.

## Hosted Codex round (head bea59874b)

1. P2, `vb_offsheet_ratio_rank.py`: `pass` ignored P-R4, so a record refuting P-R4 would still exit 0. Fixed: `pass` now requires P-R4. The rerun on the compute workstation gave `pass` true and `--check` bytes equal, and the stored script digest matches the committed file.
