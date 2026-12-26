# Doubling formulas that differ by order and conjugation

The algebra A_(n+1) consists of pairs over A_n with (a, b)(c, d) = (ac - d* b, da + b c*) and (a, b)* = (a*, -b). The literature uses other
orders and conjugations. This record settles which of them give the same algebras.

A *formula* is (a, b)(c, d) = (f_1 - f_2, g_1 + g_2), where f_1 is a product of a and c, f_2 of b and d, g_1 of a and d, g_2 of b and c, in either order and with
or without a conjugation on each factor, and (1, 0) is the unit. There are 256: the unit forbids a conjugation on a and c in f_1, on d in g_1 and on b in g_2.

## Theorem

1. Exactly four formulas double the quaternions to an algebra with N(xy) = N(x) N(y):

   | Formula | Map to the standard formula |
   |---|---|
   | (ac - d* b, da + b c*) | the identity |
   | (ac - d b*, a* d + c b) | (a, b) -> (a, b*) |
   | (ca - b d*, a d + c* b) | (a, b) -> (a*, b*) |
   | (ca - b* d, d a* + b c) | (a, b) -> (a*, b) |

2. Take one of the four at each doubling step, in any sequence. The algebra of dimension 2^n is isomorphic to A_n for every n, by a map that sends each basis unit to
   itself or to its negative.
3. The four further formulas that Bales counts as doubling products, (ca - d b*, a* d + c b), (ac - b* d, d a* + b c), (ca - d* b, da + b c*) and
   (ac - b d*, a d + c* b), have zero divisors at dimension 8, so they do not give the octonions.

## Proof

1 is a comparison of structure constants, over all 256 formulas: the numbers with a multiplicative norm over R, C and H are 256, 32 and 4.

2. Let s and t be the maps of the table. The conjugate of a product is the product of the conjugates in reverse order, so each s of f_1 - f_2 and each t of g_1 + g_2
is again a sum of two words. In each row they equal the words of the standard formula at s a, t b, s c, t d. This uses the rule for conjugates alone, so (a, b) -> (s a, t b) is
an isomorphism from the double by the formula to the standard double, over every algebra with an involution. It commutes with (a, b)* = (a*, -b). Induct on n: an isomorphism of the
algebras at step n that commutes with conjugation carries over to their doubles by one formula, and the map of the table follows it. Conjugation and all these maps are diagonal in the
basis units with entries 1 and -1.

3. With units numbered so that e_(k+h) = (0, e_k), each of the four has 48 zero products (e_i + s e_j)(e_k + t e_l), i < j, k < l, s and t signs, at dimension 8. The octonions have none. QED.

So a result on A_n that does not name basis signs holds for all four conventions, and a sign table moves between them by the map of the table.

## Checks

[`scripts/cd_doubling_formulas.py`](../../../scripts/cd_doubling_formulas.py) enumerates the 256 formulas, finds the maps by equality of words, applies the
composed maps to the full multiplication tables of all 256 sequences at dimension 16 and of the four constant sequences at dimensions 32 and 64, and counts the zero products
([result.json](result.json)).

The prediction before the run said eight formulas over H, taken from a memory of Bales's title. It failed: the run gives four. Bales requires that e_p e_q = e_r implies
e_q e_r = e_p, which eight formulas satisfy, and states on p. 8 that four of them give the octonions.

## Lean

The three formulas besides the Cayley-Dickson one are the opposite product, the doubling over the opposite lower level and the opposite of that; under (a, b) -> (a, -b*), (a, b) -> (a*, b*) and x -> x* they become the Cayley-Dickson product, at every level and over every nonassociative ring with a star:
`Tower.negStar_mk_twisted`, `Tower.starHalves_mk_conjugate` and `Tower.star_mk_opposite` in gororoba-math `lean/GororobaMath/CayleyDickson/DoublingFormulas.lean`, sha256
`57c1ed8ee498f9fc82f2f36a0147201b52b85c7d19c709fb99711dd038b10e91`, commit b6966220a. Every sequence of the four formulas gives an algebra with star isomorphic to the tower, over every nonassociative ring with a star: `Tower.seqIso_seqMul`, `Tower.seqIso_one` and `Tower.seqIso_star` in
`lean/GororobaMath/CayleyDickson/DoublingSequences.lean`, sha256 `65def8cc265a679fde87825ad35d1a659a5c395740af56cfa5062535280fd4c8`, commit 168db8e73, where `Tower.seqMul` matches `built` of this script on every sequence of length 1 to 3 (`ci/compare_doubling_sequences.sh` of gororoba-math). The values +-e_k of the map on the basis units and the census of the 256 formulas are not formalized.

## Sources

J. W. Bales, *The Cayley-Dickson doubling products*, arXiv 1707.07318v4, pp. 8 and 13: the eight products, the four that give the octonions, and zero divisors of
the other four. The paper compares the products by their sign tables; no isomorphism at every level was found in it by a search of its text for that word. Statement 2 is
elementary and may be folklore.

## Reproduce

    "$PYTHON" -B -W error scripts/cd_doubling_formulas.py --check docs/evidence/cd-doubling-formulas/result.json
