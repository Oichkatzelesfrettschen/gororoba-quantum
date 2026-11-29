# Review record: zero-product jet record (PR 1060)

Rounds, in the order the workspace guide sets (owner choice of local reviewers, 2026-11-29):

1. Local: grok and agy on gemini-4-neon-medium, on one brief, read-only, at head c469bc8db.
2. Fixes, each followed by `zero_product_jets.py --check`, the ledger check and the link check:
   - 5b6a6665f: every two-term pair, the obstruction pencil rank, the cross-term mutant;
   - 967c5349b: counts 252 and results 1 to 7;
   - ace8b8304: class-type pass predicates and the scope of the Tarski transfer;
   - 0880402a8: the derivation-jet calibration with x1 y1 != 0.
3. The Advisor last; its findings are dispositioned in items 3, 5, 12 and 15 below.
4. Hosted Codex at ee56374b0 (one round): three findings, fixed in 7eec98bf9 and f05cb25fd, threads answered and
   resolved.

| # | Finding | Source | Disposition |
|---|---|---|---|
| 1 | A5-700 stated all 336 A_4 pairs from one representative | agy, grok | Fixed: all_pairs_A4, 336 of 336 rank 16 |
| 2 | nullity-12 count 224 should be 252 | agy, grok | Fixed |
| 3 | order-3 controls could not see the cross terms; a homogeneous known-good jet proves nothing | agy, Advisor | Fixed: cross-term mutant in the self-test; 21 octonion-derivation jets at p extend, 16 with x1 y1 != 0 |
| 4 | obstruction-form ranks depend on the cokernel basis | agy | Fixed: generic pencil member rank 4 |
| 5 | A5-705 contradicted the all-pair ranks | Advisor | Fixed: restated for the pairs with rank below 32 |
| 6 | A5-706 transfer sentence covered the generic rows | grok | Fixed: fixed-point sentences only |
| 7 | A5 pass ignored class types | grok | Fixed: class-type predicates |
| 8 | mirror filters by left nullity | agy | Fixed: the script requires right nullity 12 for each y0 |
| 9 | a non-QRNG seed in a tracked exploratory script | Advisor | Fixed: script not retained; outputs and README kept |
| 10 | seed literal outside the seed ledger | hosted tests | Fixed: value 4 of the ANU draw of 2026-11-28 with its allocations.json row |
| 11 | serial annihilator kernels | hosted Codex P1 | Fixed in 7eec98bf9 |
| 12 | jump 1 claimed for a tangent in ker dmu | hosted Codex P2 | Fixed in 7eec98bf9 |
| 13 | orbit representatives described as non-two-term | hosted Codex P2 | Fixed in 7eec98bf9, f05cb25fd: two four-coordinate VB points added (P-K1 held) |
| 14 | every (12,12) pair has the type of p | grok conjecture | Refuted: ranks 24, 26, 28, 32 (A5-711) |
| 15 | on-demand gates.json entry missing | grok | Boundary: pool row MATH-293 |
| 16 | pencil and cubic structure conjectures | all reviewers | Open: A5-705, A5-708 |

Five recorded predictions failed; PREDICTIONS.md keeps each with its outcome.
