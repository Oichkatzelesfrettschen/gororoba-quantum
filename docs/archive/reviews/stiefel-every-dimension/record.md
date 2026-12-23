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
