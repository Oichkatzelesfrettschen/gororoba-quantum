# Predictions: rank counts of the signatures of A_4 over F_3

Committed with [signature_classes.py](signature_classes.py) before any exhaustive histogram is computed.

## What is already known

A sample of 2,000 isotropic elements for each of three signatures (gororoba-math
`docs/archive/reviews/reduced-coefficients-char-two-counts/record.md`, probe 4) reads rank(L_x) in {8, 10, 12}, with
rank 8 at 14 elements for g = (-1, -1, -1, -1), 3 for (1, 1, 1, 1) and 5 for (1, -1, 1, -1).

## Argument

Every octonion algebra over F_q is split, so A_3(F_q; g_1, g_2, g_3) does not depend on the nonzero parameters, and an
isomorphism of A_3 that respects conjugation extends to the doubles with one g_4. The map (a, b) -> (a, cb) changes g_4
by c^2. So the sixteen signatures over F_3 form at most two classes, by the sign of g_4, and the first and the third
sampled signature are isomorphic.

For x = (a, b) with N(x) = N(a) - g_4 N(b) = 0 and both norms nonzero, let a and b lie in a quaternion subalgebra B.
The kernel of L_x has dimension 4 on B + Bl. On the complement it is decided by a commutator of a and b, which has
determinant 1: the kernel there is 0 unless the commutator is unipotent, 4 when a and b commute and 2 when the
commutator is unipotent and not 1. An element a = s + v with v nonzero, pure and null satisfies N(a) = s^2, and the b
of F[a] have square norms, so such commuting pairs exist only when g_4 is a square.

## Predictions

- SC-1: the constructed map preserves all 256 basis products for each of the 16 signatures.
- SC-2: g = (-1, -1, -1, -1) and g = (1, -1, 1, -1) have equal histograms over all nonzero elements, for every norm.
- SC-3: isotropic elements have rank 8, 10 or 12 alone.
- SC-4: the rank-8 counts at g_4 = 1 and g_4 = -1 differ. No sign is predicted: the count of commuting pairs favors
  g_4 = 1, and the sample favors g_4 = -1.

SC-1 or SC-2 failing refutes the argument or the code. SC-4 failing leaves the isomorphism question open, since equal
histograms prove nothing. SC-4 holding decides it: the two algebras are not isomorphic.
