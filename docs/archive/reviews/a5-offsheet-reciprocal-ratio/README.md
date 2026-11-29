# Review record: rank dmu by boost-ratio pair off the sheets (MATH-298, ledger A5-719)

The owner chose the reviewers on 2026-11-29: `codex` on gpt-daybreak-blue-latest at low effort, and agy on gemini-4-neon-low as red team. Both ran read-only at head 547cacb31 on one brief, and `git status` was clean after the runs. The Advisor reviewed last.

## Findings and dispositions

1. The pass flag tested only "rank 26 iff r_P r_Q = 1". A rank of 27 or 29 off the reciprocal locus would have passed. Raised by codex and agy. Fixed: the rule now requires rank 26 on the locus and 28 everywhere else.
2. The counts behind the claim were asserted nowhere, and `open_boosted_points` counted only points that have partners. Raised by codex and agy. Fixed: `counts_as_stated` requires 1512 points, 108864 pairs and distinct pairs, and `pass` binds it.
3. The text called A5-715 a specialization or limit of the rule. Raised by codex and agy. Fixed: the docstring and ledger row now call the agreement heuristic. Along r_Q = c / r_P every c reaches the limit (0, infinity), and only c = 1 gives rank 26.
4. Both reviewers found the data invariant under conjugation: all 324 ratio-pair labels match their conjugates (computed). The rule is conjugation-invariant by algebra. Real points carry only the axis ratios c b / a, so off-axis ratios lie outside the real geometry. agy's off-axis probe at r_P = 1 + i is recorded as a hypothesis, since its construction is not in the tree.
5. `--self-test` reruns the full enumeration (agy). Kept: it follows the pattern of the sibling records, and the cost is about 5 minutes.
6. Mechanism (hypothesis, open):
   - codex: two pivots of dmu carry the factor 1 - r_P r_Q.
   - agy: at r_P r_Q = 1 the two extra cokernel directions have nonzero mu component in the split coordinates, while at product -1 every cokernel vector has mu = 0.
   - Cheapest test: build dmu symbolically over Q(i, r, s) for one combinatorial family, or record dim pi_mu(coker dmu) at one pair per ratio pair.

Validation after the fixes, on the compute workstation:
- `--out` rewrote the record; it changed the new `counts_as_stated` field and the script digest.
- `--self-test` rejected 3 of 3 mutants.
- `--check` found the bytes equal.
- ruff format and ruff check were clean.
