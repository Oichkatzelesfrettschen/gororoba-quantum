# Leaf depth and the sign of a bracketed product of basis elements

Take basis elements e_x1, ..., e_xk of the Cayley-Dickson algebra A_n of dimension 2^n and a bracketing of their product in any order. The product is a sign times e_(x1 + ... + xk), with addition over F_2.
**Once the indices are generic, one more doubling changes that sign by a rule that reads only how deep each factor sits in the bracketing.** Two consequences follow: the sign between two bracketings changes linearly in the new
bits, and the number of basis tuples on which the Jordan triple identity fails has a closed form at every level. [`bracketing_depth.py`](bracketing_depth.py) checks each statement in integers against `cd_core.cd_sign`.

## The depth law

A bracketing is a binary tree with the factors at its leaves. Call a tuple of n-bit indices generic for the tree when every node multiplies two factors whose indices are nonzero and distinct. Append one new top bit b_i to each x_i.

**Theorem.** For a generic tuple the sign of the product changes by (-1)^(e_2(b) + sum_i depth(i) b_i), where e_2(b) = sum_(i < j) b_i b_j and depth(i) is the depth of leaf i.

*Proof.* Let phi(p, q) be the phase bit of e_p e_q, with p and q the low n bits. The doubling rule (statement (R) of [the phase note](../../notes/cd_phase_degree.md)) with top bits beta beside p and gamma beside q reads
phi' = phi(p, q), or phi(q, p) if gamma = 1, plus beta (1 + gamma) for a low part q != 0. Distinct nonzero indices anticommute, so phi(q, p) = phi(p, q) + 1, and the change is beta + gamma + beta gamma. The tuple stays generic. Sum over the nodes of the tree. The linear parts count
b_i once for every ancestor of leaf i, which is its depth. The products beta gamma at a node collect the pairs b_i b_j that the node separates, and every pair is separated at exactly one node, so they add to e_2(b). ∎

e_2 depends neither on the bracketing nor on the order of the factors, so it cancels between two products of the same factors:

- **The sign between two bracketings changes linearly** in the new bits, with coefficient depth(i) - depth'(i) mod 2 at factor i. For (x y) z against x (y z) the depths are (2, 2, 1) and (1, 2, 2): the associator sign flips
  exactly when the new bits of x and z differ. This case of three factors is the stable form of the
  [associator defect census](../../notes/topics/cd_associator_defect_census.md), proved there before; the law extends it to every bracketing.
- **Equal depth parity freezes the relative sign** at the level where the tuple becomes generic. It does not make the products equal. The first cases have five factors, where 14 bracketings fall into 10 classes; one pair is
  x1 (x2 ((x3 x4) x5)) and ((x1 (x2 x3)) x4) x5. The four pairs with equal parity disagree on 1,344 of the 5,712 tuples generic for both trees at n = 3, 165,312 of 467,040 at n = 4 and 8,965,824 of 22,736,640 at n = 5, the same count for each pair
  (exploratory count, outside the script).
- **The number of depth-parity classes** for k factors is 1, 1, 2, 5, 10, 21, 42, 85, 170, 341 for k = 1 to 10, against the Catalan numbers 1, 1, 2, 5, 14, 42, 132 of all bracketings. This is the sequence A000975 that Huang, Mickey and
  Xu (arXiv 1710.05651) find for the bracketings of the operation -a - b, by the same depths mod 2: each application there multiplies a leaf by -1. The classes describe the change of the sign and not the number of distinct products.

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
commuting translations of the sign bits, which is a diagonalizable action. No step leads from one subspace to another of the same rank, so an eigenvalue counts once for each rank at which it occurs, and the eigenvalue 0, which occurs at
three ranks, delays the recurrence by at most three terms. The script computes their character sums: each is 32, 16, 8, 4, 2, 1, 0, -2, -4 or -8, and the counts obey a linear recurrence of order 15 after
at most 3 terms. The closed form obeys the same recurrence, and the two agree at n = 1 to 24, so they agree for every n >= 1. ∎

The negative eigenvalues and the terms n 4^n and n 8^n that the repeated eigenvalues allow all have coefficient 0; the proof verifies this and gives no reason for it. This count does not rest on the depth law; dependent tuples need the
subspaces, as the lifting lemma of the [associator defect census](../../notes/topics/cd_associator_defect_census.md) does for three factors. **The same argument gives every multilinear identity with fixed rational coefficients a count that
obeys a linear recurrence with constant coefficients** (an inference; no second identity is computed here).

## Evidence

| Statement | Check |
|---|---|
| Depth law | every bracketing and every generic tuple: 3 factors at n = 3 and 4, 4 and 5 factors at n = 3, all new bits (4,236,288 cases, no failure). Random runs with permuted factors, 2 to 7 of them, n = 3 to 8: 18,108 cases, no failure (exploratory) |
| Defect law | direct count from the sign table at n = 3, 4, 5 (`--check`) and n = 6 (`--level-six`, 1,073,741,824 tuples), every absolute value |
| Prediction | the counts for n = 5 and 6 were computed from the finite matrix and written to a file at 2026-12-26T22:18:38Z; a direct count in C ran at 22:19:24Z and gave the same histogram. The values at n = 4 and a sample at n = 5 were known before |
| Controls | the law without its depth term fails; a changed step changes the census (`--self-test`) |

The number of non-associating ordered basis triples, (D - 2)(D - 4)(D + 6)/2 for D = 2^n, is known ([reading notes](../../notes/papers/0907.2047.md)); the script recomputes it for n = 1 to 7 as a check.

**Novelty.** Four web searches on 2026-12-26 found no statement of the depth law or of a defect census for Cayley-Dickson algebras. The twist trees of Bales (arXiv 1602.02843) and the sign formula of Ren and Zhao (arXiv 2205.07986) describe
the product of two basis elements, from which the law follows in a few lines. Absence from those searches is no proof of novelty.

## Open

- Why the four frozen pairs of five factors disagree equally often, and whether the disagreement has a limit.
- Why the negative and the repeated eigenvalues drop out of the defect counts.
- A Lean proof of the depth law.
- The census of other identities: the Moufang, Bol and Malcev identities, by the same finite matrix.

## Replay

`"$PYTHON" -B -W error docs/evidence/cd-bracketing-depth/bracketing_depth.py --check` takes about 20 s, `--self-test` 3 s, and `--level-six` 95 s on 12 threads.
