# Predictions for w8_nm_real_limits.py (MATH-309)

Written before the recorded run. The arcs are new controls built in this session from the W8 germ on the weight slice;
they are not the two controls of the earlier outside replay, whose coordinates are not in the tree. An exploratory run
on the compute workstation (2026-12-01, Singular 4.4.1, scratch scripts not retained) chose them and gave the values
below, so the recorded run is a replay of that exploration, with the rejecting controls added.

| Arc | J_W8 on the arc | Iso residual s8 | rank C at 0, at r = 3/7 | ten-Pfaffian order | nonzero 12 x 12 principal minors |
|---|---|---|---|---|---|
| a | 0, 0, 0 | 11 r | 6, 10 | 2 | 0 |
| b | 0, 0, 0 | 5 r^3 | 6, 10 | 4 | 0 |
| b-flip | the quadric nonzero | 5 r^3 | 6, 12 | (not predicted) | at least 1 |
| iso | 0, 0, 0 | 0 (all four Iso generators) | 6, 10 | (not predicted) | 0 |

Falsifiers: any cell of rows a and b that differs; b-flip staying in V(J_W8) with rank 10; the Iso control leaving
the Iso germ. `verdicts()` in the producer encodes exactly these checks.

## Added after the first recorded run (2026-12-01)

The Advisor review of the first run asked for a retained transversality check and for the tangent line of arc b as a
recorded arc. Both values were first seen in scratch runs on the compute workstation before they entered the producer:

- slice binding: all 105 C assignments equal the weight-slice frame matrix; orbit tangent rank 6, joint rank 15, with
  the boost in the generators and again without it (the producer keeps the G_2(C) x C^* tangent);
- `b-tangent`: J_W8 = 0, rank 6 at r = 0 and 8 at r = 3/7 (nullity 12), no nonzero 12 x 12 minor.

## Limit points (added 2026-12-01, after exploratory runs)

The leading coefficients of the 24 selected Pfaffians of W along each arc, tested on the 144 relations of K. Values
first seen in scratch runs on the compute workstation:

| Arc | order (selected, all 126) | nonzero limit coordinates | relations nonzero at the limit |
|---|---|---|---|
| a | 2, 2 | 19 | 0 |
| b | 4, 4 | 7 | 0 |
| b-flip | 4, 4 | 8 | 8 (off V(K)) |
| a with y(1) + 1 | 2, 2 | 19 | 19 (off V(K)) |

## Components (added 2026-12-01, after exploratory runs)

minAssGTZ of K over Q(i) returns the primes of degrees 20 (9 linear forms) and 30 (4 linear forms), 32 s. In scratch
runs on the compute workstation the limit of arc a satisfies every generator of the degree-20 prime and 27 of the
degree-30 prime fail; the limit of arc b satisfies both, so it lies on C_20 n C_30.

## Arc c (added 2026-12-02, from the agy Neon review of PR 1133)

The agy Neon review computed this arc in its own scratch run on the compute workstation and reported: J_W8 = 0,
s8 = 7 r^3, ten-Pfaffian order 4, limit on V(K) with the degree-30 prime holding it and 26 generators of the degree-20
prime nonzero. Predicted here from that report, before this producer's run: ranks 6 and 10, no nonzero principal
12 x 12 minor, ten-Pfaffian order 4, selected-generator order 4, 0 of 144 relations nonzero, limit on C_30 alone.
