# Review brief: isomorphism classes of the sign choices of A_4 over F_3

Read-only review. Change no file. Material: the worktree (the reviewed worktree), `git diff origin/main...HEAD`:
docs/evidence/cd-signature-classes/{README.md,predictions.md,result.json,signature_classes.py},
tests/scripts/test_cd_signature_classes.py, ci/gates.json, ci/pr_checks.sh, docs/README.md. The table helpers come from
scripts/a5_nilpotent_idempotent_counts.py. For each claim give a verdict (confirmed, falsified, unverified) with file and
line, attack it with its falsifier, then list defects by consequence.

1. At most two classes: A_3(F_q; g_1, g_2, g_3) is one algebra for all nonzero parameters over F_q of odd order, an
   isomorphism of it that respects conjugation extends to the doubles with one g_4, and the script's map is checked on all
   256 basis pairs. Falsifier: a step of the argument that fails (the existence of v, its orthogonality to B, the
   conjugation), or a signature the script does not cover.
2. `ranks` returns the rank over F_3 of L_x for every column of x. Falsifier: an input, a pivot case or a sign where the
   two bit planes stop representing the row, or a self-test that passes on a wrong routine.
3. The histograms cover every nonzero element once: the numbers 1 to (3^16 - 1)/2 in balanced ternary meet each pair
   {x, -x} once. Falsifier: a missed or doubled element, or a total that the check of the norm counts would not catch.
4. Unequal histograms prove that the algebras are not isomorphic. Falsifier: an isomorphism that does not carry L_x to a
   conjugate, or that moves an element between ranks.
5. The substitution u = c + e conj(d), w = c - e conj(d) splits (a, a / e)(c, d) = 0 for a pure into an anticommutator and
   a commutator equation when 2 is invertible and g_4 = e^2. Falsifier: expand the product rule and find a sign or a factor
   that disagrees.
6. Prior work: the README says that Theorem 2 of R. B. Brown (Pacific J. Math. 20 (1967) 415-422) covers t = 4, 5, 6 in
   characteristic other than 2 and 3. The theorem reads: "For t = 4, 5, 6 and for ground fields of characteristics not two
   or three A_t = A_(t-1){g} and A'_t = A'_(t-1){g'} are isomorphic if and only if A_(t-1) and A'_(t-1) are isomorphic and
   g = c^2 g' for c in the ground field." Falsifier: a sentence of the README wider than this theorem or than the count.
7. The README reports the failed prediction SC-3 and marks what was added after the run. Falsifier: a sentence that
   presents a later finding as predicted.

Also ask whether the count is a corollary of something elementary that makes the enumeration unnecessary, for example a
one-line invariant that separates the two classes in characteristic 3.
