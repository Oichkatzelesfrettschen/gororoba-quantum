# The sign of a product of basis elements as a finite automaton

Write e_p e_q = s(p, q) e_(p xor q) for basis elements of the Cayley-Dickson algebras, with the signs of [`cd_core.py`](../../../gororoba_quantum/cd_core.py). The lower level sits inside the higher one, so s is one function on all pairs of nonnegative integers.
**Six states read the sign from the binary digits of p and q, lowest digit first.** Every statement in this sign, digitwise addition mod 2, addition and order that uses only "for all", "there is" and logical connectives is therefore decided by an algorithm at every level at once (V. Bruyère, G. Hansel, C. Michaux and R. Villemaire, *Logic and p-recognizable sets of integers*, Bulletin of the Belgian Mathematical Society 1, 1994;
the free program [Walnut](https://github.com/Walnut-Theorem-Prover/Walnut) implements it). Two statements about zero products follow, one of them a count that was only a fitted formula before.

## The automaton

[`CD.txt`](CD.txt) holds the table in the format of Walnut. The states are: both numbers 0 so far; only p nonzero; only q nonzero; p = q; and p, q nonzero and different with sign +1 or -1. In the last two states every digit pair but (0, 0) changes the sign. In the others the doubling rule gives the first sign.

*Proof.* The doubling rule changes the sign by an amount that depends on the new top digits and on which of p, q and p xor q vanish. The script builds the states this rule reaches and matches them one to one with the table (`match`).

A twist tree that reads the digits of p and q in pairs is in J. W. Bales, arXiv 1602.02843, in the basis order whose newest generator has the lowest digit. He does not call it an automaton. Four of the eight doubling products in his Table 1, as printed, do not give the octonions ([note](../../notes/1602.02843.md)); the product used here is not one of them.

## When two lines of two planes multiply to zero

Let h be a power of 2 and 0 <= a, b, c, d < h.

**Statement 1.** For some signs s, t the product (e_a + s e_(h+b))(e_c + t e_(h+d)) is 0 exactly when a xor b = c xor d and the basis elements e_a, e_c, e_b do not associate.

*Proof.* The four terms cancel in pairs only if a xor b = c xor d, and then signs exist exactly when s(a, c) s(h+b, h+d) = s(a, h+d) s(h+b, c). Compare this equation with the associator of e_a, e_c, e_b while the digits of a, b and c are read from the lowest up. The finite state is the set of vanishing sums of a, b and c with three
signs. The script visits all 23 states that occur and finds agreement in each (`zero_product_states`). ∎

Written proofs of this statement and of its consequences are in the [archive note](../../notes/topics/chatgpt-archive-verified-results.md). Walnut decides the same statement as true (`q_assoc_acb` in [`statements.txt`](statements.txt)).

## The number of triangles of the zero-product graph

The vertices are the planes (e_a, e_(h+b)) with 0 < a, b < h and a different from b; two planes are joined when a line of the one and a line of the other have product 0. This is the graph of the [box-kite record](../cd-box-kite-strut-counts/README.md), over all strut constants a xor b.

**Statement 2.** For every h = 2^k >= 2 the graph has

    T(h) = (h - 2)(h - 4)(3 h^2 + 18 h - 196) / 60

triangles: 56, 2,408, 48,328 and 821,128 for h = 8, 16, 32 and 64.

*Proof.* By statement 1 an ordered triangle is a strut constant s and three numbers a, b, c such that e_p, e_q and e_(p xor s) do not associate for (p, q) = (a, b), (b, c) and (a, c). A triple that does not associate has independent indices, so the three planes are then distinct vertices. This is a condition on three relative signs in four indices.
Each of them compares two words with the same factors, so its quadratic part cancels in a column that keeps the vanishing sums, and so does that of every product of the three. The argument of the [bracketing record](../cd-bracketing-depth/README.md) then applies to each of the eight characters of the three signs: the sum over the 2^r kept columns is 2^r or 0, which `simple_roots` confirms at all 67 subspaces. So the number of solutions below 2^k is a combination
of 16^k, 8^k, 4^k, 2^k and 1 for k >= 4. Five exact counts give the coefficients, and the formula holds at k = 1, 2 and 3 as well (`triangle_counts`). ∎

The formula was first fitted to the counts at h = 8 to 128 and had met the counts at 256 and 512 before this proof.

**A second derivation.** Walnut turns the condition into a matrix product of order 517 that counts the solutions below n. At n = 2^k the counts obey a recurrence of that order, so agreement with the formula at 522 consecutive levels proves it. The same run gives, at every level, the number of triples that do not associate, (h - 2)(h - 4)(h + 6)/2, of triples that violate the left
Moufang law, (h - 2)(h - 4)(h - 8)/2, and of ordered edges, (h - 2)(h - 4)(h + 6)/2. `--walnut DIR` makes the comparison.

## What this method does not reach

The rank of a multiplication matrix, a determinant and a sum over an unbounded number of terms are not statements of this form. The nullity laws of two-term elements and the determinants of three-term elements stay with their own proofs.

## Evidence

| Statement | Check |
|---|---|
| Automaton | the reachable states of the doubling rule, for every level; all 16,384 pairs of 7-digit numbers against `cd_core.cd_sign` |
| Statement 1 | 23 states, for every level; explicit products of all sign choices at h = 2, 4 and 8; Walnut |
| Statement 2 | exact counts at k = 1 to 10 with the bound on the order; the triangles of the graph itself, from the sign table, at h = 4, 8 and 16 (h = 2 has no vertex); Walnut matrices at k = 1 to 522 |
| Controls in Walnut | true: squares, anticommutation, the flexible law, associativity below 4, the Moufang law below 8. False, and reported false: associativity, associativity below 8, the Moufang law, a zero product for every admissible quadruple |
| Controls here | a changed transition, a changed output and a triple that always associates are each found (`--self-test`) |

Walnut 8.0-alpha at commit `7ed0434e2496ffca2dea15e4c437bbea2089aa0d`, OpenJDK 27.0.1.1, 2026-12-31. Its answer rests on that program, not on a proof kernel. The 1 MB matrix file of the triangles is not retained; its sha256 is `48c6169398f70383eed9f3c9d77f6eaa186ee551ce17e20d1755bcb3bc67d62c`.

## Replay

`"$PYTHON" -B -W error docs/evidence/cd-sign-automaton/sign_automaton.py --check` and `--self-test` take under 1 s each. For Walnut, copy `CD.txt` to `Word Automata Library/`, `xor.txt` to `Automata Library/` and `statements.txt` to `Command Files/`, and enter `load statements.txt;`.
