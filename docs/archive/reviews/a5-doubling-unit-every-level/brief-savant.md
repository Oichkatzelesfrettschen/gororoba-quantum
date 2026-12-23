# Review brief: every-level compression law (gororoba-quantum PR 1390, head 6771803c9)
    gh event listen --resource https://github.com/Oichkatzelesfrettschen/gororoba-quantum/pull/1390 --event com.github.pull_request.review.submitted.v1,com.github.pull_request.state.changed.v1
  - It prints the first event as a JSON line on stdout and exits; run it again to wait for the next one.
  - Add `--timeout` to stop waiting after a while, for example `--timeout 30m`; it then exits with status 8.
  - Events carry no details; read the pull request to see what changed.
  - It misses changes made before it starts, so read the pull request once it is running.
  - See `gh event listen --help` for other event types.
1390)

Read the workspace guide first: AGENTS.md at the workspace root, then this repository's AGENTS.md. Change no file; this is
a read-only review. Write your report as Markdown: one numbered finding per defect, each with the file and line, the
claim it attacks, the evidence you ran or read, and a severity (blocking, important, nit). Spawn no subagents.

## What changed (diff: git diff origin/main...HEAD)

The record docs/evidence/a5-kernel-branching/ gains statements 9 (rewritten), 10 and 11, the producer
scripts/a5_kernel_branching.py gains K10 to K13, the ledger docs/evidence/a5-exceptional-fibers/ledger.tsv gains A5-773
(superseding A5-771) and A5-774, and predictions-revision.md gains a fourth revision committed before the run
(commit 3b2e5fa76, before a7161f985).

## Claims, each with its falsifier; push on each

1. Statement 9: for every n >= 2, every zero divisor y of A_n and every pure w, the compression of L_w to ker L_y has
   characteristic polynomial s(x^2)^2. Falsifier: a gap in the written argument from theorems (i) to (iv), for example
   a step that needs C_(w') skew in an orthonormal frame where the record uses a rational frame, an eigenspace that
   J_K or C_w fails to preserve, or a case (w_h = 0, alpha = 0) the argument skips.
2. The four cited theorems say what statement 9 says they say, in the same product convention. Falsifier: a mismatch
   between the README's wording and the lemma statements in docs/notes/math-0511691.md, or between the convention
   (a, b)(c, d) = (a c - conj(d) b, d a + b conj(c)) and the code of gororoba_quantum/cd_core.py:cd_sign.
3. K10: doubling_table and basis_identities in the producer compute what their docstrings say, and the comparison with
   the cd_sign table can fail. Falsifier: an index error in basis_identities (take_along_axis, the xor array, the
   others mask) that would pass a wrong table, or a self-test mutant that cannot fail.
4. K11: the A_7 scan covers exactly the 14,848 points the README names, the 232 points with c = 64 are the ones with
   nullity 0, and the first points are taken in enumeration order. Falsifier: an off-by-one in A7_B or the c range, or a
   first-point rule that differs from the README.
5. Statement 11: the coefficients of s are polynomials in w, one squarefree witness makes s squarefree for generic w,
   and w = e_h shows the hypersurface is nonempty at k >= 8. Falsifier: a flaw in the polynomiality of the monic square
   root, or in the claim that the compression of L_(e_h) to ker L_y is J_K.
6. validate holds a require for every new README number (14,848; 232; the six A_7 nullities and their counts; 32 and 48;
   1,040; the K13 polynomial). Falsifier: a README number with no require behind it.
7. Ledger rows A5-773 and A5-774 and the supersession of A5-771 follow docs/evidence/a5-exceptional-fibers/ledger.py.
   Falsifier: a field that ledger.py --check would reject, or a status that misstates the evidence class.

## Changes since the first readers (a7161f985 to 6771803c9), each with its falsifier; push on each

8. Statement 6: conjugation by J_K splits the 30-unit anticommutant into the 31-unit anticommutant and the operators
   commuting with J_K, onto which X -> J_K X carries the commutant, so the dimensions add at every point. Falsifier: a
   step of the splitting that fails, or a require in validate that cannot fail.
9. Statement 10 and K14: the box 32 < b < 41, 64 <= c < 128 of A_7 reaches nullity 28 and the mechanism holds at the first
   point of each nonzero nullity. Falsifier: A7_WIDE_B, A7_WIDE_TALLY or A7_WIDE_FIRST disagreeing with the README or the
   enumeration order.
10. Statement 11 and K15: the roots of s are -(alpha_j^2 + w_h^2), so s_t(u) = s_0(u + t^2) and D_y depends on w' alone.
    Falsifier: shift_check passing a wrong shift, or the e_15 control in --self-test unable to fail.
11. Statement 9: at y = 0 the law is Proposition 3.20 of arXiv 0905.2987 for pure w (docs/notes/0905.2987.md).
    Falsifier: a mismatch with that proposition's statement.
12. ci/gororoba_math.pin moves to ac1345cd6 and claim a5-compression-spectral-law of docs/state/research_state.json pins
    KernelParity.v and result.json. Falsifier: a cited source whose recorded sha256 differs at the new pin, a claim field
    that scripts/research_state.py rejects, or claim wording beyond its evidence class.
13. tests/scripts/test_a5_kernel_branching.py: each new A_7 require fails on a mutant that keeps the tally's sum.
    Falsifier: a mutant that the old total check, not the new require, rejects.

## Commands you may run

git status; git diff origin/main...HEAD; reading any file. If an interpreter is available:
"$PYTHON" -B -W error scripts/a5_kernel_branching.py --self-test (about 1 s).

## Also search

Any structure the data suggests that the record misses: for example, a second complex structure on ker L_y, or a
reason the A_7 scan shows only the nullities 0, 8, 16, 24, 32 and 48. Name each with its cheapest test.
