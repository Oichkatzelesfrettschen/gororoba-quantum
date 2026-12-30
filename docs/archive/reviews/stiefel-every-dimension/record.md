# Review record: Moreno's question on Stiefel elements in every dimension

Tier T3 (over 300 changed lines, `ci/gates.json`). Two passes on 2026-12-23: agy on gemini-4-neon-low ran its own programs in both; the second reader, with file reads alone, was
opencode-go/subq-savant-1.4-free in the first and opencode/nemotron-3.5-lightning-free in the second, where Savant was unavailable.

## First pass, c91be5c0c (the support theorem and five-term elements of A_6 to A_8)

| Reader | Finding | Disposition |
|---|---|---|
| agy 1, Savant 4 | the corollary needs Proposition 5.11 of BCDI where a component vanishes | Fixed in 0d59d67bc |
| agy 2 | step 3 omits C_z z = 0 and the point of rank 14 | Fixed in 0d59d67bc |
| agy 3 | `slice_identity` would accept a zero Pfaffian | Fixed in 0d59d67bc |
| agy 4, Savant 6 | the README lists a settled question as open and omits the replay commands | Fixed in 0d59d67bc |
| Savant 6 | the norm test drops the index 32; the boundary omits that the identity is a slice of A_6 with one implementation; the ranks at A_7 and A_8 have one implementation | Fixed in 0d59d67bc; agy recomputed the ranks with a product of its own |
| agy, question | a five-term element of A_9 has rank 512 | Superseded by Theorem 1 |
| Savant, question | conjecture: e_12 + e_15 + e_s + e_(s+7) + 2 e_(h+2) is invertible in every A_n | Proved in 0d59d67bc (Theorem 1). The family is the reader's |

## Second pass, 0d59d67bc (the theorem for every n)

| Reader | Finding | Disposition |
|---|---|---|
| agy | all six claims hold; the lemma recomputed for n = 6 to 10, the three determinants and the ranks to n = 9, by a recursive product that shares no code with cd_core | Confirmed |
| agy | "statement 4" should read statement 3 | Fixed |
| agy | "the rest of e_p is its low part" is imprecise at the digit of h | Fixed |
| agy, question | two components of {Q = f_n = 0} for every n >= 6 at no cost | Taken into the README |
| agy, question | the uniqueness of the hyperplane z_s = 0 extends to every n once witnesses avoid 2, 12, 15 and s + 7 | Boundary: not computed here |
| Nemotron | restates the claims and finds no gap; it reports no check of its own | None needed |

## Second reader of the second pass, 477350d87 to 224d700f2

Nemotron's report held no check, so the seat went to agy on claude-sonnet-5-5-high (every free opencode row refused). It derived the table and the lemma by hand and recomputed them with a product of its own: the types on every g for n = 6 to 12 and on samples to n = 16, the three
determinants by Bareiss elimination, the ranks to n = 12, and random supports of Theorem 2 at n = 6, 7, 8. It found no counterexample.

| Finding | Disposition |
|---|---|
| 1: the skewness of C_z, C_z z = 0 and the identities for units are stated for every n without proof | Fixed: "Units", with the induction |
| 2: the proof of the lemma leaves out that the final order is the same for odd and even k, and the map from E to the indices of A_6 | Fixed |
| 3: the last sentence of the corollary does not follow from the one before it | Fixed |
| 4: BCDI is read through the repository's note; the case n = 4 rests on a result of Moreno that the claims do not list | Fixed for Moreno; the note stays the source for BCDI, as the boundary says |
| 5: statements for n = 6, 7, 8 that now hold for every n | Fixed where the README drew a conclusion from them |
| 6: the blocks have one implementation, and nothing checks that the family is one element on E | Fixed after the hosted round: the first fix used `cd_multiply_exact`, which builds its products from the same `cd_sign`; the self-test now recomputes the three determinants with `double_product`, a recursion on vectors |
| 7: the two recent works were not opened by the reader | Boundary: the session opened both on 2026-12-23 |
| extensions: every hyperplane z_k = 0 with k != s holds an invertible Stiefel element for every n; f_n = Q^(2^(n-3) - 1) on {1, 2, 3} | Boundary: computed on samples by the reader, not claimed here |
| Advisor: the digit recursion agrees with `cd_sign`; the search needed citing works and zbMATH | Confirmed; the search was extended |

The Advisor, last among the local readers, 2026-12-24, on 95e513959: checked the unit identities, the digit recursion and the rank step by hand and has no finding against the mathematics. Its other points: one zbMATH hit had not been opened (opened: Wilmot, arXiv:2505.11747, now cited; it names three labeled forms of
the second class and does not treat Stiefel elements); the literature section still said that no network was used (fixed); the gates and the self-test of the registry on the pinned interpreter (pass). The owner chose the Advisor and the hosted round in place of a further reader.

Hosted Codex round, 2026-12-24, on a89369f78:

| Finding | Disposition |
|---|---|
| the independent batches (sign blocks, slices, ranks) run in series | Fixed: `ordered_map` |
| the cross-check of the determinants calls `cd_multiply_exact`, which reads the same signs | Fixed: `double_product`; a mutated sign is refused, "the recursive product disagrees" |
