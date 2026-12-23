# Review brief: every-level compression law, resolved head (gororoba-quantum PR 1390, head fcb3705df)

You review a public mathematics record. You see only this brief: every source you need is inlined below with its
repository-relative path. Write a Markdown report: one numbered finding per defect, each quoting the line it attacks,
the claim it refutes, your reasoning or computation, and a severity (blocking, important, nit). Then list any
structure the record misses, each with its cheapest test.

## Claims to attack, each with its falsifier

1. Statement 9 of the README: for every Cayley-Dickson level n >= 2, every zero divisor y (and y = 0) and every pure w,
   the compression of L_w to ker L_y has characteristic polynomial s(x^2)^2. Falsifier: a gap in the written argument.
2. Statement 6: the 30-unit anticommutant has the dimension of the commutant plus that of the 31-unit anticommutant at
   every point, because conjugation by J_K splits it. Falsifier: a step of the splitting that fails, e.g. conjugation
   by J_K not preserving the 30-unit anticommutant.
3. Statement 11 and K15: the roots of s are -(alpha_j^2 + w_h^2), so a change t of the e_h coefficient gives
   s_t(u) = s_0(u + t^2) and the discriminant depends on w' alone; s is squarefree exactly when every eigenspace of
   C_(w')^2, its kernel included when nonzero, has dimension 4. Falsifier: an eigenspace count or a multiplicity that
   the argument gets wrong, or a shift_check implementation that would pass a wrong shift.
4. K14 (statement 10): the second A_7 box reaches nullity 28, and the record reads the mechanism there. Falsifier: a
   scan range or first-point rule in the code that differs from the README text.
5. validate holds a require for every README number. Falsifier: a README number with no require in the script diff.
6. The research_state claim a5-compression-spectral-law and the pin move to gororoba-math ac1345cd6 state the evidence
   class correctly: published theorems, kernel-checked in part, plus a written step. Falsifier: wording that claims
   more than a written step from cited theorems, or a source the claim calls verified that the repository cannot
   verify.

## Inlined sources

The brief as sent then inlined, at commit fcb3705df: `docs/evidence/a5-kernel-branching/README.md` whole, the fifth and
sixth revisions of `docs/evidence/a5-kernel-branching/predictions-revision.md`, and `git diff origin/main...HEAD` of
`scripts/a5_kernel_branching.py` and of `tests`, `ci`, `docs/state` and the findings ledger (64,698 bytes in all).
