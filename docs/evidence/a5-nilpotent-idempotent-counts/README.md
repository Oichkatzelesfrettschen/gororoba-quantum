# Nilpotents and idempotents of the Cayley-Dickson algebra over F_p

Over F_p, p odd, the Cayley-Dickson algebra A_n of dimension 2^n with the product of
[`gororoba_quantum/cd_core.py`](../../../gororoba_quantum/cd_core.py) has these elements and counts, computed by
exhaustive enumeration at seven pairs (n, p) and proved as a characterization for every odd p and every n.
[`scripts/a5_nilpotent_idempotent_counts.py`](../../../scripts/a5_nilpotent_idempotent_counts.py) enumerates every element of F_p^(2^n).
Ledger rows A5-661 (the characterization and the seven counts) and A5-662 (the general count formulas).

## Proof of the characterization (every n, every odd p)

In every Cayley-Dickson algebra over a field of characteristic other than 2, each element x = x_0 + v (x_0 real, v pure
imaginary, v^2 = -N(v) 1) satisfies x^2 = 2 Re(x) x - N(x) 1, with N(x) = x_0^2 + N(v) the sum of the squared
coordinates: x^2 = x_0^2 + 2 x_0 v + v^2 = 2 x_0 (x_0 + v) - (x_0^2 + N(v)). The script checks this identity at every
element it enumerates, with the product computed from the sign table.

- **Square zero.** Let x != 0 with x^2 = 0. A scalar c has c^2 != 0 unless c = 0, so x is not a scalar, and 1 and x
  are linearly independent. Then 2 Re(x) x = N(x) 1 forces Re(x) = 0 and N(x) = 0. Conversely Re(x) = 0 and N(x) = 0
  give x^2 = 0. So the nonzero nilpotents of index 2 are the nonzero pure imaginary vectors of norm 0.
- **Fourth power.** Put y = x^2 = 2 Re(x) x - N(x) 1, an element of span(1, x). If y != 0 and y^2 = 0, the previous item
  gives Re(y) = 0 and N(y) = 0. Expanding with the Euclidean inner product, Re(y) = 2 Re(x)^2 - N(x) and N(y) = N(x)^2,
  so N(x) = 0, then Re(x) = 0, then y = 0, a contradiction. So x^4 = (x^2)(x^2) = 0 implies x^2 = 0: the algebra has no
  nilpotent of larger index of this form.
- **Idempotents.** Let x be an idempotent other than 0 and 1. It is not a scalar (c^2 = c gives c = 0 or 1), so
  (2 Re(x) - 1) x = N(x) 1 forces Re(x) = 1/2 and N(x) = 0, that is N(v) = -1/4. Conversely such an x satisfies x^2 = x.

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
m = 2^n - 1 = 2k + 1. The number of vectors of norm c is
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
Both theorems concern the Cayley-Dickson tower in Lean. Equivalence with
`cd_core.cd_sign` lies outside their statements. The enumeration
above checks the Python product at the seven stated pairs.

The source is `gororoba-math:lean/GororobaMath/CayleyDickson/OddFieldCounts.lean`
at commit `9bb2ec911a3202b5df8eefeae4aa4e2c8cc6dafd`,
SHA-256 `4de3fba980551ed3ef3c023561037ec439d15cdf04ed6b6ccf7615efcc3d64b7`.

## Controls

`--check` also recomputes four controls, each at its measured counts.

| Control | Result |
|---|---|
| s(1, 2) negated, A_2 over F_3 | identity fails at 36 of 81 elements; 1 nilpotent against 9; 8 idempotents against 12; 8 predicate mismatches |
| s(1, 2) negated, A_3 over F_3 | identity fails at 2916 of 6561 elements; 369 nilpotents against 729; 432 idempotents against 756; 360 mismatches |
| A_1 over F_3 (outside the hypothesis, n >= 2) | 0 idempotents other than 0 and 1, against the formula's 2 |
| A_1 over F_5 | 2 idempotents, equal to the formula's 2 |

`--self-test` runs four paired controls: baseline and one negated sign for the identity, the nilpotent
predicate and the nilpotent count, and the idempotent formula at n = 2 against n = 1.

## Reproduction

```sh
"$PYTHON" -B -W error scripts/a5_nilpotent_idempotent_counts.py --check docs/evidence/a5-nilpotent-idempotent-counts/result.json
"$PYTHON" -B -W error scripts/a5_nilpotent_idempotent_counts.py --self-test
```

Gates `core-a5-nilpotent-idempotent-counts` and `core-a5-nilpotent-idempotent-counts-self-test` run both.
