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

gororoba-math proves the theorem in Lean, for bracketings with repeated factors too: `Tower.bracketSign_cons` in `lean/GororobaMath/CayleyDickson/BracketingDepth.lean`, sha256 `7f68ddfaebcdf36e5afab106f050be6c45cb397f9986924098cccad75e8b8482` at commit `5d0d1cf76`.
There e_2(b) is the parity of `w.choose 2`, with w the number of leaves whose new bit is 1, and `Tower.bracketSign_xor_cons` is the relative sign of two bracketings of the same factors.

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
  Xu (arXiv 1710.05651, Theorem 9) prove to count the distinct bracketings of the operation -a - b, where the parity of its leaf depth determines the sign of a factor. B. Csákány and T. Waldhauser (Multiple-Valued Logic 5, 2000; arXiv 1102.2124) had the count floor(2^n/3) before, in section 5.3, with a criterion on the pattern of signs, and the sum over the leaf depths for p x + p y in section 6.4; J. Huang and E. Lehtonen (arXiv 2202.11826, section 7.2) treat depths mod k. The classes describe the change of the sign and not the number of distinct products.

## Why the four frozen pairs disagree equally often

**Replace the factors by products of factors: this carries each frozen pair of five factors to each of the others.** Write the sum of the indices x_i over a subset as a 5-bit mask, so 1, 2, 4, 8, 16 are x_1 to x_5. Put the indices with masks (1, 6, 4, 12, 16) in place of x_1 to x_5, that is x_1, x_2 + x_3, x_3, x_3 + x_4, x_5.
The disagreements of the pair x1 (x2 ((x3 x4) x5)), ((x1 (x2 x3)) x4) x5 become those of x1 ((x2 x3)(x4 x5)), ((x1 x2)(x3 x4)) x5. The masks (1, 7, 4, 12, 16) and (1, 6, 4, 28, 16) give the other two pairs.

*Proof.* The change of the relative sign under one doubling depends only on which sums of the indices vanish and on the new column of bits. The script compares this change for the two pairs at each of the 374 subspaces of vanishing sums and each of the 32 columns, and the substitution matches them all (`same_flips`). Both relative signs are +1 at
n = 0. By induction on n the substitution, a bijection of the 5-tuples of indices, maps the tuples on which the first pair disagrees onto those on which the second does. ∎

A relabeling is not enough. Regard a bracketing as an unrooted tree with six ends, the five factors and the product; reversal, a permutation of the factors and re-rooting permute the ends. Under all 720 permutations the four pairs form two orbits: three pairs of caterpillar trees, and the pair above of two trees with three cherries.

**The value 66/155.** A sequence of random columns cuts the space of vanishing sums down one dimension at a time. Any two indices generate an associative algebra, so the relative sign is +1 up to rank 2. Each of the 155 subspaces at which the rank becomes 3 is equally likely, and the step to it gives the relative sign a value that depends on the subspace alone, -1 for some of them. The limit is the mean, over these 155 subspaces, of the probability to end in disagreement after starting there with that sign.

**A frozen pair whose trees share a part is a smaller frozen pair.** If both bracketings contain the same product of some factors, its sign cancels, and its index is uniform and independent of the other factors, so one factor can stand for it. If both multiply the same outer factor last, on the same side, that sign cancels too.
So a pair of k factors that collapses in this way to one of j factors disagrees on exactly D^(k - j) times as many tuples, at every dimension D. The pairs of different bracketings with equal leaf depths mod 2 collapse as follows (`core`):

| factors | frozen pairs | collapse to 5 factors | collapse to 7 factors | do not collapse | limit fraction of disagreement |
|---|---|---|---|---|---|
| 5 | 4 | | | 4 | 66/155 |
| 6 | 28 | 28 | | 0 | 66/155 |
| 7 | 176 | 144 | | 32 | 66/155 for the 144, 13017/27559 for the 32 (27559 = 7 · 31 · 127) |
| 8 | 1,083 | 660 | 288 | 135 | 66/155 for the 660, 13017/27559 for the 288, not computed for the 135 |

The limits are exact. The recursion over the subspaces runs modulo three primes whose product exceeds 2^92. At rank r >= 1 the signs of the 2^r kept columns sum to 2^r or 0, as the last proof of this record shows, so it divides by 2^r (2^(k - r) - 1) or 2^k, and by 2^k - 1 at rank 0, so the denominator of a limit divides 2^(k(k - 1) + 1) times the product of 2^r - 1 over r = 1 to k.
This is below 2^70 for k = 7, and a fraction of the table has a denominator below 2^15. A limit that agrees with it modulo all three primes therefore equals it. The script checks the divisors, and counts at D = 8 that each of the 28 pairs of six factors disagrees on 8 times as many tuples as a pair of five.

## Which laws fail, and how often

**Take a law with one word on each side, in which every variable occurs equally often on both sides and every node multiplies two different nonzero sums of variables mod 2. It fails on half of all basis tuples in the limit, unless the total leaf depth of every variable agrees mod 2 on the two sides.**
If the totals agree the relative sign freezes, and its value decides the limit: 0 for the flexible law, whose sign is always +1, 66/155 for the frozen pairs of five factors, and 1 for x y = y x, whose sign is -1 at every generic pair. So the limit 1/2 does not rank the Moufang and Bol laws by strength.

*Proof.* Give every leaf its own bit in the depth law and set the bits of equal variables equal. If variable i occurs c_i times with total leaf depth s_i, the sign changes by the sum of c_i c_j b_i b_j over i < j plus the sum of (s_i + c_i (c_i - 1)/2) b_i. Equal c_i cancel all but the terms s_i b_i. ∎

If the two sides have only the parities of the c_i in common, the criterion compares s_i + c_i (c_i - 1)/2, and the depths alone decide wrongly in both directions. (xy)(zx) = (wy)(zw) has equal depth totals mod 2 and the limit 1/2; x(x(yz)) = w(w(yz)) has different ones and the limit 0. The condition on the nodes is needed: in (xx)y = x(xy), which has the limit 0, a node multiplies x by x.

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
exactly for n <= 3 (`Tower.jordanTripleOn_univ_iff`, `lean/GororobaMath/CayleyDickson/JordanTripleIdentity.lean`, sha256 `7df1eff9a5b525c3b2a77b549321378daabfcd5f66c89c27d1f1148034d57289` at commit `5d0d1cf76`), and over any commutative ring
with the identity as star exactly when n <= 3 or 4 = 0 (`Tower.jordanTripleOn_univ_iff_or`).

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
that violate it is a combination of 1, 2^n, ..., (2^k)^n for all n >= k. All words of a tuple then have one index, so the equation is one relation between their signs. In a word with c_i occurrences of factor i the pairs of occurrences give c_i c_j b_i b_j for i < j, which depends on the c_i mod 2 alone and cancels in an even character, and c_i (c_i - 1)/2 b_i for i = j, which is linear. A kept column leaves the set of vanishing indices as it is, so a conjugation adds nothing. The roots 0 occur at no more than the k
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

- The limits of the 135 frozen pairs of eight factors that do not collapse, and the reason why the 32 such pairs of seven factors have one limit. At k = 8 the denominator bound alone is just below 2^92, so the exact comparison needs a fourth prime.
- A Lean proof of the law for several doublings at once. The present theorem gives one doubling, and `Tower.Generic.cons` carries its hypothesis to the next level.

## Replay

`"$PYTHON" -B -W error docs/evidence/cd-bracketing-depth/bracketing_depth.py --check` takes about 15 s, `--self-test` 2 s and `--level-six` 65 to 95 s on 12 threads.
`identity_census.py` beside it takes about 14 s for `--check`, 1 s for `--self-test` and 15 s for `--seven`, on six workers. The loops that stay serial in `--check` take under 100 ms each (80 ms for the words with repeated variables, 12 ms for the reductions of eight factors). `--check` computes the limit of the 32 pairs of seven factors that do not collapse; `--seven` computes all 176 without using the reduction.
