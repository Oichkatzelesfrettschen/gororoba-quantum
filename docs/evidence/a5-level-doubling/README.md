# From A_4 to A_5 and above: twisted pairs, compression pencils and the null slice at dimension 16

`result.json` is the output of [`scripts/a5_level_doubling_checks.py`](../../../scripts/a5_level_doubling_checks.py)
`--out`; `tests/scripts/test_a5_level_doubling_checks.py` recomputes it. The record settles four questions that rows of the
[A_5 findings ledger](../a5-exceptional-fibers/ledger.tsv) left to samples or stated at A_5 alone. The input is exhaustive or
fixed, and no random draw enters.

## Conventions

The product is the cd_core doubling, `(p, q)(c, d) = (p c - conj(d) q, d p + q conj(c))`, and `L_x` is left multiplication by
`x`. A point `x = (x_low, x_high)` of A_5 with pure halves over a field with `i` has the coordinates `z = x_low + i x_high` and
`z' = x_low - i x_high` in complexified A_4. For pure `z` the matrix of `L_z` is `[[0, -z^T], [z, C_z]]` with `C_z` the skew 15 x 15
block on the pure units; `n_16` and `n_32` are the nullities of left multiplication in A_4 and A_5.

## 1. The nullity of a point from its two coordinates (`w8_pairs`)

**Statement.** `n_32(x) = (16 - rank M_+) + (16 - rank M_-)` with `M_+ = [[0, -z^T], [z, C_z']]` and `M_- = [[0, -z'^T], [z', C_z]]`. As
`C_z` is skew, `rank M_+ = rank C_z' + 2` when `z` lies outside the image of `C_z'`, and `rank C_z'` otherwise, and the same with `z`
and `z'` exchanged. The relation `n_32 = n_16(z) + n_16(z')` holds when the two border terms agree with those of `L_z` and `L_z'`,
and fails at some points with `n_16 = 4` at both coordinates.

**Proof.** With `y = conj(d)` the equation `x (c, d) = 0` reads `p c - y q = 0` and `p y + c q = 0`. In `u = c + i y` and `v = c - i y` it
separates into `p u + i u q = 0` and `p v - i v q = 0`. The map `u -> p u + i u q` sends 1 to `z` and a pure `u` to `z' u - 2 i (q.u)`,
whose real part is `-z.u`, so its matrix is `M_+`. For skew `C` a border `w` in the image of `C`, `w = C s`, has `w^T s = 0` and adds
nothing to the rank; a border outside the image adds 2.

**Check.** On the 84 x 84 pairs of signed two-term zero divisors of A_4 every `n_16` is 4. The formula holds on all 7,056 at both
primes; 6,132 pairs have `n_32 = 8` and 924 have `n_32 = 12`. The smallest witness is `x = e_1 + i e_26`, with `z = e_1 - e_10` and
`z' = e_1 + e_10`, whose nullity 12 is also the value of row A5-629. So the relation of row A5-227 is false as a statement about
every pair with `n_16 = 4`. The points `z` orthogonal to the kernel of `C_z'` form a proper closed set, so the relation stays true on
an open dense set of pairs, which the samples of [a5-w8-twisted-product](../a5-w8-twisted-product/README.md) read.

**Mixed two-term elements.** For nonzero distinct `i`, `j` and `N = n_16(e_i + e_j)` the doubling recursion gives
`n_32(e_i +- e_(16+j)) = 12 - 2 N`, and the complex two-term law gives `n_16(z) = n_16(z') = 8 - N`. Both are Lean theorems of
gororoba-math at 9a8b4f0ff9c992d75f1946d251137ba530ca4a73: `alignedPairCount_succ_add` with `finrank_ker_mulLeft_e_add_e`, and
`finrank_ker_mulLeft_e_add_smul_e`. That is the joint law of row A5-225.

## 2. The compression pencil doubles (`pencils`)

**Statement.** Let `a` be a nonzero real zero divisor of A_n with kernel `K = ker L_a`, and let `D` be the dimension of the span of
the forms `B_w(c, e) = <w c, e>` on `K` over the pure `w`. At `y = (a, 0)` in A_(n+1) the kernel is `{(c, d) : c, d in K}` and the
span of the compressions of `L_w` over the pure `w` has dimension `2 D + 1`.

**Proof.** Real zero divisors and their annihilators are pure, so `conj(c) = -c` on `K`, and `d a = 0` exactly when `a conj(d) = 0`.
For `w = (w_1, w_2 + s)` with `w_1`, `w_2` pure and `s` real, `w (c, d) = (w_1 c + d (w_2 + s), d w_1 - (w_2 + s) c)`. For pure
`u`, `d`, `e` the products satisfy `<d u, e> = -<u d, e>`, since `d u = conj(u d)` and `e` is pure. So the compression against
`(c', d')` is

    B_(w_1)(c, c') - B_(w_2)(d, c') + s <d, c'> - B_(w_1)(d, d') - B_(w_2)(c, d') - s <c, d'>.

`B_(w_1)` fills the diagonal blocks, with `D` dimensions. The off-diagonal block is `-B_(w_2) + s G` with `G` the Gram form, and
`B_(w_2)` is skew while `G` is symmetric and not zero, so it has `D + 1` dimensions.

**Check.** At `e_1 + e_10` the levels 4 to 7 read kernels 4, 8, 16, 32 and pencils 3, 7, 15, 31; the first three are the values of row
A5-664. All 84 signed two-term zero divisors of A_4 read 3 at A_4 and 7 at A_5.

## 3. The null slice at dimension 16 (`slice_at_sixteen`)

The slice `y = x_1 e_1 + x_3 e_3 + t e_14` of A_4 is the member `n = 4` of the family of row A5-618. Its values against those of the A_5
slice of [a5-null-slice-boost-algebra](../a5-null-slice-boost-algebra/README.md):

| Row | A_5 | A_4 |
|---|---|---|
| A5-614 | four maps `Phi_m` with `y Phi_m(y) = +-(r^2 - t^2) e_m'` span `ker L_y` on the cone | the same, with `m` in {2, 4, 10, 12} |
| A5-615 | covariant generators: 8 rotations, no boost | 1 rotation, no boost; `det L_y = (r^2 + t^2)^4 (r^2 - t^2)^4`, so no hyperbolic pencil |
| A5-623 | nullity 4 on `r^2 = t^2`, 12 on `r^2 + t^2 = 0`, 16 on `r^2 = 0, t = 0` | 4, 4 (with `rank L_y^2 = 8`) and 8 |
| A5-624 | the slice tables generate `M_16(R)`, commutant of dimension 4, signature (2, 1) | they generate an algebra of dimension 32 with center `C` and a commutant of dimension 8, signature (3, 4): `M_4(C)` with commutant `M_2(C)` |
| A5-625 | the image of Cl(0, 8), eight anticommuting units | the image of Cl(0, 5): five anticommuting units of square -1, 32 independent monomials |

The identification of the algebra at A_4: it is closed under transposition, so semisimple; its center has dimension 2 and holds an
element of square -1, so it is a matrix algebra over `C`, and dimension 32 gives `M_4(C)`. A prediction of Cl(0, 4), from the pattern
of A_5 alone, was written before the run and failed.

## 4. The star criterion fails at dimension 16 (`star_criterion`)

Row A5-617 says that a slice satisfies the so(n, 1) relations exactly when its defects have disjoint stars. Disjoint stars imply the
relations. The converse is false. On the 399 sub-slices with at least two space directions of the seven clean slices of A_4, 140
satisfy the relations and 84 have disjoint stars. The 56 exceptions all have three space directions; the first has time axis e_9 and
space {2, 4, 6}. There each defect has 8 indices in its support and the three supports have no common index.

**Mechanism.** Disjoint stars make every nontrivial module the vector representation, on which `C = K_1 R_1 + K_2 R_2 + K_3 R_3`, with
`R_1 = [K_2, K_3]` and its rotations, vanishes. At the 56 slices `C` has rank 12 and `C^3 = -4 C`: R^16 is two copies of the
six-dimensional adjoint representation of so(3, 1) and a trivial part of dimension 4. A boost of that representation exchanges the
two halves of the module and has no index shared by all three boosts.

On the 280 three-dimensional sub-slices of the clean slices of A_5 the criterion and the relations agree. Larger spaces of A_5 were
not enumerated, and the 51 full clean slices of the earlier record agree as well.

## Predictions

The predictions were written before the runs. The block formula, the failing pairs, the pencil dimensions and the values of A5-614,
A5-615 and A5-623 came out as predicted. The Clifford algebra at A_4 did not, and the failure of the star criterion was not
predicted: the test on sub-slices was added while the script was written.

## Reproduction

```sh
"$PYTHON" scripts/a5_level_doubling_checks.py --out docs/evidence/a5-level-doubling/result.json
"$PYTHON" -m pytest tests/scripts/test_a5_level_doubling_checks.py
```

About 6 seconds on one core.
