# Derivations through D = 32 and the Jordan identity of H_3(A)

[`cd_derivations_jordan.py`](cd_derivations_jordan.py) computes two exact facts about the Cayley-Dickson tower of
`cd_core`, and [`result.json`](result.json) holds its output.

## Derivations

`d(xy) = d(x) y + x d(y)`, with d an unknown D x D matrix, is D^3 integer equations in D^2 unknowns. Over GF(1000003)
the solution space has dimension 3, 14, 14 and 14 at D = 4, 8, 16, 32. A rank over Q bounds the rank mod p from above,
so the rational dimension is at most the GF(p) one, and the octonion derivations g2 (dimension 14) extend to every
D >= 8 (Schafer 1954), so the rational dimension at D = 16 and 32 is exactly 14. The D = 32 value extends the float
solve of D = 4, 8, 16 in [adjacent algebras](../../notes/packages/adjacent-algebras.md#derivations).

## Jordan identity of H_3(A)

With X o Y = XY + YX on Hermitian 3 x 3 matrices over A, the identity (X^2 o Y) o X = X^2 o (Y o X) is checked
exactly over the integers on the family X = diag(1, 2, 3) with off-diagonal units e_a, e_b, e_c and Y with zero
diagonal and units e_1, e_2, e_3 (indices mod D). It holds on every member at D = 1, 2, 4, 8 (1, 1, 27 and 343 members)
and fails on 2616 of 3375 members at D = 16; the first failing member is (a, b, c) = (1, 1, 12). H_3 over the sedenions
is therefore not a Jordan algebra under this product, so the standard H_3-based Tits construction gains no sedenion row. The D <= 8 passes are a finite
check on this family; the theorem that H_3(A) is Jordan for the composition algebras is the standard one.

## Anticommutator census

For distinct nonzero i, j the sum of the squared entries of L_i L_j + L_j L_i equals 8 times the aligned-pair count of
e_i + e_j, the nullity of its left multiplication over the reals: gororoba-math
`lean/GororobaMath/CayleyDickson/AnticommutatorNullity.lean`, theorem `Tower.sum_sq_anticommEntry_eq_finrank` (over a
nontrivial ring with 2 left regular), sha256 827ad546a3d3aba27bd58ac77e02f24d2acb08bd3705642298f01be79aa2d866, gororoba-math commit 6b83e10c2. The record
checks the identity on every pair at D = 8, 16, 32, 64 (21, 105, 465 and 1953 pairs, no violation) and counts 0, 42,
294 and 1518 pairs whose anticommutator is nonzero: the Clifford relation of two left multiplications fails exactly on
the zero-divisor pairs.

## Controls

`--self-test` checks the octonion derivation dimension and, as a smoke check of the Jordan test, flips the single
structure constant e_1 e_2 at D = 8: the test then fails. The flip also breaks anticommutativity and the involution
conj(xy) = conj(y) conj(x), so it shows the test is not vacuous; it is no control for alternativity alone.

## Commands

```sh
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error docs/evidence/cd-derivations-jordan/cd_derivations_jordan.py --check docs/evidence/cd-derivations-jordan/result.json
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error docs/evidence/cd-derivations-jordan/cd_derivations_jordan.py --self-test
```

The record runs in about 10 s on the compute workstation.
