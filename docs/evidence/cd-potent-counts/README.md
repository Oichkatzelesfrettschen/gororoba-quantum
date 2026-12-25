# Counts of the k-potents of the Cayley-Dickson algebras over finite fields

A_n is the Cayley-Dickson algebra of dimension D = 2^n over F_q, q odd and n >= 2, with the product of
[`cd_core.py`](../../../gororoba_quantum/cd_core.py). Powers are x^k = x (x (... x)), and x is k-potent when x^k = x, k >= 2.
[`scripts/cd_potent_counts.py`](../../../scripts/cd_potent_counts.py) counts them by enumeration at D = 4 and 8, q = 3, 5, 7 and
k = 2 to 9. The [predictions](predictions.md) were committed before the run, and all three hold.

## Count

Let g = gcd(k - 1, q - 1), G = gcd(k - 1, q^2 - 1), p the characteristic, and

    I = q^(D-2) + q^(D/2-1),   J = q^(D-2) - q^(D/2-1),   Z = q^(D-2) - 1,   u = g if p divides k - 1, else 0.

The number of k-potents is

    (g + 1) + I g (g + 1) / 2 + J (G - g) / 2 + Z u.

*Proof.* Every x satisfies x^2 = 2 Re(x) x - N(x), so the left powers of x stay in span(1, x) and the map t^m -> x^m from F_q[t]
vanishes on the multiples of m_x = t^2 - 2 Re(x) t + N(x). A nonscalar x is independent of 1, so x^k = x exactly when m_x
divides t^k - t. Write x = a + v, v pure and nonzero; then v^2 = d = a^2 - N(x), and m_x splits, is irreducible or is a square as
d is a nonzero square, a nonsquare or 0. The pure v != 0 with v^2 = d number I, J and Z in the three cases, the points of a
diagonal quadric in D - 1 variables. The scalar solutions are the g + 1 roots of t^k - t in F_q. Its roots in F_(q^2) number G + 1, which
leaves (G - g)/2 irreducible quadratic factors. The derivative k t^(k-1) - 1 at a nonzero root is k - 1, so a double root occurs only
when p divides k - 1, and then at each of the g nonzero roots. ∎

The argument uses the quadratic law alone, so the count holds for every sign table of row A5-765.

At k = 2 it gives the idempotent count of row A5-662. At k = 3 it gives 3 + 3 I: the tripotents other than 0, 1 and -1 are the three
families (Re, N) = (1/2, 0), (-1/2, 0) and (0, -1), each of size I. The first is the set of idempotents e, the second -e, and the
third 2e - 1.

## Results

- 48 of 48 counts equal the formula. At D = 8, q = 7 the enumeration covers 5,764,801 elements.
- The test file enumerates the quaternions over F_9 for k = 2 to 10. At k = 4 and 7 the characteristic divides k - 1 and q does not,
  so the double-root term is tested apart from prime q; the record itself holds prime q alone.
- Control: with the entry (1, 2) of the quaternion table negated, the count at D = 4 differs from the formula at each q.

## Prior work

Flaut and Baias, *The number of k-potent elements in the quaternion algebra H_(Z_p)* (arXiv 2412.02652), count D = 4 over Z_p by
the least exponent: 2p^2 + 2p + 1 elements at k = 3 (Theorem 14), a formula at k = 4 (Theorem 17) with the values 8, 20, 282, 110
and 912 at p = 3, 5, 7, 11 and 13, explicit values at k = 5 and a descriptive method in general. The formula above gives the
same numbers after the 2 + I idempotents are subtracted, and the test file checks the counts at k = 3 and k = 4 for these five primes. New against that paper are the closed
form in k, every q and every D = 2^n >= 4.

## Formal proof

gororoba-math `lean/GororobaMath/CayleyDickson/PotentCounts.lean` (sha256
`5702b59daa599baf19851ea6f1e2935f24bb4965341848a1f7242e155f60e245` at commit `7102b65d4b7e5c605c0bab50d1fab8c32051fef3`) proves the
divisibility criterion
(`Tower.leftPow_eq_self_iff_dvd`), the size of each fiber of (Re, N) (`Tower.card_re_norm`) and the case k = 3
(`Tower.card_nonscalar_tripotents`) at every level n >= 2 over every finite field with 2 != 0. The sum over the factors of
t^k - t for general k has the proof above and no kernel check.

## Reproduce

    "$PYTHON" -B -W error scripts/cd_potent_counts.py --check docs/evidence/cd-potent-counts/result.json

The run takes about 7 s on 12 threads.

The closed count itself is `CayleyDickson.Tower.two_mul_card_leftPow_eq_self` of gororoba-math `lean/GororobaMath/CayleyDickson/PotentCountClosed.lean` (sha256
`bfd8b450eb78585988444eb4d45b5235c1f14f2a4b6d8978f5eb6effad8b2e9c`, commit 0a3e55771), for every n >= 2, k >= 2 and finite field with 2 != 0. It states
twice the count, and it covers the power notation x (x (... x)) used here.
