# Review brief: cd-gram-level-spacing (public repository gororoba-quantum)

Branch cd/gram-level-spacing against origin/main; the checkout you start in is that branch. Read-only: change no tracked
file, commit nothing, push nothing. Write scratch files outside the repository. Read AGENTS.md of the repository first.
Run code where it settles a question; Python is python3 with OPENBLAS_NUM_THREADS=1 and GOROROBA_WORKERS=2. Skip --out and
--check of the producer (about 5 minutes); --self-test and the test file are quick. Spawn no subagents.

Files: docs/evidence/cd-gram-level-spacing/{predictions.md,README.md,result.json}, scripts/cd_gram_level_spacing.py,
tests/scripts/test_cd_gram_level_spacing.py, two entries of ci/gates.json, one row each of ci/test_seconds.tsv and
docs/evidence/qrng_seeds/allocations.json, one bullet in docs/evidence/cd-gram-moment-levels/README.md, and a move of two items
in docs/archive/reviews/cd-gram-rescaled-sampler/record.md.

Try to falsify each claim. For each, say what you ran or read, and what you found.

1. The theorem "the fold" in the README, for every n >= 4 and every real x without half units. Check each proof step: the
   conjugation identity for R_b off e_0, the anticommutation of K with L_c, the conjugate of f_s(u), the first half of
   (1 - i s K) L_c e_u, the signs of y+ and y-, and the count of basis vectors. Falsifier: one operand, or one wrong step.
2. The symmetry class: M is complex antisymmetric, A = (x_0^2 + x_t^2) I + L_x'^T L_x', and L_x' / sqrt(mu) is antiunitary with
   square -1. Falsifier: a missing condition.
3. X1 to X3 as coded in exact_item check what the README says, for every operand by linearity. Falsifier: a mutant of the
   identities that exact_item accepts.
4. commutant_count returns the dimension of the commutant of the letters. Falsifier: one support where it differs from
   cd_gram_fixed_space.commutant_dimension or group_route.
5. The statistics: levels per pair, the dropped zero, the merge tolerance, the standard error over samples, the paired
   difference, and independent generators per family. Falsifier: a bias or a shared stream that moves a verdict.
6. The causal reading in "What it does to the ratio", items 2 to 4. Look for a simpler explanation, a control that holds for the
   wrong reason, and a sentence stronger than its data. "Where the model falls short" states the known gaps; is anything
   missing there?
7. The predictions were fixed before the data, and the README reports them as they were written. Compare the windows in
   predictions.md with verdicts() item by item.
8. Every number in the README follows from result.json.

Also ask whether the fold is a known or elementary fact under another name, and name the source if you can open one.

Report findings by severity, each with file and line, the evidence, and the smallest fix. Then list the claims you could not
falsify and how you tested them.

End the report with one last line: `VERDICT: proceed` or `VERDICT: fix first`.
