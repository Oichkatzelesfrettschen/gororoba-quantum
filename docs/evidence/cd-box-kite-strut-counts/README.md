# Box-kites by strut constant, at every level

Let A_n be the Cayley-Dickson algebra of dimension 2^n = 2 G, n >= 4, with the signs e_i e_j = s(i, j) e_(i xor j) of
[`cd_core.py`](../../../gororoba_quantum/cd_core.py). Fix a strut constant S, 0 < S < G, and write i^ = i xor S. The assessors at S are the planes
(e_i, e_(G + i^)) with 0 < i < G and i != S. Two assessors i and j are joined when a line of the one and a line of the other, both
diagonal, have product 0. Each plane {0, a, b, a xor b} of the quotient of F_2^(n - 1) by S gives an octahedron: six assessors a, b, a xor b, a^, b^, (a xor b)^, with the three
struts {i, i^} left out and twelve possible edges. De Marrais (arXiv math/0011260) calls an octahedron with all edges a box-kite.

## Theorem

An octahedron has all twelve edges or none. The number B_n(S) of box-kites at S is given by B_4 = 1 and, with g = 2^(n - 2) and
T_n = (g - 1)(g - 2) / 6 octahedra in all,

    B_n(S)     = 4 B_(n-1)(S) + 2^(n-3) - 1                  for S < g,
    B_n(g)     = T_n,
    B_n(g + s) = 4 (T_(n-1) - B_(n-1)(s)) + 2^(n-3) - 1      for 0 < s < g.

A new top digit of S exchanges present and absent octahedra; a doubling without it keeps them. Exactly 2^(n-4) values occur.

| Dimension | T_n | Box-kites by S |
|---|---|---|
| 16 | 1 | 1 at every S |
| 32 | 7 | 7 for S = 1 to 8, 3 for 9 to 15 |
| 64 | 35 | 35 for S = 1 to 8 and 16, 19 for 9 to 15, 7 for 17 to 24, 23 for 25 to 31 |
| 128 | 155 | 155, 91, 43, 107, 15, 79, 127 and 63 |
| 256 | 651 | sixteen values from 31 to 651 |

## Proof

**The edge condition one level down.** Put Q_S(i, j) = s(i, j) s(i^, j^) s(i, j^) s(i^, j), signs of A_(n-1). For i, j imaginary with j not in {i, i^}, the
doubling formula (a, b)(c, d) = (ac - d* b, da + b c*) gives s(G + i^, G + j^) = s(j^, i^), s(i, G + j^) = s(j^, i) and s(G + i^, j) = -s(i^, j). The two components
of the product fix the product of the two chosen signs, to -s(i, j) s(G + i^, G + j^) and to -s(i, G + j^) s(G + i^, j). They agree exactly when
the four signs have product 1, and since distinct imaginary units anticommute this reads Q_S(i, j) = -1. Q_S does not change when i or j is replaced by its partner.

**One value for each octahedron.** An octahedron is a plane of three classes {i, i^}, {j, j^}, {k, k^} with k = i xor j, and each pair of classes has four
possible edges, all present or all absent. By e_i (e_i e_j) = -e_j one has s(i, i xor j) = -s(i, j). Applied to the four signs this gives
Q_S(i, i xor j) = Q_S(i, j), and Q_S(i, j) = Q_S(j, i) by anticommutation. So the three pairs share one value, the edges are twelve or none, and one pair decides.

**Induction.** Units of A_(n-1) are m or g + m with m < g. The conjugate in the doubling formula matters only at m = 0.

- *S < g.* A plane inside the units below g has the edges it has one level down, B_(n-1)(S) in all. Any other plane is given by a line {b, b^}
  below g, one of 2^(n-3) - 1, and a class g + c modulo b and S. Each of the four signs of Q_S(g + c, b) gains a factor -1 against
  Q_S(c, b), so the two are equal for c outside the span of b and S. When c lies in the span of b and S, take c = 0: the
  signs with 0 cancel in pairs, and s(S, b^) s(S, b) = -1 by e_S (e_S e_b) = -e_b, so the octahedron is present. Otherwise {0, b, c, b xor c} is
  an octahedron one level down, met by its three lines b, and the new one has its edges. The total is
  B_(n-1)(S) + 3 B_(n-1)(S) + 2^(n-3) - 1.
- *S = g.* Every class has a representative i < g, and i^ = g + i. Q = s(i, j) s(j, i) s(j, i) (-s(i, j)) = -1.
- *S = g + s.* Again i, j < g, and i^ = g + (i xor s). The three upper signs give Q_S(i, j) = -Q_s(i, j) when none of i, j and i xor j is s: a plane that avoids s has its
  edges exactly when the plane one level down has none. Each plane modulo s has four lifts that avoid s, so these give 4 (T_(n-1) - B_(n-1)(s)). A
  plane that holds s, one of 2^(n-3) - 1, has Q_S(i, s) = s(i, s) s(i xor s, s) = -1 by (e_i e_s) e_s = -e_i, so it has its edges.

At n = 4 the seven octahedra are present, the box-kites of the sedenions.

**Distinct values.** T_n = 4 T_(n-1) + 2^(n-3) - 1, and T_n and every B_n(S) are odd for n >= 4. So the values of the first and third line of the recursion never
meet, since B_(n-1) is odd and T_(n-1) - B_(n-1) is even, and T_n is a value of the first line at S <= 8. The number of values doubles. QED.

## Checks

[`scripts/cd_box_kite_strut_counts.py`](../../../scripts/cd_box_kite_strut_counts.py) multiplies the elements at every S for dimensions 16 to 256 and compares the counts. The values
at 128 and 256 were predicted before they were counted ([predictions.md](predictions.md)); all three predictions hold. One flipped pair of signs in the
algebra of dimension 32 changes the count at 16 of the 31 strut constants of dimension 64.

The box-kites times twelve are the edge counts 84, 36 and 420 that gororoba-open states for the components of its zero-divisor
graphs (rows C-481 and C-482 there), and the 2^(n-4) values agree with the 1, 2, 4, 8 regimes of its survey at dimensions 16 to 128.
A claim of the ChatGPT archive has 19 hidden box-kites at dimension 64; the hidden counts T_6 - B_6(S), octahedra without edges, are 0, 16, 28 and 12, and 19 is the visible count at
S = 9 to 15.

## Novelty bound

De Marrais describes the disappearance of box-kites at S > 8 in dimension 32 and rules that fill and hide cells of his emanation tables by the digits of S.
The recursion is of that kind, and no novelty is claimed for the pattern. A statement of the count with a proof at every level was not
found in the notes and papers held here, by keyword search on 2026-12-25.

## Reproduce

    "$PYTHON" -B -W error scripts/cd_box_kite_strut_counts.py --check docs/evidence/cd-box-kite-strut-counts/result.json

The run takes about 5 s on six threads.
