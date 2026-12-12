# Review: the A_5 maximum claim cites its Lean and Rocq proofs

Pull request 1248 (`research-state/a5-maximum-proved`) replaces "No machine-checked proof yet" in the claim
`cd-alternativity-a5-maximum` with the Lean bound and attainment of gororoba-math PR 205
(`GramQuarticLevelFive.lean`, merge 53ebc0759) and the Rocq bound and source theorems (`A5QuarticOperator.v`,
`A5QuarticSource.v`), lists both Rocq sources as evidence entries, moves `ci/gororoba_math.pin` to 53ebc0759, and
turns the four-block record's "Not machine-checked" bullet into the citation. Tier T2 (structured data). codex
(gpt-6.2-sol, medium) and agy (gemini-4-neon-medium) read 4622c5fc3 from one brief; the Advisor reads last.

## Findings and outcomes

| # | Reader | Finding | Outcome |
|---|---|---|---|
| 1 | codex | The Rocq digests sat in prose, so `gororoba_quantum/math_sources.py` never verified them: the claim's evidence list was empty and the pin predates both files | Fixed in ed5610a85 (two evidence entries) and 98d37f7df (the pin moves to 53ebc0759); `math_sources.verified_sources` on a checkout of 53ebc0759 verifies all 40 cited sources, the two new ones included |
| 2 | agy | The boundary said the two Lean theorems "state" the witness; `exists_trace_gram_mul_gram_eq_five` is existential and only its proof takes (e_1 - e_10 + e_18 + e_25)/2 | Fixed in ed5610a85: "states that some unit attains 88 (its proof takes ...)" in the claim and in the README |
| 3 | agy, codex | "Keeps the recorded assumptions" left out the premise fuel >= 12, the four classical axioms of `rocq/quantum/kernel-assumptions.txt` and the interpreter trust boundary, and cited `source_witnesses` without the universal source bound | Fixed in ed5610a85: the boundary names the fuel premise, the four axioms and claim `cd-sign-python-translation-rocq`, and cites `source_maximum_and_frames`, whose third part characterizes the unit maximizers by the frame conditions of its two branches |
| 4 | agy | The Lean tower meets `cd_core.cd_sign` by a finite table comparison, not by a Lean theorem | Fixed in ed5610a85 and the commit that records this round: the boundary states the two-hop comparison of `docs/archive/reviews/cuda-sign-table/record.md`, one device table equal on all 1024 pairs to `Tower.sign` at gororoba-math 21f10887b and to `cd_sign` at gororoba-quantum 95a9f95c8; `Tower.lean` has no commit from 21f10887b to 53ebc0759 and `cd_core.py` none since 95a9f95c8; `ci/compare_signs.sh` has no retained level-five run |

Both readers confirm the three digests at gororoba-math 53ebc0759, that `gram a` is (L_a)^T L_a, the hypotheses
of each cited theorem, that no machine proof uses G2 transitivity (agy: `git grep` for G2, Aut and transitive in the
six proof files finds nothing), and that `scripts/research_state.py --check` exits 0 (390 claims).

## A result the review adds

Both readers derive the same automorphism, codex as a deduction and agy as a hypothesis: negating every basis unit
whose index has bit 3 set is an orthogonal algebra automorphism D of A_5, since the sign (-1)^bit3 is a character of
XOR and the product index is the XOR of the factor indices. Then L_(Da) = D L_a D and M_(Da) = D M_a D, so D
preserves the whole Gram spectrum, maps the Lean witness (e_1 - e_10 + e_18 + e_25)/2 to the claim's witness
(e_1 + e_10 + e_18 - e_25)/2, and, by deduction unchecked by computation, exchanges the two frame branches of `A5QuarticFrames.v`. Computed: the character
identity (-1)^bit_b(p) (-1)^bit_b(q) = (-1)^bit_b(p xor q) holds on all 1024 pairs for each of the five bits, so
every XOR character gives such an automorphism, a group (Z/2)^5; D_3 sends the Lean witness to the claim's witness;
and a control that flips index 10 alone, which is no character, breaks the identity on 90 pairs. The identity uses only that the product index is the XOR of the factor indices, so it holds at every
level for any XOR-graded sign table; the review records it as an elementary symmetry, with no novelty claim. A
kernel-checked form, `Tower.flipBit` at every level, stays open.

## Validation

- `git show 53ebc0759:PATH | sha256sum` in gororoba-math for the three cited files (both readers).
- `scripts/research_state.py --check`: exit 0 (both readers); hosted `contracts` on the final head.
- Cited-source bytes: the 38 earlier recorded digests hold at the old pin f69cf7506 and at 53ebc0759;
  `math_sources.verified_sources` at 53ebc0759 verifies 40 of 40.
- gororoba-math `lean.yml` run 48889745237 and `rocq.yml` run 48889745192 on 53ebc0759: both success.
- Read at 53ebc0759: `rocq/quantum/kernel-assumptions.txt` lists four axioms (`classic`,
  `functional_extensionality_dep`, `sig_forall_dec`, `sig_not_dec`); `source_witnesses` takes `12 <= fuel` and
  covers both witnesses; claim `cd-sign-python-translation-rocq` exists in `docs/state/research_state.json`.

## Advisor

The Advisor read the round after the fixes and found: the sign-link sentence cited a device-table run as a direct
`compare_signs.sh` run (reworded to the two-hop statement above); the final head had no check run yet (hosted checks
read on it before ready); three boundary facts rested on reviewer reports (each read above); and four record
corrections (commit of the pin move, 40 of 40, the frame exchange as a deduction, the control's wording), all applied.
