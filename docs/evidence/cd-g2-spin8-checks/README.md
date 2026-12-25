# Nilpotent types of G_2 derivations, the index of g_2 along the tower, and t_8

[`scripts/cd_g2_spin8_checks.py`](../../../scripts/cd_g2_spin8_checks.py) replays three exact facts about the symmetry algebras of
the Cayley-Dickson tower. The run was exploratory: no prediction precedes it, and a float search of the signed sums came before the exact one.

## Six nilpotent derivations

Row A5-751 of the [findings ledger](../a5-exceptional-fibers/ledger.tsv) builds a polynomial chart from six nilpotent G_2
derivations and records their orders, 2, 2, 3, 3, 3, 3. On the 15 imaginary sedenion coordinates G_2 acts by two copies of its
7-dimensional representation and a trivial line. The ranks of the powers of X there give its Jordan type, which names the orbit
(Collingwood and McGovern, *Nilpotent Orbits in Semisimple Lie Algebras*, Section 8.4, page 128: orbits 0, A_1, short A_1,
G_2(a_1) and G_2 of dimension 0, 6, 8, 10 and 12). The table lists labels and dimensions; the types on 7 follow from the weights.

| Derivations | Ranks of X, X^2 | Jordan type on 7 | Orbit | Dimension |
|---|---|---|---|---|
| D_1 + D_2, D_1 - D_2 | 4, 0 | 2, 2, 1, 1, 1 | A_1, the minimal orbit | 6 |
| D_1 + D_12, D_2 + D_7, D_3 + D_6, D_4 + D_9 | 8, 4 | 3, 3, 1 | G_2(a_1), the subregular orbit | 10 |

The order alone leaves two orbits for the last four, the short A_1 with type 3, 2, 2 and G_2(a_1); the rank of X^2 separates them.
None is regular, whose order is 7, so the chart stays within exponentials of degree 2.

## Signed sums of the basis derivations

The fourteen derivations D_1, ..., D_14 of the chart are integral and span g_2. Among their sums with coefficients 0, 1 and -1, at most four of them
nonzero and up to a common sign, the nilpotent ones fall into the orbits as follows, by exact ranks of every power.

| Terms | A_1 | short A_1 | G_2(a_1) | G_2 |
|---|---|---|---|---|
| 1 | 0 | 0 | 0 | 0 |
| 2 | 10 | 0 | 50 | 0 |
| 3 | 8 | 0 | 36 | 0 |
| 4 | 18 | 34 | 232 | 324 |

So four terms reach all four nonzero orbits, and three reach two. D_1 + D_2 + D_5 + D_10 lies in the short A_1, with ranks 8, 2, 0, and
D_1 + D_2 + D_5 - D_10 is regular, with ranks 12, 10, 8, 6, 4, 2, 0. The counts belong to this basis and have no meaning for g_2 itself. They settle a
conjecture of the [review record](../../archive/reviews/cd-null-operand-kernels/record.md) for sums of the basis derivations.

## Index along the tower

Every derivation of A_n, n >= 3, is an octonion derivation applied to each octonion coordinate block (Schafer 1954; gororoba-math
`lean/GororobaMath/CayleyDickson/DerivationRestriction.lean`, sha256
`e83d2b363aa2dc21102db1e9d30e655edaf8909cd6b8e0166cda0e7e1467ade1` at commit `d3f0f36a7fe53fc0d199f5c4b676f8359979122f`). The imaginary part of A_n is thus 2^(n-3) copies of the 7-dimensional representation and
2^(n-3) - 1 trivial lines, and the Dynkin index of g_2 in so(2^n - 1) is 2^(n-3) times its index 1 in so(7). The record checks the ratio
of the trace forms, 1, 2, 4, 8, 16, at n = 3 to 7, on one derivation, which suffices for a simple algebra, and its Leibniz rule on
every basis pair. A level-k module of the affine algebra
of so(2^n - 1) restricts to level 2^(n-3) k of the affine algebra of g_2. The octonions are the one step of index 1.

With the Sugawara central charge c = k dim g / (k + h) of a level-k affine algebra, h the dual Coxeter number, level 1 of
so(2^n - 1) has c = (8 m - 1)/2 and g_2 at level m = 2^(n-3) has c = 14 m / (m + 4). The difference is
(8 m^2 + 3 m - 4) / (2 (m + 4)), positive at every m >= 1, so no step of the tower is a conformal embedding. At n = 3 it is
7/2 - 14/5 = 7/10, the tricritical Ising value; at n = 4 it is 17/6. The formula also returns the known control
14/5 + 26/5 = 8 for g_2 and f_4 at level 1 in e_8 at level 1.

## t_8 as a triality condition

For F in so(8) the tensor t_8 of the eight-derivative couplings contracts to t_8 F^4 = 24 tr F^4 - 6 (tr F^2)^2, the traces in the
vector representation. Over the vector and the two half-spin representations 24 tr F^4 - c (tr F^2)^2 sums to
-12 (c - 6) (x_1^2 + x_2^2 + x_3^2 + x_4^2)^2 on the Cartan parameters, which vanishes at c = 6 alone. The space of invariant quartics of so(8) is (tr F^2)^2, tr F^4 and the Pfaffian; triality
fixes the first and acts on the span of t_8 F^4 and the Pfaffian by the two-dimensional representation of S_3. So the coefficient
-6 is the one that removes every triality-invariant part. In the half-spin representations the quartic is -1/2 times the
vector one plus and minus 288 x_1 x_2 x_3 x_4. The identity
a (x y) = (a x + x a) y - x (a y), a imaginary, checked on the octonion basis with all three operators, supplies the triality triple (L_a, L_a + R_a, -L_a).

The quartic trace relations of so(8) are standard (Green and Schwarz 1984); the reading as a condition on the coefficient is an
elementary consequence, and no novelty is claimed for it. Bobev and Gautason (arXiv
2612.29286, README of their data repository at commit de978e9b) define t_8 by its polarized form, which on one matrix M is
24 tr M^4 - 6 (tr M^2)^2, the coefficient fixed here. Their 1623 rational couplings are not tested by this record.

## Reproduce

    "$PYTHON" -B -W error scripts/cd_g2_spin8_checks.py --check docs/evidence/cd-g2-spin8-checks/result.json

The run takes about 10 s on 12 threads. The triality loop stays serial: its seven items take 24 ms in all.
