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

## The parity law

**Theorem.** Let H be a subgroup of (Z/2)^n of rank k >= 2. For every o and c the sum of f over (o + H) x (c + H) is even.

Proof. Take one i and sum its three terms over a in o + H, b in c + H.

1. a_i b_i: the sum factors into the sum of a_i and the sum of b_i. A linear functional takes the value 1 on 0 or 2^(k-1)
   elements of H, an even number since k >= 2, so each factor is even.
2. a_i d(b|i): the sum of a_i factors out and is even.
3. b_i d(a|i) d(b|i) d(a|i + b|i): fix b with b_i = 1. For b|i = 0 the term vanishes. For b|i != 0 it counts the a with a|i different
   from 0 and from b|i. Let K be the kernel of u -> u|i on H.
   - If K is nontrivial, each value of a|i is taken |K| times, so the count is even.
   - If K is trivial, the count is 2^k - N - M(b), where N = 1 when 0 lies in the flat (o + H)|i and M(b) = 1 when b|i does.
     That flat and (c + H)|i are parallel, so M(b) is one value M for every b. The sum is (N + M) m modulo 2, where m counts the
     b with b_i = 1 and b|i != 0. The number of b with b_i = 1 is even. So m is odd only when some b has b|i = 0; then 0 lies in
     (c + H)|i, which gives M = N, and N + M is even. In every case the sum is even. QED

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
- **Order of the high bits.** Each term of f reads its own bit and d of the bits below. Once a subgroup W embeds in the low m
  bits, d(a|i) = d(a) on W for i >= m, so each later bit adds a term that depends only on its functional on W, and two later bits
  with one functional cancel. The sign tables on W therefore take finitely many values over all n.

## Scope

- The law concerns operands with coefficients +-1 on one flat, and any coefficients through the sign pattern alone. A nullity of an
  operand with other coefficients is not a function of the class.
- It says nothing about the Rees algebras, fiber cones and real limit sets of the exceptional fibers of A_5; those rows keep their
  own computations.
- Novelty is bounded by a search of this repository and gororoba-math for the statement (none found, 2026-12-22). The
  [degree note](../../notes/cd_phase_degree.md) gives the algebraic degree of a sign row, a different fact. No literature search
  for the parity statement is recorded.
