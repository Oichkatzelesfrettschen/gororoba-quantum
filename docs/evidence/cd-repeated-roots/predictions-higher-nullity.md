# Predictions: repeated roots at nullity 12 and above

This file is committed after R1 to R5 of [predictions.md](predictions.md) were read and before the code for R6 and R7
exists. The notation is the one of that file.

## What was read before this file

- R1 to R5 hold. In R4 the two A_7 boxes hold no nullity-8 point that meets the criterion, so they test one direction.
- Exploratory, exact arithmetic, four-term points of A_6. At nullity 8, 61,896 points, s has a repeated root for w1 and w2
  exactly where the criterion of R4 holds: 2,688 points with M = 0 and 1,344 with a line of matrices with scalar square; 4,032 points have a
  line whose members have no scalar square, and there s is squarefree for w1 or w2. At nullity 12 and above, s has a
  repeated root for both w1 and w2 at 4,416 points, and at each of them the repeated root is -w_h^2, the root that a
  kernel of C_(w'), w' = w - w_h e_h, gives: multiplicity 2 at nullity 12 and 20 and 3 at nullity 16.

## The certificate

Let e be that multiplicity, so that M_w has complex rank r = k/2 - 2e at w1. If every member of M(y) has rank at most r,
-w_h^2 is a root of multiplicity at least e for every w, so D_y vanishes identically when e >= 2. The rank of a
complex skew matrix is at most r exactly when its Pfaffian minors of order r + 2 vanish; on M(y), of dimension D, these are
homogeneous polynomials of degree d = r/2 + 1 in D complex coordinates. A homogeneous polynomial of degree d vanishes
when it vanishes at the C(D + d - 1, d) points with non-negative integer coordinates of sum d. The certificate is the
exact rank at each of these points.

## Predictions

- **R6.** The certificate holds at all 4,416 points: rank 2 at nullity 12 and 16, rank 6 at nullity 20. With the
  criterion at nullity 8, D_y vanishes identically at exactly 8,448 of the 179,712 zero divisors among the four-term points of A_6.
  Falsifier: one lattice point of larger rank.
- **R7.** Fresh points. In the two A_7 boxes of R4, 64 < c < 128, at every point of nullity 12 or more where s has a
  repeated root for both w1 and w2, the repeated root is -w_h^2 and the certificate holds. The number of such points is
  not predicted. Falsifier: one point with another repeated root, or a lattice point of larger rank. The double of
  (e_1 + e_10 + e_23 + e_24, 0) in A_7 has nullity 16 and two double roots, neither equal to -w_h^2, in an earlier
  exploratory float run, so R7 is a statement about these boxes and not about every zero divisor.
