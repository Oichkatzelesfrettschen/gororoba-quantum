# Predictions: invariant Hermitian forms under a complex twist at k = 3

Written 2026-12-11T02:05:50Z, before the first run of `scripts/a5_twist_hermitian_form.py`. A scratch prediction of
2026-12-11T00:49:29Z named Q = I and 3 I (dimension 1), the scalar (1 + 2 i) I (dimension 0) and the non-scalar twist
diag(1, 2i, 1, ...) (dimension 0), and a scratch run had already computed the six cases that this record uses (it added
i I and two non-scalar twists other than the predicted one) before this file was written. The retained script adds no case, so the six outcomes were not
new evidence of this record; the prediction entered the repository when this file was written, before the retained
run, and the retained run adds a replayable exact record and verdicts G1 to G5. Notation follows
[the real-form record](README.md): n = 2^k, L^Q_u v = (uv + vu)/2 + Q((uv - vu)/2), and A5-745 states that the real
symmetric space F(Q) is R I at scalar Q and 0 otherwise.

## Setting

At k = 3 (n = 8) take a complex diagonal Q on the pure coordinates 1 to 7. H(Q) is the space of Hermitian 8 x 8 matrices
H = S + i A (S symmetric, A antisymmetric, 36 + 28 = 64 real unknowns) with (L^Q_(e_i))^dagger H + H L^Q_(e_i) = 0 for
the seven pure basis units. The rank over Q of the real and imaginary parts of the system gives dim H(Q) = 64 - rank.

## Predictions

- **G1 (controls).** dim H = 1 at Q = I and Q = 3 I, and the identity matrix lies in H.
- **G2 (non-real scalar).** dim H = 0 at Q = i I and Q = (1 + 2 i) I. The expectation is a hypothesis from the real
  case: the adjoint of the twist term carries the conjugate of Q, which suggests that only real scalar Q keeps a
  kernel. The record does not derive the block reduction of the Hermitian equation (the scalar equation forces
  Re b = 0 for the mixed block b, and the further steps b = 0 and D = a I stay open here); the exact ranks decide each
  case. A nonzero H here refutes the prediction.
- **G3 (non-scalar).** dim H = 0 at the two non-scalar complex diagonal twists diag(i, 1, ..., 1) and
  diag(1 + i, 2, 1 - i, 1, 1, 1, 1). A nonzero H refutes the Hermitian analogue of A5-745.
- **G4 (counts).** The system has 64 unknowns and rank 63 or 64.
- **G5 (criterion agreement).** dim H = 1 exactly at the real scalar cases, so the criterion A5-745 agrees on all six
  when "scalar" is read as "real scalar".
- **Scope.** Six cases at k = 3; the six cases leave other levels, non-diagonal Q and non-Hermitian forms untested.

## Control that can fail

A sign flipped in one entry of one operator at Q = I must remove the kernel: dim H = 0 and the identity no longer
invariant (the self-test).

## Revision after review

The verdict keys of the record follow G1 to G5 above. The first record named its verdicts differently (G2 merged the
non-real scalar and non-scalar groups, and G3 and G4 named the counts and the criterion agreement), and its verdicts
passed with a case missing. The verdicts now require exactly the six named cases. No prediction or threshold changed.
