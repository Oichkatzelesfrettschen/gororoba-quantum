# Addendum 2: a block closure, the symmetry group, and so(8) on one cross-block cycle at n = 5

Written 2026-12-26 UTC, before any producer of this record. Each finding carries its evidence class.

## Method: the algebra lives on the cosets of the span of its masks (derivation, checked)

Every defect operator S_ij is the bit flip X^(i xor j) times a diagonal, so every nested commutator of a gadget's
generators is a bit flip by an element of V, the GF(2) span of the gadget's edge masks, times a diagonal. Each such
operator maps the coset u + V into itself, so the algebra acts block-diagonally on the 2^n / |V| cosets, each block of
size |V| <= 2^(edges). Cosets whose generator blocks agree entry for entry carry the same restriction, and only one is
kept. The closure then multiplies |V| x |V| integer blocks modulo two primes, 1000003 and 999983, and the two dimensions
must agree. Check: on all 875 gadgets at n = 4 the block closure reproduces the size-2 record (210 of dimension 3, 497 of
6, 168 of 14), and on 180 sampled gadgets at n = 4 to 6 it equals the exact Fraction closure of the size-2 producer with
no mismatch. It takes 0.012 s per gadget at n = 5 and 0.021 s at n = 6, against 0.044 s and 0.112 s for the Fraction
closure.

## Symmetry (exact computation; matches published orders)

The signed permutations of units that preserve the sign table number 24, 1344, 2688 and 5376 at n = 2 to 5, the orders of
Kirshtein (arXiv:1102.5151, Theorem 41: each doubling past the octonions multiplies the group by Z/2). From n = 4 on they
permute units through only 168 maps, PSL(2, 7) on the octonion units; the added factors flip signs. Exploratory: the
Walsh-colored defect graph has the one translation u -> u xor 2^(n-1) at n = 5 and 6, and translations change gadget
algebra dimensions in 8 of 53 and 25 of 67 tested cases at n = 5 and 6. A symmetry reduction by the algebra
automorphisms divides the work by 168, not by the 10^4 the n = 10 scope needs.

## Exhaustive at n = 4 and 5 (block closure, exact modulo two primes)

- n = 4: {"3":210,"6":497,"14":168} over 875 gadgets, the size-2 record.
- n = 5: 9261 gadgets, dimensions {"2":210,"3":924,"4":504,"5":504,"6":1974,"7":84,"8":252,"9":378,"12":1491,"14":504,"15":84,"16":168,"17":126,"20":546,"34":672,"37":336,"49":504}. No gadget exceeds 6 units (C2 holds at n = 4 to 6).

## so(8) on one coset block (exact modulo two primes, with a classification argument)

The 4-cycle on units 1, 23, 5, 24 at n = 5 (edges 1-23, 1-24, 23-5, 5-24) has |V| = 8 and four coset blocks. On blocks
1 and 3 its algebra has dimension 28, equals its derived algebra, and has centralizer-probe rank at most 4; on blocks 0
and 2 it has dimension 21, perfect, rank at most 3. The algebra is compact, as i S_e is anti-Hermitian. Among compact
semisimple algebras of dimension 28 and rank at most 4 only so(8) and g2 + g2 occur, and a float commutant computation
finds blocks 1 and 3 irreducible (commutant dimension 1); g2 + g2 has no faithful irreducible representation of
dimension 8, so the image there is so(8) in its vector representation. The 21-dimensional image acts on 7 + 1, which
excludes sp(3), so it is so(7). The gadget's algebra is so(7) + so(8), 21 + 28 = 49. A float decomposition of one
representative per class at n = 5 reads the other large dimensions the same way: 37 = 21 + 15 + 1, 34 = 21 + 10 + 3.

Against the criterion of the size-2 record (so(2^n_log) on a logical register), this gadget reaches n_log = 3 on an
8-dimensional invariant subspace, which no Walsh-size-2 gadget reaches. It is not yet a reduction: the four
obstructions of the size-2 record stand, and a register encoding and the DQC1 input map are open.

## Next

Run n = 6 exhaustively (running), the irreducible decomposition of every class at n = 5 and 6 in exact arithmetic, n = 7
on the workstation, and the count of so(8) blocks per level, which tests whether the so(8) case persists.
