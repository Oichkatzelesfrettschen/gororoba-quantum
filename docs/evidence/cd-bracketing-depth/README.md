# Leaf depth and the sign of a bracketed product of basis elements

Take basis elements e_x1, ..., e_xk of the Cayley-Dickson algebra A_n of dimension 2^n and a bracketing of their product in any order. The product is a sign times e_(x1 + ... + xk), with addition over F_2.
**Once the indices are generic, one more doubling changes that sign by a rule that reads only how deep each factor sits in the bracketing.** So the sign between two bracketings changes linearly in the new
bits. The same doubling rule, applied to dependent indices as well, gives the number of basis tuples on which the Jordan triple identity fails in closed form at every level. [`bracketing_depth.py`](bracketing_depth.py) checks each statement in integers against `cd_core.cd_sign`.

## The depth law

A bracketing is a binary tree with the factors at its leaves. Call a tuple of n-bit indices generic for the tree when every node multiplies two factors whose indices are nonzero and distinct. Append one new top bit b_i to each x_i.

**Theorem.** For a generic tuple the sign of the product changes by (-1)^(e_2(b) + sum_i depth(i) b_i), where e_2(b) = sum_(i < j) b_i b_j and depth(i) is the depth of leaf i.

*Proof.* Let phi(p, q) be the phase bit of e_p e_q, with p and q the low n bits. The doubling rule (statement (R) of [the phase note](../../notes/cd_phase_degree.md)) with top bits beta beside p and gamma beside q reads
phi' = phi(p, q), or phi(q, p) if gamma = 1, plus beta (1 + gamma) for a low part q != 0. Distinct nonzero indices anticommute, so phi(q, p) = phi(p, q) + 1, and the change is beta + gamma + beta gamma. At a node, beta and gamma are the sums of the b_i over its left and right leaves. Low parts do not change, so the tuple stays generic. Sum over the nodes of the tree. The linear parts count
b_i once for every ancestor of leaf i, which is its depth. The products beta gamma at a node collect the pairs b_i b_j that the node separates, and every pair is separated at exactly one node, so they add to e_2(b). ∎

e_2 depends neither on the bracketing nor on the order of the factors, so it cancels between two products of the same factors:

- **The sign between two bracketings changes linearly** in the new bits, on tuples generic for both, with coefficient depth(i) - depth'(i) mod 2 at factor i. For (x y) z against x (y z) the depths are (2, 2, 1) and (1, 2, 2): the associator sign flips
  exactly when the new bits of x and z differ. This case of three factors is the stable form of the
  [associator defect census](../../notes/topics/cd_associator_defect_census.md), proved there before; the law extends it to every bracketing.
- **Unequal depth parity gives disagreement 1/2 in the limit.** The relative sign flips on half of the 2^k lifts of each tuple generic for both trees, and the fraction of other tuples tends to 0. The five
  bracketings of four factors have five different parities, so any two of them disagree on half of all tuples in the limit.
- **Equal depth parity freezes the relative sign** at the level where the tuple becomes generic. It does not make the products equal. The first cases have five factors, where 14 bracketings fall into 10 classes; one pair is
  x1 (x2 ((x3 x4) x5)) and ((x1 (x2 x3)) x4) x5. Each of the four pairs with equal parity disagrees on
  (66/155) 32^n - 24 8^n + 256 4^n - (5376/5) 2^n + 40448/31 of the 32^n basis tuples for n >= 1, so on 66/155 = 0.4258 of them in the limit.
- **The number of depth-parity classes** for k factors is 1, 1, 2, 5, 10, 21, 42, 85, 170, 341 for k = 1 to 10, against the Catalan numbers 1, 1, 2, 5, 14, 42, 132, 429, 1430, 4862 of all bracketings. For k >= 2 this is term k - 1 of the sequence A000975 that Huang, Mickey and
  Xu (arXiv 1710.05651, Theorem 9) prove to count the distinct bracketings of the operation -a - b, where the parity of its leaf depth determines the sign of a factor. B. Csákány and T. Waldhauser (Multiple-Valued Logic 5, 2000; arXiv 1102.2124, section 5.3) had the count and the criterion before; E. Lehtonen and J. Huang (arXiv 2202.11826, section 7.2) extend it to depths mod k. The classes describe the change of the sign and not the number of distinct products.

## Why the four frozen pairs disagree equally often

**Replace the factors by products of factors: this carries each frozen pair of five factors to each of the others.** Write the sum of the indices x_i over a subset as a 5-bit mask, so 1, 2, 4, 8, 16 are x_1 to x_5. Put the indices with masks (1, 6, 4, 12, 16) in place of x_1 to x_5, that is x_1, x_2 + x_3, x_3, x_3 + x_4, x_5.
The disagreements of the pair x1 (x2 ((x3 x4) x5)), ((x1 (x2 x3)) x4) x5 become those of x1 ((x2 x3)(x4 x5)), ((x1 x2)(x3 x4)) x5. The masks (1, 7, 4, 12, 16) and (1, 6, 4, 28, 16) give the other two pairs.

*Proof.* The change of the relative sign under one doubling depends only on which sums of the indices vanish and on the new column of bits. The script compares this change for the two pairs at each of the 374 subspaces of vanishing sums and each of the 32 columns, and the substitution matches them all (`same_flips`). Both relative signs are +1 at
n = 0. By induction on n the substitution, a bijection of the 5-tuples of indices, maps the tuples on which the first pair disagrees onto those on which the second does. ∎

A relabeling is not enough. Regard a bracketing as an unrooted tree with six ends, the five factors and the product; reversal, a permutation of the factors and re-rooting permute the ends. Under all 720 permutations the four pairs form two orbits: three pairs of caterpillar trees, and the pair above of two trees with three cherries.

**The value 66/155.** A sequence of random columns cuts the space of vanishing sums down one dimension at a time. Any two indices generate an associative algebra, so the relative sign is +1 up to rank 2, and each of the 155 subspaces at which the rank becomes 3 is equally likely. The limit is the mean over these 155 subspaces of the probability to end in disagreement.

**The same value holds for every frozen pair of six factors, and a second one appears at seven.** `identity_census.py` computes the limit of every pair of different bracketings with equal leaf depths mod 2:

| factors | frozen pairs | limit fraction of disagreement |
|---|---|---|
| 5 | 4 | 66/155 |
| 6 | 28 | 66/155 |
| 7 | 176 | 66/155 for 144 pairs, 13017/27559 for 32 pairs (27559 = 7 · 31 · 127) |

The limits are exact. The recursion over the subspaces runs modulo three primes whose product exceeds 2^92. Its denominators divide the product over the ranks r = 1 to k of 2^k (2^r - 1), below 2^76 for k = 7, so two different fractions of the table cannot agree modulo all three.

## Which laws fail, and how often

**A law with one word on each side fails on half of all basis tuples in the limit, unless the total leaf depth of every variable agrees mod 2 on the two sides.** The depth law holds with repeated factors as long as every node multiplies two different nonzero sums of variables: a variable collects the depths of all its leaves. If the totals agree the
relative sign freezes, as for the flexible law, which never fails on basis elements. So the limit does not rank the Moufang and Bol laws by strength.

With D = 2^n, for every n >= 1:

| law | failing tuples of basis elements | limit |
|---|---|---|
| flexible | 0 | 0 |
| associative | (D - 2)(D - 4)(D + 6)/2 of D^3 | 1/2 |
| left, right and middle Moufang, left and right Bol, Malcev, linearized left alternative | (D - 2)(D - 4)(D - 8)/2 of D^3 | 1/2 |
| linearized left, right and middle Moufang, linearized left Bol | (5/8) D^4 - (25/4) D^3 + 100 D - 160 of D^4 | 5/8 |
| linearized Malcev | (77/120) D^4 - (25/4) D^3 - (7/3) D^2 + 112 D - 2624/15 of D^4 | 77/120 |

- **Malcev reduces to one word on each side.** In J(x, y, [x, z]) = [J(x, y, z), x] with commutator brackets, at independent indices, (y(xz))x equals ((zx)y)x and ((xz)x)y equals ((yz)x)x. They cancel, and the defect is 8 |(xy)(xz) - ((xy)z)x|, which is 0 or 16.
- **Equal counts are not equal sets.** The middle Moufang law and the left Moufang law fail on 10,080 triples each at D = 32 and share 5,040 of them.
- **A law that is not linear in each variable can hold on the basis and fail in the algebra.** The left alternative law holds on all basis elements at every level, and its linearized form fails from D = 16 on. The linearized rows decide a law for the algebra over a field of characteristic other than 2; a row with a repeated variable counts basis tuples only.
- A multilinear identity of degree at most 5 holds in every Cayley-Dickson algebra exactly when it holds in the sedenions (M. Bremner and I. Hentzel, Communications in Algebra 29, 2001, 3523-3534, abstract). The table adds how often each of these laws fails on basis elements at each level.
- The associative row is the known count of the [associator defect census](../../notes/topics/cd_associator_defect_census.md).

The counts come from the finite matrix described below, whose argument covers these laws. The direct counts at D = 8, 16 and 32 agree for every absolute defect. The one-word rows, the reduction of the Malcev law and the common count of the first eight laws were written down before the first run (2026-12-31T23:32Z, file not retained here); that the four pairs form one orbit under relabeling was
predicted with them and is false. The common limit at six factors and the values at seven were found by the run.

## The Jordan triple defect at every level

Let {x, y, z} = ((x y*) z + (z y*) x) / 2. The defect is {a, b, {x, y, z}} - {{a, b, x}, y, z} + {x, {b, a, y}, z} - {x, y, {a, b, z}}, which vanishes on a Jordan triple system. gororoba-math proves in Lean that it vanishes on A_n
exactly for n <= 3 (`Tower.jordanTripleOn_univ_iff`, `lean/GororobaMath/CayleyDickson/JordanTripleIdentity.lean` at commit `950cb12f2`).

On basis elements with indices x, y, z that are linearly independent over F_2, (x y*) z and (z y*) x equal -(x y) z and -x (y z): y* = -y, and moving z past y and then y z past x changes the sign twice. So **{x, y, z} is nonzero exactly when the triple associates.** The defect is an integer
multiple of one basis element, a sum of 16 signs divided by 4.

**Statement.** For every n >= 1 the number of 5-tuples of basis elements with a nonzero defect is

    (15953/29760) 32^n - (989/96) 16^n + (2081/24) 8^n - (1309/3) 4^n + (17408/15) 2^n - 104320/93.

| n | dimension | tuples with a nonzero defect | fraction | largest absolute defect |
|---|---|---|---|---|
| 3 | 8 | 0 | 0 | 0 |
| 4 | 16 | 147,840 | 0.1410 | 3 |
| 5 | 32 | 9,614,976 | 0.2865 | 3 |
| 6 | 64 | 423,760,512 | 0.3947 | 4 |
| limit | | | 15953/29760 = 0.5361 | 4 |

The absolute value 4 first occurs at dimension 64, on 10,752 tuples. `DEFECT_LAW` in the script holds the law of each absolute value. The bound 4 is immediate from 16 signs.

*Proof, with a finite computation.* Read the five indices from the lowest bit up. The state is the set of F_2-combinations of the indices that vanish so far, one of 374 subspaces, with the 16 sign bits. A new column of bits changes the
16 bits by a constant that depends on the subspace and the column alone, so the counts are the powers of a finite matrix. A column either enlarges the span of the indices or keeps the subspace, and the columns that keep it act as
commuting translations of the sign bits, which is a diagonalizable action, and no step leads from one subspace to another of the same rank. The absolute defect does not change when all 16 signs
flip, and every column respects this flip, so only characters of even weight enter. For a kept column v the change at a node with factors p and q is p(v) q(v) plus a linear term, for dependent factors too, and the quadratic terms of a word add
to the same sum over pairs of factors for each word. They cancel in an even character, which is therefore linear in v: its sum over the 2^r kept columns is 2^r or 0. The script confirms this for all 374 subspaces. So the counts obey a
linear recurrence with the roots 32, 16, 8, 4, 2 and 1, each simple, after at most as many terms as there are ranks at which 0 occurs. At rank 0 the one kept column is 0 and its sum is 1, so these are at most 5 ranks. The closed form agrees at n = 1 to 12, so it holds for every n >= 1. ∎

On odd characters the sums -8, -4 and -2 occur and roots repeat; they do not reach these counts. The subspaces play the part that the lifting lemma of the [associator defect census](../../notes/topics/cd_associator_defect_census.md) gives them for three
factors. **The argument covers every equation between fixed linear combinations of bracketed products of k basis elements, with or without conjugation, in which each factor occurs equally often mod 2 in every word:** the number of basis tuples
that violate it is a combination of 1, 2^n, ..., (2^k)^n for all n >= k. All words of a tuple then have one index, so the equation is one relation between their signs. In a word the quadratic term of a pair of occurrences of factors i and j is
b_i b_j, and b_i for i = j, so the quadratic part depends on the occurrences mod 2 alone and cancels in an even character. A kept column leaves the set of vanishing indices as it is, so a conjugation adds nothing. The roots 0 occur at no more than the k
ranks above 0. The script computes the case of five factors alone. The frozen pairs above are a second case.

## Evidence

| Statement | Check |
|---|---|
| Depth law | every bracketing and every generic tuple: 3 factors at n = 3 and 4, 4 and 5 factors at n = 3, all new bits (4,236,288 cases, no failure). The tuples run over every order of the factors |
| Defect law | direct count from the sign table at n = 3, 4, 5 (`--check`) and n = 6 (`--level-six`, 1,073,741,824 tuples), every absolute value |
| Frozen pairs | the finite matrix for each of the four pairs, n = 1 to 12, and a direct count at n = 3 and 4 |
| Prediction | the counts for n = 5 and 6 were computed from the finite matrix and written to a file at 2026-12-26T22:18:38Z; a direct count in C ran at 22:19:24Z and gave the same histogram. Both ran before this record and neither file is retained here. The values at n = 4 and a sample at n = 5 were known before |
| Controls | the law without its depth term fails; a changed step changes the census (`--self-test`) |

The number of non-associating ordered basis triples, (D - 2)(D - 4)(D + 6)/2 for D = 2^n, is known (Theorem 1 of the [associator defect census](../../notes/topics/cd_associator_defect_census.md)); the script recomputes it for n = 1 to 7 as a check.

**Novelty.** Four web searches on 2026-12-26 found no statement of the depth law or of a defect census for Cayley-Dickson algebras. The twist trees of Bales (arXiv 1602.02843) and the sign formula of Ren and Zhao (arXiv 2205.07986) describe
the product of two basis elements, from which the law follows in a few lines. Absence from those searches is no proof of novelty.

## Open

- Which limit fractions occur for frozen pairs of k factors, and what in the two trees decides between 66/155 and 13017/27559 at k = 7.
- A Lean proof of the depth law.

## Replay

`"$PYTHON" -B -W error docs/evidence/cd-bracketing-depth/bracketing_depth.py --check` takes about 15 s, `--self-test` 2 s and `--level-six` 65 to 95 s on 12 threads.
`identity_census.py` beside it takes about 4 s for `--check`, 1 s for `--self-test` and 15 s for `--seven`, on six workers.
