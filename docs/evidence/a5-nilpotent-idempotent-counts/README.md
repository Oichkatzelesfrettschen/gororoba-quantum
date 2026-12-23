# Nilpotents and idempotents of the Cayley-Dickson algebra over F_p

Over F_p, p odd, the Cayley-Dickson algebra A_n of dimension 2^n with the product of
[`gororoba_quantum/cd_core.py`](../../../gororoba_quantum/cd_core.py) has these elements and counts, computed by
exhaustive enumeration at seven pairs (n, p) and proved as a characterization for every odd p and every n.
[`scripts/a5_nilpotent_idempotent_counts.py`](../../../scripts/a5_nilpotent_idempotent_counts.py) enumerates every
element of F_p^(2^n). Ledger rows A5-661 (the characterization and the seven counts), A5-662 (the general count
formulas), A5-763 (the counts at every vector of nonzero doubling parameters and the isotropic-line identity), A5-764
(two-term kernels over every field of characteristic other than 2) and A5-765 (the identity needs anticommutativity of
distinct units, not associativity). The predictions for the schema 2 sections were committed before their first run
([predictions.md](predictions.md)).

## Proof of the characterization (every n, every odd p)

In every Cayley-Dickson algebra over a field of characteristic other than 2, each element x = x_0 + v (x_0 real, v pure
imaginary, v^2 = -N(v) 1) satisfies x^2 = 2 Re(x) x - N(x) 1, with N(x) = x_0^2 + N(v), for the cd_core product the
sum of the squared coordinates (the parameterized doubling below weights the square of coordinate k by N(e_k), a
signed product of parameters): x^2 = x_0^2 + 2 x_0 v + v^2 = 2 x_0 (x_0 + v) - (x_0^2 + N(v)). The script checks
this identity at every element it enumerates, with the product computed from the sign table.

- **Square zero.** Let x != 0 with x^2 = 0. A scalar c has c^2 != 0 unless c = 0, so x is not a scalar, and 1 and x
  are linearly independent. Then 2 Re(x) x = N(x) 1 forces Re(x) = 0 and N(x) = 0. Conversely Re(x) = 0 and N(x) = 0
  give x^2 = 0. So the nonzero nilpotents of index 2 are the nonzero pure imaginary vectors of norm 0.
- **Fourth power.** Put y = x^2 = 2 Re(x) x - N(x) 1, an element of span(1, x). If y != 0 and y^2 = 0, the previous item
  gives Re(y) = 0 and N(y) = 0. Expanding with the Euclidean inner product, Re(y) = 2 Re(x)^2 - N(x) and N(y) = N(x)^2,
  so N(x) = 0, then Re(x) = 0, then y = 0, a contradiction. So x^4 = (x^2)(x^2) = 0 implies x^2 = 0: the algebra has no
  nilpotent of larger index of this form. The step N(y) = N(x)^2 uses no multiplicativity of N, which fails from
  dimension 16 on: y lies in span(1, x), and N restricted to span(1, x) is the norm of the commutative quadratic algebra
  F[t]/(t^2 - 2 Re(x) t + N(x)), a + bt -> a^2 + 2ab Re(x) + b^2 N(x), which is multiplicative.
- **Every index.** The subalgebra F[x] is a quotient of F[t]/(t^2 - 2 Re(x) t + N(x)) by the identity, so it has
  dimension at most 2 and is commutative and associative; powers x^k are therefore well defined. If x^k = 0 for some
  k and x is not a scalar, the minimal polynomial t^2 - 2 Re(x) t + N(x) divides t^k, so it equals t^2, Re(x) = 0,
  N(x) = 0 and x^2 = 0. No nilpotent of any index above 2 exists, in any dimension.
- **Idempotents.** Let x be an idempotent other than 0 and 1. It is not a scalar (c^2 = c gives c = 0 or 1), so
  (2 Re(x) - 1) x = N(x) 1 forces Re(x) = 1/2 and N(x) = 0, that is N(v) = -1/4. Conversely such an x satisfies x^2 = x.

Prior source: Flaut and Baias (arXiv 2403.18645v2) derive the identity as eq. (1.) for every algebra with a scalar
involution, and the index 2 of every nilpotent as Remark 3(iv) for the Cayley-Dickson algebras over Z_p with every
parameter -1. Aristidou, Brown and Chailos (2024, doi 10.24193/subbmath.2024.1.01) state both characterizations for
the octonions over Z_p, as Theorems 3.1 and 3.9; the wording of 3.1 leaves out the idempotents 0 and 1.

## Statements, each checked by `--check`

The enumeration covers (n, p) in {(2, 3), (2, 5), (2, 7), (3, 3), (3, 5), (3, 7), (4, 3)}; the largest case has
3^16 = 43,046,721 elements.

1. **Identity.** x^2 = 2 Re(x) x - N(x) 1 holds at every enumerated element (0 failures in all seven cases).
2. **Nilpotents.** The set {x : x^2 = 0} equals {x : Re(x) = 0, N(x) = 0} element for element (0 mismatches), and has
   p^(2^n - 2) elements including zero. The totals are 9, 25, 49, 729, 15625, 117649 and 4,782,969.
   Removing zero leaves p^(2^n - 2) - 1 elements.
3. **Index.** {x : (x^2)(x^2) = 0} has the same counts: the enumeration finds no nilpotent of larger index.
4. **Idempotents.** The idempotents other than 0 and 1 number p^(2^n - 2) + p^(2^(n-1) - 1): 12, 30, 56, 756, 15750,
   117992 and 4,785,156.

## Counts over odd finite fields

For a finite field of order q with trivial star and 2 nonzero, set
m = 2^n - 1 = 2k + 1. The cd_core norm of a pure vector is the sum of its
m squared coordinates, and the number of vectors of norm c is
q^(2k) + q^k χ((-1)^k c). At c = 0 the character vanishes. For n ≥ 2,
k is odd and c = -1/4 gives χ(1/4) = 1. These two slices give the
square-zero and nontrivial idempotent counts respectively.

To derive the point count, let χ denote the quadratic character with
χ(0) = 0. One square has 1 + χ(c) roots. The map (x, y) ↦ (x+y, x-y)
is invertible because 2 is a unit. Thus x² - y² = t has q - 1 solutions
for t nonzero and 2q - 1 for t = 0. Counting y first and subtracting q
gives the sum over x of χ(x² - t) as q [t = 0] - 1. Consequently

    Σ_x Σ_y χ(c - x² - y²)
      = χ(-1) Σ_x (q [c = x²] - 1)
      = q χ(-1) χ(c).

Adding two coordinates multiplies the constant term by q² and the
character term by q χ(-1). Induction gives the displayed count.
The quadratic identity above supplies both norm slices for the product
used here. The seven enumerations check individual instances.

### Lean proof for CayleyDickson.Tower (A5-662)

For n ≥ 2 over a finite field of order q with trivial star and 2 nonzero,
`CayleyDickson.Tower.card_square_zero_odd` counts q^(2^n - 2) square-zero elements (x * x = 0),
including zero. `CayleyDickson.Tower.card_nontrivial_idempotents_odd`
counts q^(2^n - 2) + q^(2^(n-1) - 1) idempotents after excluding 0 and 1.
Both theorems concern the Cayley-Dickson tower in Lean. The sign of
that tower equals a transcription of the loop of `cd_core.cd_sign` at every level (`PythonSign.cdSign_eq_sign` in
`lean/GororobaMath/CayleyDickson/PythonSign.lean` at `ac1345cd63773cad6ac9ee7ebe5c894c7d3443b5`,
SHA-256 `812a56fad7a7b4eb6e93d4e591164df1ba7a7af6b2378a7b6e4685882301273e`); the transcription is read, not proved. The enumeration
above checks the Python product at the seven stated pairs.

The source is `gororoba-math:lean/GororobaMath/CayleyDickson/OddFieldCounts.lean`
at commit `9bb2ec911a3202b5df8eefeae4aa4e2c8cc6dafd`,
SHA-256 `4de3fba980551ed3ef3c023561037ec439d15cdf04ed6b6ccf7615efcc3d64b7`.

## Doubling parameters and generic sign tables (A5-763, A5-765)

The doubling (a, b)(c, d) = (ac + g conj(d) b, da + b conj(c)) with parameters (g_1, ..., g_n), first doubling first,
gives the cd_core product at every g_i = -1: the record compares the two on every basis pair of levels 1 to 5
(0 mismatches). Its norm is the diagonal form sum_k N(e_k) x_k^2 with N(e_0) = 1 and, for k >= 1,
N(e_k) = -(coefficient of e_0 in e_k e_k): the tensor product <1, -g_1> ⊗ ... ⊗ <1, -g_n>, the n-fold Pfister
form <<g_1, ..., g_n>> in the convention <<a>> = <1, -a>. Statements 5 and 6 take every g_i nonzero in F_q; a zero
parameter makes the form degenerate, and the idempotent formula then fails (control below).

5. **Parameters.** At 15 parameter vectors, (1, -1), (g, g) and (g, 1) for n = 2 over F_3, F_5, F_7 and (1, 1, 1),
   (g, g, g) and (g, 1, -1) for n = 3 over F_3, F_5, with g a nonsquare, the identity holds at every element and the
   square-zero and idempotent counts equal the formulas of statements 2 and 4. Mechanism: for n >= 2 each -g_i appears
   2^(n-1) times on the diagonal, so the discriminant is a square and the character term of the count is χ(1/4) = +1
   for every vector of nonzero parameters. Separately, every n-fold Pfister form over F_q with n >= 2 is hyperbolic,
   since every form of dimension 3 or more over a finite field is isotropic; statement 6 uses that. At n = 1 an
   idempotent 1/2 + v e_1 has g_1 v^2 = 1/4, so the count is 1 + χ(g_1): parameter -1 over F_3 gives 0 idempotents
   other than 0 and 1, parameter 1 gives 2 (control below).
6. **Isotropic lines.** Every case and parameter row satisfies
   idempotents + (square-zero - 1)/(q - 1) = (q^h - 1)(q^(h-1) + 1)/(q - 1), h = 2^(n-1) (h, not the k = h - 1 of the point count above), the number of isotropic lines
   of a hyperbolic form of dimension 2h. Mechanism: an isotropic line with Re(x) != 0 meets the slice Re(x) = 1/2 at
   exactly one point, an idempotent by the identity, and an isotropic line inside Re(x) = 0 is a line of square-zero
   elements. As integers the two count formulas sum to the right side for every q and h; the content is the bijection.
   At n = 2, q = 3: 12 + 4 = 16.
7. **Generic sign tables.** Four tables per level, drawn from seed 23436 (ANU QRNG draw
   `docs/evidence/anu_qrng/draw-2026-12-19T195420Z.json`, index 0) with e_0 = 1, e_i^2 = -1 and s(i, j) = -s(j, i)
   for distinct imaginary indices and nothing else imposed, give 0 identity failures and the same counts at n = 2
   over F_3 and n = 3 over F_3 and F_5. The four n = 3 tables fail associativity on 156, 136, 136 and 144 of the 512
   ordered basis triples (the cd_core octonions on 168); at n = 2 two tables fail on 12 of 64 triples and two are
   associative. Mechanism: v^2 = sum_i v_i^2 e_i^2 + sum_(i<j) v_i v_j (e_i e_j + e_j e_i) = -N(v), so the identity
   needs only those three properties of the table.
8. **Mutation, read with 7.** The negated entry s(1, 2) of A_2 makes e_1 e_2 = e_2 e_1 = -e_3 and adds the cross term
   -2 v_1 v_2 e_3, nonzero exactly when v_1 v_2 != 0: 3 * 3 * 2 * 2 = 36 of the 81 elements of A_2 over F_3. The
   mutant also fails associativity on 10 of the 64 basis triples, so the mutation alone separates neither property;
   statement 7 and the cd_core tables at n = 3 and 4, which fail associativity on (D - 2)(D - 4)(D + 6)/2 basis
   triples (A5-649), show that the identity needs anticommutativity of distinct units and not associativity.

Lean, in gororoba-math at `ac1345cd63773cad6ac9ee7ebe5c894c7d3443b5`: `lean/GororobaMath/CayleyDickson/ParameterTowerCounts.lean`
(SHA-256 `dc2095041fa3e2778ed6cf7fa21c1479706e8e64625bdac6cfac221ad2ce5229`) proves the counts of statement 5 at every vector of nonzero
parameters; `SignTableQuadratic.lean` (`00baaacd2d8d921227394ecc8adc14a3dae926a975cd98e2496bea3999df638a`) and
`SignTableCounts.lean` (`857c6d380c8fa88616a3cc99bd0fe6c12b98b33eee20f7b4860182931aa4d049`) beside it prove the identity of
statement 7 for every table, its counts for n ≥ 2 over finite fields with 2 nonzero, and the 36 of 81 of statement 8. The line count of statement 6 has no Lean statement.

## Two-term kernels over fields of odd characteristic (A5-764)

For a = e_i + s e_j with 0 < i < j < D and s = +1 or -1, the pairing k <-> k' = k ^ i ^ j has no fixed points, and L_a
maps span(e_k, e_k') into span(e_(i^k), e_(j^k)), a pair of the same pairing, by the 2 x 2 block
[[s(i, k), s s(j, k')], [s s(j, k), s(i, k')]] of entries +-1, with determinant s(i, k) s(i, k') - s(j, k) s(j, k'). The relative sign s
enters both off-diagonal entries and cancels (s^2 = 1), so the determinant does not depend on it. The block is
singular exactly when the four-sign product s(i, k) s(i, k') s(j, k) s(j, k') equals +1
([annihilator_strata.py](../../../gororoba_quantum/annihilator_strata.py) certifies the blocks). The rank of L_a is
the sum of its block ranks.

9. **Gram spectrum.** A block of determinant +-2 has orthogonal columns of squared length 2; a block of determinant 0
   has parallel columns and Gram eigenvalues 0 and 4. So L_a^T L_a has spectrum {0^ν, 2^(D - 2ν), 4^ν}. The record
   checks G (G - 2)(G - 4) = 0 and tr G = 2D exactly, which fix the eigenvalues and force equal multiplicities of 0
   and 4 (the trace holds by construction, since each column of L_a has two entries +-1), for every two-term element
   at D = 16 and 32.
10. **Relative sign.** ν(e_i + e_j) = ν(e_i - e_j) for every pair at D = 16 and 32 (0 differences).
11. **Reduction mod p.** A block of determinant +-2 stays invertible over every field where 2 is a unit, and a block
    of determinant 0 keeps rank 1, so rank over F_p equals rank over Q for every odd p: 0 mismatches at p in
    {3, 5, 7, 11}. The kernel dimension has a machine-checked counterpart for `CayleyDickson.Tower`:
    `finrank_ker_mulLeft_e_add_e` and `finrank_ker_mulLeft_e_sub_e` in
    `gororoba-math:lean/GororobaMath/CayleyDickson/TwoTermNullity.lean` (commit
    2e99ee543f22f729bc590f2c3b508e0caff1192d, sha256 1883dbac014ea937af584639ba115446b118fdfa00fbf94ec602fc0e1252f3f4)
    equate it, for either sign and at every level, with one count of index pairs, over every nontrivial commutative
    ring with the identity as star in which 2 is a non-zero-divisor. Its case of a field is statement 11 for that
    algebra. The sign of that algebra equals a transcription of the loop of cd_core.cd_sign at every level
    (`PythonSign.cdSign_eq_sign`, cited under A5-662), which is read against the Python text; the block argument above
    proves the statement for cd_core on its own. The two-term zero divisors of the real algebra therefore exist in A_4(F_p) and above with the same
    kernel dimensions. Modulo 2 every block becomes the all-ones block of rank 1, and every L_a has rank D / 2.
12. **Census.** At D = 16, ν = 4 at 84 elements (42 index pairs, each with both signs) and ν = 0 at the other 126; at
    D = 32 (930 elements), ν = 0, 4, 8 and 12 at 342, 168, 168 and 252 elements. Every count is even, as statement 10
    requires. Both histograms agree with the census that
    [annihilator_strata.py](../../../gororoba_quantum/annihilator_strata.py) asserts under gate `core-043`, which
    counts kernels block by block where this record takes ranks over Q and five finite fields; predictions.md left the
    D = 32 numbers unpredicted because that census was not consulted before the run. The equal counts at ν = 4 and 8
    follow from the doubling rule that ledger row A5-262 records.
    `gororoba-math:lean/GororobaMath/CayleyDickson/TwoTermRecursion.lean` (commit
    12e22fcdebaa0b3b369a8c5197daba380a160d15, sha256 74ba808326289728c9eedd5caa08d2889301547c8c200262cb612d8403f413b7)
    proves the rule at every level for `CayleyDickson.Tower`, with the same boundary to cd_core: with h = D / 2, two
    units of the same half have twice the kernel dimension of their low parts, and units of different halves with
    distinct nonzero low parts have h - 4 minus twice it. The 84 elements with ν = 4 at D = 16 therefore give 84 + 84
    same-half elements with ν = 8 at D = 32, and 2 * 84 cross-half elements with ν = 16 - 4 - 8 = 4. The retained
    census by halves (`results/hw_estimate/annihilator_strata.json`) holds these four numbers.

Over fields of characteristic other than 2, two mechanisms produce annihilation, and the norm form decides which
appear; the field enters through the norm forms it admits (over F_q every form of dimension 3 or more is isotropic, so
norm isotropy is forced from n = 2 on). Norm isotropy (N(x) = 0, so x conj(x) = 0) is quadratic in x; it gives the
square-zero elements and idempotents above over F_q for n >= 2 and appears over R in the split Cayley-Dickson
algebras, and only a definite norm excludes it. Sign-table block degeneracy needs only characteristic other than 2,
starts at dimension 16 and gives anisotropic zero divisors, since N(e_i +- e_j) = 2. Over F_p from dimension 16 on
both occur. The two-term zero divisors (N = 2) and the square-zero elements (N = 0) are disjoint; whether other
isotropic elements also carry enlarged sign-table kernels lies outside this record. Over R with the definite norm only
the second mechanism occurs. The equation ab = 0 is bilinear in the two elements; the four-sign condition is a
condition on the table.

## Controls

`--check` also recomputes the seven controls below, each at its recorded counts.

| Control | Result |
|---|---|
| s(1, 2) negated, A_2 over F_3 | identity fails at 36 of 81 elements; 1 nilpotent against 9; 8 idempotents against 12; 8 predicate mismatches; associativity fails on 10 of 64 basis triples |
| s(1, 2) negated, A_3 over F_3 | identity fails at 2916 of 6561 elements; 369 nilpotents against 729; 432 idempotents against 756; 360 mismatches |
| A_1 over F_3 (outside the hypothesis, n >= 2) | 0 idempotents other than 0 and 1, against the formula's 2 |
| A_1 over F_5 | 2 idempotents, equal to the formula's 2 |
| A_1 over F_3 at parameter 1 | 2 idempotents, against 0 at parameter -1: at n = 1 the count is 1 + χ(g_1) |
| A_2 over F_3 at parameters (1, 0) and (0, 1) | degenerate norm: 9 square-zero elements, 18 idempotents against the formula's 12; the identity still holds at every element |

The cd_core cases themselves fail associativity on (D - 2)(D - 4)(D + 6)/2 basis triples, 0, 168 and 1848 at
D = 4, 8 and 16, the A5-649 count, which `--check` requires.

`--self-test` runs seven paired controls: baseline and one negated sign for the identity, the nilpotent
predicate and the nilpotent count; the idempotent formula at n = 2 against n = 1; parameter independence at n = 2
against the parameter dependence at n = 1; a generic antisymmetric table against the same table with one symmetric
pair; and the two-term kernel rank over F_3 against F_2.

## Reproduction

```sh
"$PYTHON" -B -W error scripts/a5_nilpotent_idempotent_counts.py --check docs/evidence/a5-nilpotent-idempotent-counts/result.json
"$PYTHON" -B -W error scripts/a5_nilpotent_idempotent_counts.py --self-test
```

Gates `core-a5-nilpotent-idempotent-counts` and `core-a5-nilpotent-idempotent-counts-self-test` run both.
