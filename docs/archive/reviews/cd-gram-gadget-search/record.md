# Review record: the Walsh-size-2 gadget search

Tier T3 (`workspace/review_tier.py`). Brief: [brief.md](brief.md). Each finding carries its disposition. By the owner's
ruling of 2026-12-25 the opencode reader ran first and agy second.

## opencode auto-t3 (opencode-go iceman-contributor-free, without the high variant), on 5fed1ed99

The paid DeepSeek row was skipped under the allowance gate and the high variant of the free row answered
"Variant unavailable"; attempts.tsv records one completed reader, exit 0.

1. **Medium: the full-block test exceeds the pull-request budget** (19.8 s against 10 s). Confirmed. Fixed (66129fdfc): the
   test is marked audit, and an unmarked counterpart checks one g2 cycle and one su(2) path.
2. **Low: "n_log >= 3: closed" reads as global.** Confirmed. Fixed: "closed for this gadget class".
3. **Low: brief claim 8, every README number follows from result.json, is false as phrased.** No change needed: the numbers
   outside result.json are standard algebra dimensions, timings, and exploratory counts the README labels as such.

## agy, Neon high, on 66129fdfc

The run exited 5 because another session deleted two unrelated branches during it; the state diff shows branch-tracking
entries of the shared git config alone, and the report is complete.

1. **Moderate: quantifiers wider than n = 4 to 10.** Confirmed. Fixed: the summary, the block pattern, the Walsh-size growth
   and the gadget sizes are scoped to n = 4 to 10, and the open list names the block structure and counts as unproved.
2. **Moderate: the n_log = 2 reading overstates reachability and omits 42 cycles of 4.** Confirmed. Fixed: so(4) is reached as
   an abstract algebra, isomorphic to the two-qubit matchgate algebra, so no kept invariant separates them; the 42 cycles of 4
   are named.
3. **Moderate: unlinked "roadmap" and "handoff".** Confirmed. Fixed: the criterion is stated in the README, with its source
   named as outside the repository, and the four obstructions are listed inline.
4. **Moderate: the pauli_form docstring says integer coefficients.** Confirmed (coefficients are +-1/2 at Walsh size 2). Fixed:
   "dyadic rational"; result.json regenerated for the producer digest, --check reproduced.
5. **Moderate: 7 + 7 + 1 + 1 does not identify Der(O); none of the 168 cycles equals Der(O).** Confirmed by a separate
   computation: S_(a, 8+b) is [[0, -A], [A, 0]] with A the octonion associator on all 42 pairs, and each g2 cycle generates
   tau_m Der(O) tau_m, 24 cycles for each m in 1 to 7, none Der(O). Fixed: the README states this as an exploratory mechanism,
   credited to the reviewer, and drops the earlier hypothesis.
6. **Minor: validate accepts empty patterns; G3 ignores the label dimension.** Confirmed. Fixed: validate requires a nonempty
   pattern per level, G3 checks each label's dimension against its class and sums duplicate classes; two tests tamper both.
7. **Minor: stale test count in the pull-request body.** Fixed: 17 unmarked tests and one audit test.
8. **Minor: "such as su(3) + su(2) + su(2)"; unnormalized float closure.** Fixed: "the only other"; float_dimension stores
   normalized matrices.

## The Advisor, on b004c2cb8

The Advisor overturned no disposition.

1. **The fourth obstruction was paraphrased.** Fixed: the README states it as the complexity roadmap writes it, a condition
   M_1(x) / ||B_x||_op >= 1 + Omega(1) on the instances a reduction outputs.
2. **Full lanes and the link check on the final head; a stale 482 s in the body.** Fixed: the checks ran on the final head;
   the body cites both measured durations.
3. **ci/test_seconds.tsv conflicts with PR 1480.** Resolved at the second merge, on a merge of origin/main.
4. **Reviewer credit in the README; the decomposition seed; the associator identity as a test.** Fixed: the README keeps
   evidence labels only and states how the decomposition picks its commutant element; `test_every_sedenion_defect_operator_is_an_octonion_associator`
   checks all 42 pairs exactly, outside the producer's sources, so result.json keeps its bytes. The reviewer's further
   claim that the 42 so(4) cycles of 4 are those with a1 xor a2 = b1 xor b2 is left out of the README, unchecked.

## Codex, one hosted round, on 6d6d0aa44

1. **P1: unmarked tests compare the retained source digests** (AGENTS.md, record integrity on bounded fixtures). Confirmed.
   Fixed: the validate tests run on a copy of the stored record carrying the present digests, so they test structure and
   derived fields; the digest comparison is one audit test, beside the core-cd-gram-gadget-search gate.
2. **P1: the exploratory decomposition used an unallocated NumPy seed.** Confirmed. Fixed: the decomposition was rerun with
   a fixed deterministic element of the commutant and no random draw; every count is unchanged.
