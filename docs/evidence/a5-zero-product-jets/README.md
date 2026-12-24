# Jets of the zero-product scheme of A_4 and A_5

`result.json` is the output of [`zero_product_jets.py`](zero_product_jets.py) `--out`; `--check` recomputes it and
compares its bytes, and `--self-test` runs three controls that must fail. The record asks where the scheme
Z_n = {(x, y) : x y = 0}, cut out by the 2^n bilinear coordinates of the product, is smooth at a zero pair of A_n, and
what the answer means for the valuation jump v(x y) - v(x) - v(y) of an arc of pairs over a valued field.
Ledger rows A5-700 to A5-712 of [the claim ledger](../a5-exceptional-fibers/ledger.tsv) carry the statements.

## Conventions

The product is the cd_core doubling (a, b)(c, d) = (a c - conj(d) b, d a + b conj(c)); the script binds the cd_core
sign table to that recursion on every basis pair at n = 4 and 5 and checks (e_1 + e_10)(e_4 - e_15) = 0. Orbit names,
split coordinates and representatives are those of [the strata-regularity record](../a5-strata-regularity/README.md)
and [the strata record](../a5-zero-divisor-strata/README.md); an orbit label of a two-term element comes from the
closure equations of its nullity-12 orbit (VB, V, V^a_+, V^a_-) evaluated exactly in Gaussian integers.

## Mechanism

Along an arc x = x0 + t x1 + t^2 x2 + ..., y = y0 + t y1 + ... with x0 y0 = 0 the coefficient of t^m in x y is
sum_(i + j = m) x_i y_j:

    c1 = dmu(x1, y1),   dmu = [R_(y0) | L_(x0)],   (a, b) -> a y0 + x0 b,
    c2 = dmu(x2, y2) + x1 y1,
    c3 = dmu(x3, y3) + x1 y2 + x2 y1.

- **Onto.** When rank dmu = 2^n, Z_n is smooth of dimension 2^n at (x0, y0) and every 1-jet in ker dmu extends to
  every order, so along arcs with a fixed tangent in ker dmu every jump m >= 2 and the exact zero product
  occur (c1 = 0 there, so jump 1 needs a tangent outside ker dmu).
- **Second order.** A functional lam on coker dmu gives the form Q_lam(x1, y1) = lam(x1 y1) on ker dmu. A 1-jet with
  some Q_lam != 0 has c2 != 0 for every (x2, y2): every arc with that tangent has jump exactly 2.
- **Third order.** With the 1-jet fixed, c2 = c3 = 0 is linear in (x2, y2, x3, y3), so extension to order 3 is one
  exact rank comparison.

A generic partner is a combination of a rational basis of ker L_(x0) with coefficients drawn from the nonzero
integers of [-50, 50] (`random.Random(56305)`, value 4 of the ANU QRNG draw
`docs/evidence/anu_qrng/draw-2026-11-28T081947Z.json`); every rank is an exact Fraction elimination.

## Results

1. **A_4 is smooth at every two-term zero pair** (`A4`, `all_pairs_A4`). The 336 ordered two-term zero pairs form one
   class, nullities (4, 4); dmu has rank 16 at every one of them and at a generic partner of the representative. The local dimension 16
   is the 14 of the normalized pairs, which Reggiani (arXiv:2411.18881) identifies with G_2, plus the two scalings.
2. **A_5 classes** (`A5`). The 5040 ordered two-term zero pairs fall into five (nullity L_x, nullity R_y) classes:

   | Nullities | Pairs | Representative | Type at the pair | Type at a generic partner |
   |---|---|---|---|---|
   | (4, 4) | 336 | (e_1 + e_26, e_2 + e_25) | rank 32 | rank 32 |
   | (4, 12) | 336 | (e_1 + e_26, e_3 + e_24) | rank 32 | rank 32 |
   | (8, 8) | 1344 | (e_1 + e_10, e_4 - e_15) | rank 32 | rank 32 |
   | (12, 4) | 336 | (e_1 + e_24, e_2 + e_27) | rank 32 | rank 32 |
   | (12, 12) | 2688 | (e_1 + e_18, e_4 - e_23) | rank 28, four forms, all zero | rank 30, two forms of rank 4 |

   A type is (nullity R_y, rank dmu, ranks of the obstruction forms).
3. **The obstruction sits on VB** (`nullity12`, `orbit_reps`). Of the 252 two-term x0 with nullity L_x0 = 12, the
   168 in VB = V n B9 give rank dmu = 30 at each of four generic partners: coker dmu has dimension 2, the obstruction pencil it spans has basis forms of rank 4 and its generic member (coefficients 1 and 2) has rank 4; the
   56 in V and the 28 in V^a_+ and V^a_- give rank 32. At the twelve orbit representatives of the strata-regularity
   record (four of them, VB, W8, V^a_+ and V^a_-, are themselves two-term elements) and at two VB points with four
   nonzero coordinates, (n, 0, 3n) and (2k, 0, 5k), the VB points are the only ones with an obstruction at their two
   generic partners; V,
   B9, V^a_+-, N_+-, W8, E8-bar, Iso and X_+- give rank 32. VB is where the two irreducible pieces V and B9 of R_12
   meet, and the strata-regularity record finds the normal link S^1 u S^3 at e_1 + e_18, one sphere per sheet.
4. **A third-order obstruction at p** (`point_p`). At p = (e_1 + e_18, e_4 - e_23) rank dmu = 28 and all four
   second-order forms vanish, yet none of eight generic 1-jets in ker dmu extends to order 3; three points
   (e_1 + e_18, e_4 - e_23 + w / 1000) with generic w in ker L_(e_1 + e_18) have the type of result 3, so p lies in
   the closure of the obstructed points.
5. **The order-3 solver is calibrated** (`controls`, `point_p`). At p itself, the 21 jets (D x0, D y0) of the octonion
   derivations D_(e_a, e_b), acting blockwise on A_5 and checked for Leibniz on all 1024 basis pairs, all extend to
   order 3, and 16 of them have x1 y1 != 0, so the solver lifts non-homogeneous jets at the point where it rejects
   the eight generic ones; a self-test mutant without the cross terms x1 y2, x2 y1 extends every jet. Elsewhere: At (e_1 + e_10, e_4 - e_15) in A_4, (e_1 + e_26, e_2 + e_25)
   in A_5 and (e_8 + e_25, generic partner) in A_5, where dmu is onto, all twelve sampled 1-jets extend to order 3.

6. **The mirror side** (`mirror`). For every nullity-12 two-term y0 and four generic x0 in its left
   annihilator ker R_(y0), the type is (rank 30, two forms of rank 4) exactly for the 168 y0 in VB. The partners x0
   of VB and V two-terms have left nullity 4, those of V^a_+- nullity 12. Conjugation, which sends a zero pair
   (x, y) to (conj y, conj x), predicts this symmetry, and the prediction was written before the run.

7. **Every two-term pair of A_5** (`all_pairs_A5`). Four classes have rank 32 at every pair. Class (12, 12) does not
   have one rank. By orbit pair: VB x VB pairs take rank 24 (336), 26 (672) and 28 (672); V x VB and VB x V take 28
   (336 each); V^a_+ x V^a_- and V^a_- x V^a_+ take 32 (168 each). Rank 24 occurs exactly where the null directions of
   the two factors are proportional. No tested invariant of the null directions (eta, eta against the conjugate,
   the split cross product) separates 26 from 28 (ledger A5-712). At all 5376 pairs, coker dmu has the dimension
   of ker L_x0 n ker R_y0, as the skew symmetry of L and R on pure imaginary elements predicts.

8. **Sheets of the VB factors** ([vb_sheet_rank.py](vb_sheet_rank.py), record [vb-sheet-rank.json](vb-sheet-rank.json)).
   In split coordinates a VB point is (alpha w, 0, beta w) with w null, and a VB two-term lies on one sheet (alpha = 0
   or beta = 0).
   - At the 1344 non-proportional VB x VB two-term pairs, the sheet of each factor is bit 3 of its low index. Rank
     dmu is 28 at the 672 same-sheet pairs and 26 at the 672 opposite-sheet pairs.
   - ker L_y = ker R_y at all 168 VB two-terms, so the common left annihilator, whose dimension is 6 or 4, restates
     32 - rank dmu.
   - Off the sheets the rule changes. Take x on the u sheet, its twin x~ on the v sheet with the same null
     direction, the boosted point a x + c x~ with ratio beta / alpha = c b / a (b the Gaussian unit relating the
     twins), and a single-sheet partner y. Each boosted point counts once: 168 twin pairs, 1680 points, 13440
     distinct pairs. Rank is 28 at all eighteen ratios in the open VB orbit (+-2, +-3, +-1/2, +-1/3, +-i, +-2i,
     +-3i, +-i/2, +-i/3), 12096 pairs.
   - Ratio +-1 is alpha^2 = beta^2, so the point lies in N_+ or N_-, of nullity 16. There rank is 26 (1344 pairs), a
     change of stratum rather than a VB x VB value (P-S1 (b) refuted, P-S2 held).
   - With both factors off their sheets the opposite-sheet rule fails. x = e_1 + e_9 + e_18 + e_26 with
     y = e_4 - e_12 - e_23 + e_31, or with y = e_5 - e_13 + e_22 - e_30, is a zero pair of two nullity-12 points off
     their sheets with non-proportional null directions, and its rank is 26 (section `off_sheet`; ledger A5-716
     refuted). There rank dmu is 26 exactly when the two boost ratios multiply to 1, r_Q = 1 / r_P, and 28 otherwise (ledger A5-719, [vb-offsheet-ratio-rank.json](vb-offsheet-ratio-rank.json)).

9. **Order of the generic obstruction** ([order3_obstruction.py](order3_obstruction.py), record
   [order3-obstruction.json](order3-obstruction.json)). The record covers the 2352 class (12, 12) two-term pairs
   with rank dmu < 32. Extension to order 2 is the closed condition Q_lam(j) = 0 on ker dmu. Where A_j (below)
   vanishes, extension to order 3 is the closed condition v(j) = 0. In either case one obstructed jet shows that
   generic jets are obstructed.
   - At the 672 same-sheet VB x VB pairs of rank 28, p among them, every second-order form vanishes. The fixed jet
     extends to order 2 and not to order 3, so the generic obstruction sits at order 3.
   - At the opposite-sheet VB x VB pairs of rank 26 (forms of rank 4 and 12), the proportional ones of rank 24 and
     the V x VB and VB x V pairs (forms of rank 8), it sits at order 2.
   - At every order-3 pair, the term A_j(a, b) = pi(x1 b + a y1) of the free part (a, b) in ker dmu vanishes
     identically. The order-3 obstruction is then a well-defined cubic map v: ker dmu -> coker dmu = Q^4, and it
     vanishes on every basis jet. Its values at 16 distinct fixed jets, all obstructed, have rank 4, so its four
     coordinate cubics are linearly independent. At p, v = 0 exactly where the solver of result 4 extends a jet, on
     36 jets with v = 0 and 16 with v != 0.
   - At p the four cubics, in the coordinates of the rational basis of ker dmu, are homogeneous in 12 of the 36
     coordinates and have greatest common divisor 1, so their common zero set contains no hypersurface (value rank 4
     alone would not exclude one: four independent cubics can share a factor). Singular 4.4.1 gives the ideal they
     generate dimension 8 and multiplicity 81 = 3^4 in those 12 variables ([order3-cubics-p.sing](order3-cubics-p.sing)).
     The extending jets at p therefore form a complete-intersection cone of codimension 4 and degree 81 in ker dmu,
     invariant under translation by the 24-dimensional span of the unused basis vectors. At the other 671 pairs the
     codimension is not computed.
   - Extension to order 4 is open (ledger A5-718).

10. **Mechanism of the reciprocal ratio rule** ([offsheet_mechanism.py](offsheet_mechanism.py), record
   [offsheet-mechanism.json](offsheet-mechanism.json), predictions [PREDICTIONS-mechanism.md](PREDICTIONS-mechanism.md),
   written and committed before the run). H-agy survives in the form stated. H-codex holds on the real families
   and fails as worded on the complex families (P-C3), where one pivot carries the factor, so its conjugate-factor
   form below is a post-hoc inference. The two answer different questions: where the two extra cokernel directions sit
   (H-agy) and which factor of dmu makes them appear (H-codex).
   - Location of the cokernel (test A). The cokernel of dmu = [R_Q | L_P] is { lam in Q^32 : lam dmu = 0 }, and its mu
     component is the pair (lam_8, lam_24), the output coordinates that carry the split coordinate mu. At every one of
     the 227136 ordered pairs of the point set of result 8 the projection of the cokernel on mu has dimension 2 at the
     8736 pairs of rank 26 (cokernel dimension 6) and 0 at the 218400 pairs of rank 28 (cokernel dimension 4), the 8736
     pairs of product -1 among them. In the first-and-last-pair sample of the 676 ratio-pair labels the other blocks read
     u 6, v 4 or 6 at rank 26 and u 4, v 4 at rank 28, and the identity block 0 throughout. The two extra directions
     therefore carry the whole mu component, and the rank-28 cokernel has none.
   - Factor of dmu (test C). Four VB two-terms x, x~, y, y~ (x~ and y~ the v-sheet twins, units b and b') with the four
     products x y, x y~, x~ y, x~ y~ zero give the pencil P(t) = x + t x~, Q(t') = y + t' y~ of zero pairs with ratios
     r_P = t b and r_Q = t' b'. The point set holds 168, 504, 336 and 336 such families for u = b b' = 1, -1, i, -i;
     three of each (the first, the middle and the last found) run at six values of the other parameter and in both roles,
     144 exact Smith forms over Q[t] (python-flint). At each of them dmu has generic rank 28, only the 27th and 28th
     invariant factors are not 1, and for the real families (u = +-1, 72 cases) both equal (r^2 - 1)(1 - r_P r_Q) up to
     a unit, r the ratio of the varying factor: 1 - r_P r_Q divides each exactly once (P-C1) and 1 + r_P r_Q divides
     neither (P-C2, the refuted P-R2 as a control). The rank of dmu at 8 or 9 rational values of the parameter equals
     the number of invariant factors that do not vanish there, and is 26 at the root of 1 - r_P r_Q (P-C4). The factor
     r^2 - 1 is the closure stratum of nullity 16 at ratio +-1 of result 8.
   - The complex families (u = +-i, 72 cases) are the deviation. The quadratic 1 + t0^2 t^2 = 1 - (u t t0)^2, whose two roots
     give u t t0 = +1 and u t t0 = -1, divides the 28th invariant factor once and the 27th not at all (P-C3 failed as
     written; P-C6 held on all 72), and the rank of dmu over Q(i) at each of its two roots is 27 (P-C5 held). The
     reading that fits all three: the rank drop comes from two split factors 1 - rho_+ and 1 - rho_-, the ratio products
     of the split coordinates and of their conjugates, each lowering the rank by 1. At a real point rho_+ = rho_- =
     r_P r_Q, so both vanish together at r_P r_Q = 1 (a semisimple double root, exponent pair (1, 1)), the factor
     1 - r_P r_Q appears in d_27 and in d_28, and the rank falls from 28 to 26; the product -1 is inert there (P-C2 is a
     statement about the real families). In the complex families rho_- = -rho_+, so (1 - rho_+)(1 - rho_-) = 1 - rho_+^2
     is the observed quadratic, and each of its roots lowers the rank by 1 (rank 27). This reading is an inference from these 144 cases; its falsifier is one family with another
     exponent pair or rank.
   - Boundaries. The invariant factors are one-variable slices at six rational values of the second parameter and at
     twelve families, so the statement over Q(i)(r, s) in two variables is a hypothesis, and the families hold real
     parameters only (a point with both ratios generic Gaussian is covered by test A and by result 8, not by test C).
     The 1512 + 672 points of result 8 are the only points tested.

**What the statements cover.** Results 1 to 10 are exact statements about the listed points and the listed random
draws; the generic-jet statements of result 9 follow from the closed-condition argument stated there. The generic forms (every VB point with a partner in a dense open subset of its annihilator; every other
orbit point smooth at a generic partner) are hypotheses, ledger row A5-704. Results 3 and 4 concern the scheme of the
32 bilinear equations, which is the object the valuation jump reads; whether the reduced variety is singular at the
same points needs its local dimension (ledger row A5-707).

## Valued coefficients

Over a valued field K with valuation ring O, maximal ideal m and residue field O / m = R (a Hahn field R((t^Gamma))
inside the surreal numbers is one), write x = t^(v(x)) x' with x' in Tower O n and in(x) the residue of x'. The
residue map O -> R is a ring map, so `CayleyDickson.Tower.map_mul` of gororoba-math
(`lean/GororobaMath/CayleyDickson/BaseChange.lean`) gives in(x') in(y') as the residue of x' y': the jump is positive
exactly when in(x) in(y) = 0. For n <= 3 that never happens for nonzero residues
(`CayleyDickson.Tower.mul_eq_zero_iff_of_le_three`), so the jump is identically 0 on the composition levels. Each
rank or solvability statement of results 1 to 9 is a statement at fixed rational points, hence a first-order
sentence, so by Tarski's transfer principle it holds over every real-closed field, the surreal numbers included;
surreal coefficients add no statement of that kind. The greatest common divisor and the dimension of the cubics at
p in result 9 are properties of polynomials with rational coefficients and are unchanged by extending the field;
they describe the zero set over an algebraically closed field, and the real points of that cone, over the reals or
any real-closed field, may have smaller dimension. The generic statement of ledger row A5-704
quantifies over dense open sets of the annihilator and is not covered by this transfer as written. The jet obstructions of results 3 and 4 are the part of the valuation-jump picture that
depends on the algebra.

The jump of an arc is computed twice and the two agree on every arc
([valuation_jump_crosscheck.py](valuation_jump_crosscheck.py), record
[valuation-jump-crosscheck.json](valuation-jump-crosscheck.json), ledger row A5-714):

- Here, from the product coefficients c_m of `zero_product_jets.mul`.
- In the gororoba-open binding `surreal_algebra_py`, from exact Hahn-series coordinates through `valuation_jump`.

The binding's product equals the cd_core table on all 256 basis pairs of A_4 and all 1024 of A_5. On 823 polynomial
arcs at the A_4 pair, the five A_5 class representatives and two pairs with nonzero product, the two jumps agree:

- At the zero pairs, constant and annihilator arcs are infinite.
- Every basis tangent has jump 1.
- Kernel and pair jets have jump 2 or are infinite.
- At p, the degree-3 truncations of exp(t D) for the 21 octonion derivations have jump 4 (16 of them) or are
  infinite (5).
- The pairs with nonzero product have jump 0.

A reference with one negated sign, a jump shifted by one and binding coordinates truncated at precision 2 each
produce disagreements (`--self-test`). The binding coordinates are exact series, so an exact-zero product reads
as an infinite jump; a finite precision censors it to a lower bound. The record carries the sha256 of the loaded
extension, and `--check` rejects any other build, a pure-Python stand-in and a module that fails to import.

## Relation to other records

The strata records classify the nullity strata of single elements; this record studies pairs. Statement 22 of
[the nullity-transitions record](../a5-nullity-transitions/README.md) finds a rank-4 locus of the compression pencil
at the VB point e_3 + e_20; whether the two rank-4 obstruction forms of result 3 are restrictions of that pencil is
ledger row A5-708.

## Predictions

[PREDICTIONS.md](PREDICTIONS.md) holds the predictions in the order they were written and the outcome of each. The
first class table and a survey with coefficients in [-3, 3] ran before any prediction and count as exploratory;
their observations reappear here only through the predicted runs. Four predictions failed in whole or in part:
extension to order 3 at p (result 4), P-S1 (b) (result 8), and P-N1 (a) and its line test (b) (result 9). The
greatest common divisor and the dimension of the cubics at p were computed after the review of results 8 and 9,
with no prediction written first.

## Files

| File | Content |
|---|---|
| [zero_product_jets.py](zero_product_jets.py) | the record script: `--out`, `--check`, `--self-test` |
| [result.json](result.json) | sections `convention`, `A4`, `A5`, `nullity12`, `orbit_reps`, `point_p`, `controls`, `mirror` |
| [vb_sheet_rank.py](vb_sheet_rank.py) | rank dmu on VB x VB pairs against the sheets and boost ratios of the factors: `--out`, `--check`, `--self-test` |
| [vb-sheet-rank.json](vb-sheet-rank.json) | sections `annihilators`, `pairs`, `boosted` and `off_sheet` |
| [order3_obstruction.py](order3_obstruction.py) | order of the generic obstruction at the class (12, 12) pairs below rank 32, and the cubic order-3 obstruction map: `--out`, `--check`, `--self-test` |
| [order3-obstruction.json](order3-obstruction.json) | sections `pairs`, `p` and `cubic` (with `polynomials_at_p`) |
| [order3-cubics-p.sing](order3-cubics-p.sing) | the four cubics at p as a Singular input, written by `order3_obstruction.py --out`; `Singular -q` on it prints `dim 8, mult 81` |
| [valuation_jump_crosscheck.py](valuation_jump_crosscheck.py) | the arc valuation jump of this record against `surreal_algebra_py.valuation_jump`: `--out`, `--check`, `--self-test` |
| [valuation-jump-crosscheck.json](valuation-jump-crosscheck.json) | sections `convention` and `points` (jump tally and disagreements per arc family) |
| [vb_offsheet_ratio_rank.py](vb_offsheet_ratio_rank.py) | rank dmu at the off-sheet VB x VB pairs against the ratio pair of the factors: `--out`, `--check`, `--self-test` |
| [vb-offsheet-ratio-rank.json](vb-offsheet-ratio-rank.json) | tallies by ratio pair and ratio product over the axis and off-axis points, predictions P-R1 to P-R4, the reciprocal-rule finding and the A5-716 controls |
| [PREDICTIONS.md](PREDICTIONS.md) | predictions written before each run and their outcomes |
| [PREDICTIONS-mechanism.md](PREDICTIONS-mechanism.md) | predictions of the mechanism test of ledger A5-719 and the addendum of its extension, committed before each run |
| [offsheet_mechanism.py](offsheet_mechanism.py) | the cokernel projection on mu at the off-sheet pairs and the Smith forms of dmu over Q[t] on the twin families: `--out`, `--check`, `--self-test` |
| [offsheet-mechanism.json](offsheet-mechanism.json) | sections `test_A` (shape tally, exhaustive tally over 227136 pairs), `test_C` (144 cases with invariant factors, ranks at specialization points and at complex roots) and the verdicts per prediction |
| [exploratory/](exploratory/README.md) | the first pass that preceded every prediction: its script as text and its three outputs |

## Reproduction

    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/zero_product_jets.py --self-test
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/zero_product_jets.py --check

Measured: 45 s wall on 32 workers (16 cores), 31 MB maximum resident set, Python 3.14.9 with the standard library only.
Gate `core-a5-zero-product-jets` replays the record: 451 s wall through the gate runner on six workers of the
build host, and 305 s wall with 1,287 s of CPU in a direct run there. Gate `core-a5-zero-product-jets-self-test`
runs the controls (14 s).

    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/vb_sheet_rank.py --self-test
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/vb_sheet_rank.py --check

Measured: 7 s wall for `--out` on the compute workstation under `ci-py3.14.7`, 29 MB maximum resident set.

    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/order3_obstruction.py --self-test
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/order3_obstruction.py --check

Measured: 156 s wall for `--out` on the compute workstation under `ci-py3.14.7`, 78 MB maximum resident set;
the script imports sympy for the cubics at p. Then:

    Singular -q docs/evidence/a5-zero-product-jets/order3-cubics-p.sing

prints `dim 8, mult 81` (Singular 4.4.1, under 1 s).

The cross-check needs the compiled binding (`docs/PYTHON.md`, "Rust extension surreal_algebra_py") and exits 77 with
a `skipped:` line without it:

    SURREAL_ALGEBRA_PY_DIR=DIR "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/valuation_jump_crosscheck.py --self-test
    SURREAL_ALGEBRA_PY_DIR=DIR "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/valuation_jump_crosscheck.py --check

Measured: 1 s wall on the compute workstation under `ci-py3.14.7` (CPython 3.14.7), binding built from gororoba-open
commit 86af6ba6d.

    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/vb_offsheet_ratio_rank.py --self-test
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/vb_offsheet_ratio_rank.py --check

Measured: about 8 minutes wall for `--out` on the compute workstation (iqm-pin interpreter, 32 CPUs shared with other
work at load near 55), in a 16 GiB scope.

    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/offsheet_mechanism.py --self-test
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/offsheet_mechanism.py --check

Measured: 204 s wall for `--out` on XXXXXXXXX (iqm-pin interpreter, 12 workers, 32 CPUs shared with other work), in an
8 GiB scope. The Smith forms need python-flint.

Review of result 10: [review record](../../archive/reviews/offsheet-mechanism/README.md).
