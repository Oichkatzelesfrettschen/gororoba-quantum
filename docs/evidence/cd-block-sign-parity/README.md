# Sign parity of Cayley-Dickson blocks

Left multiplication by an element supported on a flat o + H, for a subgroup H of (Z/2)^n of rank k, splits into
2^k x 2^k blocks, one for each coset c + H. For k >= 2 the signs of every such block multiply to +1, at every n. For
four-term operands (k = 2) this excludes three of the twelve classes of 4 x 4 sign matrices for ever, and the nine others
all occur from A_5 on. A_6, A_7 and every later algebra therefore bring no new four-term block, without a census.

[`result.json`](result.json) is the output of `sign_parity.py --out`; `--check` recomputes it.

## The twist in closed form

Write cd_sign(2^n, a, b) = (-1)^f(a, b) for basis indices a, b in (Z/2)^n. Let a_i be bit i, a|i the bits of a below i, d(u) = 1 for
u != 0 and d(0) = 0. Then

    f(a, b) = sum over i of  b_i d(a|i) d(b|i) d(a|i + b|i)  +  a_i d(b|i)  +  a_i b_i      (mod 2).

Proof. One doubling multiplies (a, x)(b, y) for new bits x, y by the rule of `cd_core`: the sign is s(a, b) for x = y = 0,
s(b, a) for (0, 1), s(a, b) with the conjugation sign of b for (1, 0), and minus s(b, a) with that sign for (1, 1). Two
distinct nonzero units anticommute and every other pair commutes, so exchanging a and b adds d(a) d(b) d(a + b). The four
cases read y d(a) d(b) d(a + b) + x d(b) + x y. Induct on n. The record compares the formula with `cd_sign` on every pair
through A_8.

## The algebraic degree

**Theorem.** For n >= 2 the exponent f, as a Boolean function of the 2n bits of a and b, has algebraic degree n.

Proof. Modulo 2, d(u) = 1 + [u = 0], and d(a|i) d(b|i) d(a|i + b|i) = 1 + [a|i = 0] + [b|i = 0] + [a|i = b|i]: the three
indicators exclude each other unless all three hold, and then both sides are 0. At i = 0 the empty strings are equal to 0, so all three hold. Each indicator is a product of i affine
forms, so the terms of bit i have degree at most i + 1 for i >= 1 and at most 2 for i = 0, and f has degree at most n. The monomial
a_(n-1) b_0 b_1 ... b_(n-2) has coefficient 1 in a_(n-1) d(b|(n-1)). For n >= 2 no other term holds it: the terms of a lower bit
lack a_(n-1), and the two other terms of bit n - 1 carry b_(n-1). QED

So f sums to 0 over every flat of dimension above n in (Z/2)^(2n). The
[test](../../../tests/scripts/test_cd_sign_degree_and_group.py) reads the degree and the coefficient at n = 2 to 6. A search of
OpenAlex on 2026-12-26 for Cayley-Dickson with algebraic degree, algebraic normal form, Boolean function or Reed-Muller returned five
works, all Zenodo preprints read by title alone, and none states the degree in its title; no priority is claimed.

## The parity law

**Theorem.** Let H be a subgroup of (Z/2)^n of rank k >= 2. For every o and c the sum of f over (o + H) x (c + H) is even.

Proof. Take one i and sum its three terms over a in o + H, b in c + H.

1. a_i b_i: the sum factors into the sum of a_i and the sum of b_i. On a coset of H a bit takes the value 1 on 0, 2^(k-1)
   or 2^k elements, an even number since k >= 2, so each factor is even.
2. a_i d(b|i): the sum of a_i factors out and is even.
3. b_i d(a|i) d(b|i) d(a|i + b|i): fix b with b_i = 1. For b|i = 0 the term vanishes. For b|i != 0 it counts the a with a|i different
   from 0 and from b|i. Let K be the kernel of u -> u|i on H.
   - If K is nontrivial, each value of a|i is taken |K| times, so the count is even.
   - If K is trivial, the count is 2^k - N - M(b), where N = 1 when 0 lies in the flat (o + H)|i and M(b) = 1 when b|i does.
     That flat and (c + H)|i are parallel, so M(b) is one value M for every b. The sum is (N + M) m modulo 2, where m counts the
     b with b_i = 1 and b|i != 0. The number of b with b_i = 1 is even. So m is odd only when some b has b|i = 0; then 0 lies in
     (c + H)|i, which gives M = N, and N + M is even. In every case the sum is even. QED

Lean: `lean/GororobaMath/CayleyDickson/SignParity.lean` of gororoba-math at `ac1345cd63773cad6ac9ee7ebe5c894c7d3443b5` (SHA-256
`4a83d2daca6dd6203df33ebc644ba1d43572c21b6da8ece9d03bc848c6eedb6b`) proves the closed form, `boolInd_negSign_eq_sum`, and the law for every
subgroup with at least four elements, `prod_sign_flat` and `prod_block_eq_one`.

Coefficients +-1 leave the law unchanged: the coefficient of each of the 2^k terms enters 2^k entries of a block.

Both hypotheses are used. For k = 1 the functional can take the value 1 once, and 2 x 2 blocks of both parities occur. For two
subgroups H != K the flats are not parallel, and the control finds odd blocks at A_4.

## Consequences

- **Four-term blocks at every level.** Negating or permuting rows and columns keeps the product of the 16 entries. Three of
  the twelve classes have product -1 (Gram spectra {0, 0, 2.708, 13.292}, {0, 1.314, 5.059, 9.627} and {0.536, 4, 4, 7.464}), so
  they never occur. The nine others occur at A_5 (ledger row A5-178), and A_5 sits in A_n on the low indices with its signs, so
  they occur for every n >= 5. The [census through D = 128](../pathion-kernel-map/README.md) had found the same nine; the law
  gives the reason and removes the need for a census at any higher level.
- **A checksum.** One wrong sign in a block of a compiled operator makes the product -1 and moves the block to an excluded class,
  whichever entry it is. Two wrong signs pass.
- **Two equal high bits cancel on a subgroup.** Let W be a subgroup that embeds in the low m bits. For a, b in W the sum a + b lies in W, so
  d(u|i) = d(u) there for i >= m, and bit i adds a term that depends only on its functional on W. Two later bits with one
  functional cancel on W x W. The statement fails on parallel cosets of W, where a + b can vanish in the low bits.

## Reading the parity on hardware

One photon reads it. A coupler that sends the photon into columns 0 and 1 of a block with equal amplitude gives each row r the rate
(1 + B_r0 B_r1) / a^2, for the scale a of the embedded block; the same on columns 2 and 3 gives the other four row products, and the
eight products multiply to the parity. The scale a = 4 fits every sign block, so the reading needs no knowledge of the class. A two-photon
reading of four-sign products takes 12.6 to 14.6 s a setting on Belenos against 6 to 7 s for one photon, and its rate is of order 1 / a^4. No
job is proposed: the [Ascella four-term case](../../design/ascella-pathion-four-term-blocks-case.md) reads signed blocks of this kind, and the two
[associator visibility](../../design/belenos-associator-visibility-case.md) jobs read two-photon counts on Belenos whose allowed output pairs are set by such sign products.

## Scope

- The law concerns operands with coefficients +-1 on one flat, and any coefficients through the sign pattern alone. A nullity of an
  operand with other coefficients is not a function of the class.
- It says nothing about the Rees algebras, fiber cones and real limit sets of the exceptional fibers of A_5; those rows keep their
  own computations.
- Known ingredients: the doubling recursion and the altercommutative rule behind the closed form are Lemma 1 of
  [the sign-rank note](../../notes/left_mult_sign_rank.md), after Albuquerque and Majid; [Ren and Zhao](../../notes/papers/2205.07986.md) give another
  closed form, and [Bales](../../notes/1602.02843.md) periodic structure in the high bits. The sign-rank note proves an even count for whole rows
  and columns, the case H = (Z/2)^n here.
- Known special case: Theorem 7.18 of [Levratti's preprint](../../notes/papers/levratti-2026-sign-parity-zero-divisors.md) states that the three splits
  of a 2-flat F of nonzero units multiply to -1. With the antisymmetry of the twist this is the law for k = 2 and o + H = c + H = F.
- The law for two different cosets and for every rank 2 <= k < n, and the exclusion of the three classes at every n, were found in no file of this
  repository or gororoba-math (search and two readers, 2026-12-22). No literature search beyond the notes above is recorded, so the novelty is a
  repository statement.
