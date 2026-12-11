# Predictions: the sedenion zero-divisor predicate on 12000 integer samples

Written 2026-12-11T02:08:10Z, before the first run of `scripts/cd_sedenion_nullity_predicate.py`. A scratch prediction of
2026-12-11T00:51:40Z (python-flint ranks, seeds 1 and 2, unretained) held K1, K2 and the left-nullity predicate and marked
the right nullity as exploratory ("no prediction beyond symmetry guess"); K3 (equality as a verdict), the six classes of
K4 and their zero mask entered when this record was written, after the scratch run. This record retains the check with
its own seed (see the revision below) and sample digests. It extends the sedenion section of [README.md](README.md) (invariant 1), which checks the
predicate on every two-term element and on 200 integer points, and leaves `result.json` and its siblings unchanged.
Notation: a = (p, q) in A_4 with octonion halves p and q, L_a and R_a left and right multiplication under
`cd_core`, nullity = 16 - rank over Q.

## Predictions

- **K1 (controls).** e_1 + e_10 has left and right nullity 4, and e_1 has left and right nullity 0.
- **K2 (predicate).** On every sample the left nullity is 4 when Re p = Re q = 0, |p|^2 = |q|^2 and <p, q> = 0, and 0
  otherwise. Refutation: any nullity outside {0, 4} or any predicate mismatch.
- **K3 (symmetry).** The right nullity equals the left nullity on every sample. This is a guess of symmetry with no
  derivation; a difference on one sample refutes it and leaves K2 untouched.
- **K4 (counts).** Six classes of 2000 integer vectors (the five structured classes draw each entry as zero with
  probability 0.55 and otherwise uniformly in -2..2, and reject the zero vector): the predicate true (rejection sampling, entries in -2..2, not
  deduplicated), each of the four conditions violated alone (four classes) and uniform entries in -3..3. All 2000 of the
  first class satisfy the predicate and none of the four single-violation classes does.
- **Scope.** The finite samples support the predicate and prove nothing beyond them. The uniform class tests the
  generic case, where the predicate is false with probability near one.

## Control that can fail

A sign flipped in one entry of one operator at e_1 + e_10 must change the nullity from 4, for L_a and for R_a (the
self-test). A mutated verdict input must fail the verdicts.

## Revision after review

The seed of the record is its own QRNG value (draw 2026-11-28T081947Z, index 301), and the samples differ from the first
record's. The verdicts of K4 now check, per class, how many samples hold each of the four conditions (all four in the
predicate class, all but the named one in each violation class), so a misclassified or short class fails. No prediction
or threshold changed.
