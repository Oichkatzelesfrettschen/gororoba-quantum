# Gram-sampler fixed space: a group formula for mu, its lower bound and the equality case

`result.json` is the output of [`scripts/cd_gram_fixed_space.py`](../../../scripts/cd_gram_fixed_space.py) `--out`;
`--check` recomputes it and compares bytes, and `--self-test` runs the controls of its detectors.
[predictions.md](predictions.md) states F1 to F5 and entered git in a commit of its own (3b770d8d5) before the two
ANU draws of the random supports (752457637, stamps 2026-12-24T050823Z and T050826Z) and before the producer.

## Why the record exists

Statement 4 of [the moment-levels record](../cd-gram-moment-levels/README.md) proves that the fixed-space dimension mu
of the path sampler's transfer operator satisfies mu >= 2^(1 + n - rho), rho the GF(2) rank of the differences of the
support S, and finds equality on fourteen supports and failure on others, so the rank alone does not decide it. This
record derives mu exactly from the group the letters generate, states the condition for equality, and tests the
formula against the block route of that record on every support at n = 4, every support of size at most 4 at n = 5 and
fresh ANU supports at n = 5 to 8.

**Evidence class.** Exact: every rank, GF(2) elimination and count. The theorem and its corollary are proved below;
the families are a computed check of the proof, and F1 is the one independent check among F1 to F4 (below).

## Objects

The letters are the signed translations l_(p,q) = L_p^T L_q of the moment-levels producer: l e_u = s(u) e_(u xor p xor q),
for p = q in S and for both orders of every pair of S with a nonzero defect operator. T = (1 / M_1) sum over letters of
l (x) l, and block d of T acts on the entries (u, u xor d). G is the group the letters generate, H' its image in the
translations (the span of p xor q over the defect pairs, of rank rho'), and N the kernel, the diagonal elements of G.
chi(u) is the character g -> g_(u,u) of N, and the classes C are the sets of indices with equal chi.

## Theorem and proof

**Theorem.** Block d of T has fixed space of dimension 2^(-rho') #{u : chi(u) = chi(u xor d)}, and
mu = 2^(-rho') sum over classes C of |C|^2.

1. *The fixed space of T is the commutant of G.* Each l (x) l is orthogonal, and the letters are closed under
   transposition (l_(p,p) = I, and l_(q,p) = l_(p,q)^T). If Tv = v, then |v|^2 = (1 / M_1) sum <(l (x) l) v, v> and each
   term is at most |v|^2, so equality forces (l (x) l) v = v for every letter. Under e_u (x) e_v -> E_(u,v),
   (l (x) l) X = l X l^T, so the fixed vectors are the matrices X with l X = X l, the commutant of G.
2. *The count per block is the character norm of a monomial representation.* A signed translation keeps u xor v, so
   each block is G-stable. G moves the positions (u, u xor d) of block d through H' alone, freely, so each orbit has
   2^(rho') positions and the stabilizer of a position is N, which acts on e_u (x) e_(u xor d) by chi(u) chi(u xor d).
   An orbit carries a fixed vector, unique up to scale, exactly when that character is trivial, that is when
   chi(u) = chi(u xor d); conjugation by G permutes N, so the condition holds on all of an orbit or none of it. Summing
   over the blocks gives the formula for mu, the identity dim End_G(V) = (1 / |G|) sum chi_V(g)^2 for the real
   monomial representation V.
3. *N is computable from the letters.* With F the free group on the generators, G = F / R_G and H' = F / R_H with
   R_G inside R_H, so N = R_H / R_G is the normal closure in G of the relators of the elementary abelian group H':
   the squares and commutators of the generators and the products that a linear relation among their translations
   gives. Conjugation by an element of translation h moves a diagonal element by h, so N is the GF(2) span of those
   relators and their translates by H'. `group_route` computes exactly that span.

**Corollary (bound and equality).** Let t = 2^(n-1). Statement 4 of the moment-levels record proves that L_t commutes
with every letter; L_t is a signed translation by t, so conjugating an element of N by L_t returns it, and
chi(u xor t) = chi(u). Every class is then a union of pairs {u, u xor t}, so sum |C|^2 >= 2 * 2^n, and the blocks
d = 0 and d = t each hold exactly 2^(n - rho'). H' lies in the span H of the differences, so rho' <= rho. Hence
mu >= 2^(1 + n - rho') >= 2^(1 + n - rho), with equality exactly when rho' = rho and every class has two elements.
The excess splits in two parts: 2 (2^(n - rho') - 2^(n - rho)) inside the blocks 0 and t, from the rank deficit, and
2^(-rho') (sum |C|^2 - 2^(n+1)) outside them, from the classes larger than a pair.

## Statements

1. **The formula matches the block route block by block (F1, holds).** On all 107,097 supports the group route and the
   block route agree in every block:

   | family | supports | equality | rank deficit alone | large classes alone | both | below the bound |
   |---|---|---|---|---|---|---|
   | E4: every nonempty support, n = 4 | 65,535 | 53,673 | 3,479 | 3,446 | 4,937 | 0 |
   | E5: every support of size 1 to 4, n = 5 | 41,448 | 9,912 | 0 | 19,072 | 12,464 | 0 |
   | R5: 8 per size 5 to 12, n = 5 | 64 | 57 | 5 | 1 | 1 | 0 |
   | R6: 5 per size 6, 8, ..., 16, n = 6 | 30 | 26 | 3 | 0 | 1 | 0 |
   | R7: 12 of size 14, n = 7 | 12 | 12 | 0 | 0 | 0 | 0 |
   | R8: 8 of size 16, n = 8 | 8 | 8 | 0 | 0 | 0 | 0 |

   The block route is `block_item` of the moment-levels producer at n <= 6 and a rank-only copy at n = 7 and 8, which
   the self-test ties to `block_item` at n = 5. Both routes read the letters through `letter_map`, which the self-test
   ties to the products L_p^T L_q of left-multiplication matrices built from `cd_core.cd_sign` at n = 3 and 4 for every p
   and q, and to `cd_core.cd_sign` directly on the 30 ordered pairs of six spread indices at each of n = 5 to 8, the levels of
   the random families. The
   self-test also ties `letters` to the defects of those matrices for every pair at n = 3 and 4 and on one
   support of twelve units at n = 6, and checks both routes against a third, the commutant solved over Z from the
   matrix letters (`commutant_dimension`, which reads neither `letter_map` nor `letters`), on all 696 supports of size
   1 to 3 at n = 4.
2. **Blocks 0 and 2^(n-1) hold 2^(n - rho') each (F2), equality follows the criterion (F3), and the excess lies where
   the corollary puts it (F4); all hold on every support.** On the 3,487 supports that fail by the rank
   deficit alone, every fixed vector lies in the blocks 0 and 2^(n-1); on every support with a class larger than a pair,
   at least one lies outside them. F2 to F4 follow from F1 and the pair structure of the corollary, so they add a check
   of the bookkeeping and not a second line of evidence.
3. **Each mutant fails (F5).** The rank-only criterion rho' = rho misclassifies 3,446 supports of E4 (and 19,072 of E5);
   the formula with rho in place of rho' disagrees with the block route on 8,416 supports of E4; a letter with one sign
   flipped changes the group-route mu on 64,488 supports of E4 and on every random support.

The cursor of the moment-levels record read 650 values of the two draws (one byte per index, high byte first), skipped
129 repeated indices and dropped no byte.

## Evaluation beside the predictions

Two verdicts read wider than the text of the predictions, each toward a stronger check. F5c evaluates the flipped-sign
mutant on every support of the record, where the predictions name the self-test supports; the self-test runs it on
its own named support as well. F4 checks "no fixed vector outside the blocks 0 and 2^(n-1)" on every support whose
classes are all pairs, the supports that reach the bound included, where the predictions name the rank-deficit
supports alone. The predictions file is unchanged.

## Consequence

A support reaches mu = 2^(1 + n - rho) exactly when the defect pairs alone span the differences of S and the diagonal
subgroup N separates every index from every other except its partner u xor 2^(n-1). The two conditions fail
independently on the enumerations. The fixed vectors outside the blocks 0 and 2^(n-1) are not the whole excess: a rank
deficit alone adds fixed vectors inside those blocks. At m = 2n on the random supports every support at n = 7 and 8
reaches the bound. **Evidence class:** the condition is proved; the counts are computed.

## What the record does not decide

- A closed form for N, or a test that avoids it: N depends on the signs, and earlier exploratory work found no feature
  of the support's XOR structure alone that predicts the non-squarefree supports.
- How often equality holds at fixed m / n as n grows; the random families are small.

## Reproduce

```sh
"$PYTHON" -B -W error scripts/cd_gram_fixed_space.py --check docs/evidence/cd-gram-fixed-space/result.json
"$PYTHON" -B -W error scripts/cd_gram_fixed_space.py --self-test
```

`--out` took 1,489 to 2,969 s over three runs with six workers, and `--check` reproduced the bytes in 1,864 s, and one BLAS thread per worker (137 MB peak per process); the eight supports at
n = 8 cost about 140 s each and the self-test takes about 8 s with six workers.
