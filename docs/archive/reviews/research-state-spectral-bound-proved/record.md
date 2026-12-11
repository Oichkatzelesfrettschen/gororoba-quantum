# Review: the claim cites the Lean proof of the spectral bound

Pull request 1236 (`research-state-spectral-bound-proved`) moves the Lean citation of `cd-alternativity-spectral-bound`
from the conditional theorem of gororoba-math PR 201 to `CayleyDickson.Tower.trace_gram_mul_gram_le_of_unit`
(gororoba-math PR 204, commit 3a59f6fbc), corrects the sharpness sentence at d = 8, and drops a stray merge-base marker
from this index. Tier T2 (structured data). codex (gpt-6.2-sol, medium) and agy (gemini-4-neon-medium) read 26c48ed40
from one brief; the Advisor reads last.

## Findings and outcomes

| # | Reader | Finding | Outcome |
|---|---|---|---|
| 1 | codex, agy | The boundary wrote `trace((L_a)^T L_a)^2`, which reads as the square of the trace (64 at d = 8, not 8) | Fixed in 2718d1127: `trace(M_a^2)` with M_a = (L_a)^T L_a |
| 2 | agy, codex | The inherited sentence "not sharp for d >= 32" gave as its reason that the argument uses no other property of M_a, which proves nothing (agy read it as unproved for d >= 64; codex as true with an insufficient reason) | Fixed: the boundary keeps non-attainment for d >= 32 with its reason, the written deduction of the gororoba-math records of PRs 201 and 204 from `Tower.ker_gramEnd` and `Tower.finrank_ker_mulLeft_add_le` (multiplicity d - 12 at the bound against a kernel of at most d - 4n + 4) |
| 3 | codex, agy | The assumptions entry attributed all four BCDI facts to the cited wrapper theorem; they are proved across three modules of the library | Fixed in 2718d1127: "each proved in the gororoba-math library the boundary cites" |
| 4 | codex | At d = 8 the vertex has two blocks of 1 and no block at d/8 - 1 | Fixed: three blocks of four need 12 dimensions, so at d = 8 the spectrum is 1^8; the statement names the block at d/8 - 1 for d >= 16 only |
| 5 | codex | `cd-alternativity-a5-maximum` says no machine-checked proof exists, while gororoba-math holds the Rocq proof of R <= 88 (`A5QuarticOperator.v`) | Boundary: another claim; it moves with the Lean and Rocq pairing of R <= 88 (the Lean program, item 4) |

Both readers confirm the digest 025c5034...06c8 of `GramEigenspaceQuaternion.lean` at gororoba-math 3a59f6fbc, the
commit's ancestry on main, the hypotheses of the theorem (n >= 3 and a unit), that `gram a` is (L_a)^T L_a, that the
four BCDI facts are proved in the library and attainment is not, the octonion correction (every unit octonion has
M_a = I), and that the index loses only the marker line.

## A hypothesis the review adds

codex derives S_2d <= 4 S_d for the maximum S_d of tr M_a^2 on the unit sphere: doubling splits L_(p,q) into
block-diagonal and off-diagonal parts, odd terms of the quartic trace vanish, and Hoelder bounds the six mixed terms.
Since B(2d) - 4 B(d) = 2d - 24 > 0 for B(d) = d^2/8 - d + 8, it would sharpen the value (S_64 <= 352, against
the local-search 344); non-attainment itself already follows from the kernel bound. The derivation is unchecked here. Falsifier: a unit at some level
with tr M_a^2 above four times the previous level's maximum. Cheapest test: the Hoelder step written out at d = 16 to
32, then a seeded search at d = 64 against 352.

## Validation

- `git show 3a59f6fbc:lean/GororobaMath/CayleyDickson/GramEigenspaceQuaternion.lean | sha256sum` in gororoba-math:
  025c50344c978a6511b5fa5a68ad66506635c4a40e744c214c339a7ebdd706c8 (both readers).
- `scripts/research_state.py --check`: hosted CI.
