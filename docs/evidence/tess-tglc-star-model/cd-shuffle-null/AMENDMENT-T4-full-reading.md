# Reading of the full T4 verdict (written 2026-12-22T05:48:58Z, during the run)

This record states what a verdict of [AMENDMENT-T4-full.md](AMENDMENT-T4-full.md) supports. The cores, units, statistic
and bands of that amendment and of [ERRATUM-T4-full.md](ERRATUM-T4-full.md) are unchanged, and the result record reports
the registered verdict word per family.

State at writing: 126 of the 448 off-diagonal score files exist. The author of this record listed their names and
opened none of them. No branch holds a RESULT-T4-full.md. The reading entered the README of this directory in
commit 766398d72 (commit time 2026-12-22T03:52:53Z); this file gives it a dated record of its own.

## Reading

- Fails: the pooled mean lies outside 0.5 +- 0.141, and exchangeability of the family with the reversed pass is rejected
  at the registered 3 sd.
- Holds: the pooled mean agrees with exchangeability. The mean is a necessary condition only, so this verdict does not
  establish exchangeability. It is a diagnostic, and by itself it admits no family as a source of null core maxima.
- The sentence of the amendment under "Scope of use" that begins "a family that holds supplies at most 127 units" is
  read as an upper limit on supply. Admission also needs the complete maximum calibrated on held-out null fields with
  the same selection and preprocessing.

Reason (exact counterexample): with the reference at 0 and the four shuffle maxima a random permutation of (-2, -1, 1, 2),
k_c = 2 at every core. The pooled mean is exactly 0.5 and the family holds, while the reference is never the largest of
the five; exchangeability gives it that rank with chance 1/5.

## Reported beside each verdict

1. The histogram of k_c against 11.2 per bin (registered in the amendment).
2. The between-core correlation of k_c (registered in the erratum), over edge-adjacent off-diagonal cores.
3. The number of ties; a tie counts as not below the reference.
4. The fraction of the 56 cores at which each unit's maximum lies below the reference. PREDICTION-T4-full-2adic.md
   (branch tess/cd-shuffle-t4-full, written 2026-12-22T03:47:27.592Z) names an unsigned unit fraction below 0.366 as
   evidence against its mechanism; that is a count of 20 or fewer of 56. The signed fractions carry no prediction.

Against this reading: a proof that the registered mean band implies exchangeability of the five maxima, which the
counterexample excludes.
