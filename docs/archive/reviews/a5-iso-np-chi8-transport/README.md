# Review record: chi_8 transport of the Iso identification from N- to N+

Pull request 1164 of gororoba-quantum, ledger row A5-749, record
[iso-np-chi8-transport](../../../evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/README.md).
Local reviewers chosen by the owner: one reviewer (codex, gpt-daybreak-blue, high effort) and one red team (agy,
gemini-4-neon-medium), both on head 42df5e0db, which stayed fixed for the round. The Advisor reviewed before the
round (on 75f5fc0f3) and after it. Reports are redacted of local paths.

| Report | Role | Exit |
|---|---|---|
| [codex.md](codex.md) | reviewer | 0 |
| [agy-gemini-4-neon-medium.md](agy-gemini-4-neon-medium.md) | red team | 0 |

## Advisor before the round (head 75f5fc0f3)

| Finding | Disposition |
|---|---|
| The header-slice premise of the A5-743 clause was asserted from N3, which checks frames only | Fixed in 42df5e0db: H1 checks the slice (basis eigen-relations, columns, basepoint) |
| N4 was matched through N- and not against line 226 directly | Fixed in 42df5e0db: cofactor matrix against the line-226 generators |
| K4 negated an entry of a computed sign list, not a frame column | Fixed in 42df5e0db: the column is negated in the script data and everything recomputed |
| N5 is not independent of A5-732 | Fixed in 42df5e0db: stated in the README scope and the ledger claim |

## Round on head 42df5e0db

Both reviewers reran `--check` and `--self-test` (normal and `-O`): record reproduced, self-test PASS. Neither
found a claim that fails on the retained data. Each finding below was justified against the source before its fix.

| # | Source | Finding | Justification | Disposition |
|---|---|---|---|---|
| 1 | neon 1 | Part B at N+ is a binding of the N+ script to its producer; no transport supplies it, and the README listed B among the transported parts | Correct: theorem.md part B compares a script with a producer's output. The reviewer's probe found the binding holds | Fixed: check B runs the N- record's header_binding on the N+ script (0 frame entries, 0 of 126 coordinates, hash match); README item 3 says B is checked, not transported |
| 2 | codex 1, neon 2 | The N4 verdict accepted a nonconstant cofactor determinant, which gives equality in the local ring only | Correct: `det_degree` was recorded and not required. On the data it is 0 | Fixed: the verdict requires degree 0, with a mutant |
| 3 | codex 2 | N2 predicted the congruences of T and W; the program compared Pfaffians only | Correct. The reviewer's probe: 0 of 225, 0 of 81 | Fixed: both congruences are computed and required |
| 4 | codex 2 | K4's verdict required positive counts, not the predicted support | Correct | Fixed: exactly the 56 quadruples through the flipped index change, and exactly the 30 nonzero lift entries of the rows through it |
| 5 | codex 2 | N6 has no verdict while the README said the program checks every item | Correct: N6 is a deduction | Fixed: the README says N1 to N5 and the controls are checked and N6 is a deduction |
| 6 | codex 3, neon 3 | Item 3 cited A5-742 for D commuting with the G_2 derivations and negating the boost; that record checks neither | Correct: the citation was wrong. Both probes found 14 of 14 commutators zero | Fixed: item 3 is rewritten as conjugation by D from T3, H1, N1, N3, N4, N5 (the reviewer's shorter route); the G_2 commutation is computed (G2); the boost sentence is removed, since theorem.md uses G_2(C) x C^* |
| 7 | codex 4 | H1 read the census and the producer without hashing them | Correct | Fixed: both are among the hashed inputs |
| 8 | neon 4 | H1 compared the basepoint on the six fixed coordinates only | Correct as scope: that suffices for the affine sets, not for the origins | Fixed: `origin_differ` over all 15 coordinates is required to be 0 |
| 9 | neon 5 | frame_signs evaluated F and FH at the origin without requiring constancy | Correct | Fixed: both frames of both cells must be constant |
| 10 | neon 6 | K5 is arithmetic given N5 | Correct | Recorded in the README controls table: K5 shows coverage of the row only |
| 11 | neon 7 | Five verdict clauses had no mutant | Correct | Fixed: 50 mutants; each of the five is among them |

## Advisor after the round (head b18eb6a51)

No claim failed. Four text items, each fixed in the commit that adds this section:

| Finding | Disposition |
|---|---|
| The README opening said the induced-map statement holds at N+; item 3, the ledger and the cell say it holds at N+ exactly when it holds at N- | Fixed: the opening states the conditional |
| The pull-request body named an earlier head, 34 mutants and H1 only | Fixed: the body names the final head, 50 mutants and the checks B and G2 |
| The ledger falsifier named a determinant vanishing at the origin, weaker than the verdict | Fixed: a nonconstant or zero determinant, and an N+ header-binding mismatch |
| This record had no section for the pass after the round | Fixed: this section |

## Hosted Codex round (head a8ff8e0f2)

| Finding | Justification | Disposition |
|---|---|---|
| P1: the 126 weight, 17 header and 126 control Pfaffian identities ran in serial comprehensions, against the repository rule that CPU-bound loops over independent items run through parallel.py | Correct: the items are independent and the rule has no size threshold | Fixed: `mapped_signs` sends chunks of quadruples through `parallel.ordered_map`; the record values are unchanged and the serial path reproduces them |
| P1, second round (head 48d0be193): the 14 G_2 commutator checks ran serially | Correct, by the same rule | Fixed for every remaining loop over independent items, not this one alone: the G_2 checks, the four chart comparisons, the 24 rows of the T and W congruences and the 15 basis eigen-relations each map through `parallel.ordered_map`; values unchanged |

## Conjectures recorded, not tested

From codex, each a hypothesis with the reviewer's falsifier:

- Every linear grading character satisfies D_m B_k D_m = chi_m(k) B_k (240 pairs).
- A monomial slice isomorphism whose two frame changes are sign diagonals transports every Schur 4-Pfaffian and
  lift by the fourth compound; test on the next retained N-, N+ script pair (W8, same-sign X, E8-bar).
- The N+ cofactor matrix of the germ is the signed-permutation transport of the N- one.

## Process notes

- The first run met every committed prediction. The checks H1, B and G2 were added afterwards and carry no
  prediction; the README labels them.
