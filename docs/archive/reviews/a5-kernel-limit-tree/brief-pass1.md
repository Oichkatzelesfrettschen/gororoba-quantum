# Brief: kernel-limit tree record of gororoba-quantum PR 1384 (branch a5/kernel-limit-tree, head b6ed5c031)

Read first: WORKSPACE/AGENTS.md, then the sections of
INFRASTRUCTURE/workspace/reference.md on comments, commits and pull
requests, then INFRASTRUCTURE/workspace/reviews.md, then AGENTS.md and
ci/AGENTS.md of this worktree. Work read-only: change no file except your report; never commit, push, stash, submit to
a provider or start a cloud resource; spawn no subagents. You may run git and
$PYTHON (export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096,
GOROROBA_WORKERS=2); keep each computation under 10 minutes, in a scratch directory outside every repository. No random
draw is needed.

Material: this worktree (WORKTREE); the diff is
`git diff origin/main...HEAD` (commits 577cb44a0 predictions, b6ed5c031 producer and record). Files:
scripts/a5_kernel_limit_tree.py, docs/evidence/a5-kernel-limit-tree/{predictions.md,README.md,result.json},
tests/scripts/test_a5_kernel_limit_tree.py, ledger rows A5-781 to A5-785 of
docs/evidence/a5-exceptional-fibers/ledger.tsv, two entries of ci/gates.json, one row of docs/README.md. Context
records: docs/evidence/a5-nullity-transitions/README.md (statements 3 to 8), docs/notes/cd_phase_degree.md (recursion
(R), Lemma 1), docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/README.md (A5-741 arcs).

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. Certificate lemma: for a polynomial matrix A(s), the s^0 coefficients of polynomial kernel vectors lie in the limit
   of ker A(s) as s -> 0; once their span reaches the nullity of A(s_1) at one rational s_1, that span is the limit and
   the generic nullity equals it. Status: written argument (README "Certificate"), implemented in `certificate`.
   Falsifier: a polynomial matrix where the span reaches nullity(A(s_1)) but differs from the limit, or code that
   computes something else (block layout of the system, head extraction).
2. Valuations: the truncated jet map mod r^(N+1) has kernel dimension g (N+1) + sum min(v, N+1) over the positive finite
   valuations; `valuations` inverts this. Status: written argument, function `valuations`, `jet_kernel_dimensions`.
   Falsifier: an off-by-one in the inversion or in the block-Toeplitz layout.
3. E2 to E5 at e_1 + e_10 (counts 514/384/32; 6 planes, traces 0, 2, 4, 3 complementary pairs, statement-3 pair;
   second order 164/200/20, 2 planes among the 6, 4 constant). Status: computed exact. Support: result.json,
   `validate`. Falsifier: an independent recomputation that differs; the second-order X_w formula
   X = -L0^T (L0 L0^T + K K^T)^(-1) Lw K failing L0 X = -Lw K (the code checks it), or the second-order condition being
   misderived when K is not orthonormal.
4. E6 prefix form of sign rows: recursion and unrolled indicator form match cd_core for n <= 10; at most 2(n-1)
   indicators, the maximum exactly at odd m for n >= 2; the dropped-partner mutant mismatches on 2^(2n-1) pairs.
   Status: computed exhaustive plus a deduction claimed for every n (ledger A5-783, primes "any"). Falsifier: a
   mismatch, or the "every n" deduction not following from (R) and Lemma 1.
5. E7 arcs over Q(i): generic nullity 5, 5, 5, 7; valuations {1,1,1,1}, {1,1,3,3}, {1,1,3,3}, {1,1}; half-sum equals the
   retained ten-Pfaffian orders 2, 4, 4; bilinear block complex rank 4, 2, 2, 2; b and c limit planes differ. Status:
   computed exact. Falsifier: a parse error of map-wm-qi.sing or of the arcs (the j^2 = -1 reduction in
   `arc_coefficients`), or a real-form error.
6. Every README and ledger sentence has a `require` behind it in `validate`, and each self-test control fails on its
   mutant for the stated reason. Falsifier: a sentence with no require, or a control that passes for another reason.

## Questions to answer

- Defects in code, claims and records, with file:line; quantifiers wider than the code (README "Scope and limits",
  ledger rows A5-781 to A5-785).
- Is the README's "Proposed: a quantum readout" paragraph labeled and bounded correctly, or does it claim more than E6
  supports (block-encoding size, gap)?
- Conjecture where nothing is posited: structure the 6 planes, the 2 second-order planes and the 164/200/20 split
  suggest; each with its falsifier and cheapest test.
- Novelty: which statements reduce to the nullity-transitions record's statements 3 to 8 or to cd_phase_degree.md.

Report ranked by consequence, every claim tied to a file:line, a command with its output, or a theorem name, each
marked proved, computed, measured or hypothesis. Write it to the report path the launcher names, under 150 lines.
