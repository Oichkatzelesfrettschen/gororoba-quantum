# Predictions: zero divisors whose compressions always have a repeated root

This file is committed before the producer `scripts/cd_repeated_roots.py` exists. The statements it tests come from a
written derivation; the float runs behind that derivation are listed first and labeled exploratory.

## Setting

y is a zero divisor of the real Cayley-Dickson algebra A_n, h = 2^(n-1), K = ker L_y, k = dim K, C_w the compression of
L_w to K for pure w, and s the monic polynomial of degree k/4 with charpoly C_w = s(x^2)^2 (statement 9 of
[the kernel-branching record](../a5-kernel-branching/README.md)). D_y(w) is the discriminant of s. The question is which
y have D_y identically zero, and whether A_5 has one.

J_K, the compression of L_(e_h), makes K a complex space of dimension k/2, and C_w for w orthogonal to e_0 and e_h is
antilinear, so it is a complex skew matrix M_w followed by conjugation. M(y) is the complex space of these M_w. The real
rank of the compressions of the units other than e_0 and e_h is 2 dim_C M(y).

In A_5, z = p + iq in C^15 for y = (p, q), and Q, G are the two forms with P_j = Q G z_j for the order-14 principal
Pfaffians of the 15 x 15 block of z.

## Exploratory float runs already made

- Four-term points of A_5: s has no repeated root at a random w at any nullity-8, 12 or 16 point; of the 8,568 nullity-4
  points 1,344 have M = 0 and 7,224 have dim M = 1.
- Four-term points of A_6: s has a repeated root at one random w at 8,448 points, split by (k, 2 dim M) as (8, 0) 2,688;
  (8, 2) 1,344; (12, 6) 1,344; (12, 8) 384; (12, 10) 960; (16, 14) 864; (20, 18) 864.

An exact replay of these counts is one line of evidence with the runs above and confirms arithmetic only.

## Predictions

- **R1.** At the twelve orbit representatives of the [strata record](../a5-strata-regularity/README.md) the order of
  vanishing of Q G is 2 on W8, Ehat, Xp and Xm, 3 on Iso, B9, V, VB, Vap and Vam, and 4 on Np and Nm. The leading form is
  squarefree at the eleven representatives other than Iso, where the order exceeds k/4 = 2.
  Falsifier: another order, or a leading form with a square factor at one of the eleven.
- **R2.** For w orthogonal to e_h, s_w(0) = c |F(w)|^2 at those eleven representatives, F the leading form and c > 0 a
  rational that depends on the representative alone; at Iso, dim_C M = 3 and s_w(0) = 0 for every w, with s_w squarefree
  for a generic w. Falsifier: two test vectors w with different ratios, or a nonzero s_w(0) at Iso.
- **R3.** At a nullity-4 four-term point of A_5, M(y) = 0 exactly when Q and G both vanish there: 1,344 points.
  Falsifier: one point where the two conditions differ.
- **R4.** At every nullity-8 point of the two A_7 boxes of the kernel-branching record (192 points of e_1 +- e_2 +- e_b +-
  e_c with 3 <= b < 32, and 448 with 33 <= b < 41, 64 < c < 128), s has a repeated root for both w1 and w2 exactly when
  M(y) = 0, or dim_C M(y) = 1 and C_u^2 is scalar for a unit u with C_u != 0. How many points satisfy the condition is not
  predicted. Falsifier: one point where the two sides differ.
- **R5.** For a of nullity 4 in A_n, the double (a, 0) in A_(n+1) has dim_C M = 1 + 2 dim_C M(a), and s has a repeated root
  for every w exactly when M(a) = 0. Read on all 8,568 nullity-4 four-term points of A_5 (doubles in A_6) and on the
  nullity-4 points of A_6 of the form e_1 +- e_2 +- e_b +- e_c (doubles in A_7). Falsifier: one point where the
  dimension or the equivalence fails.
