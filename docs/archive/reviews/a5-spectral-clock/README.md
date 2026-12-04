# Review of the spectral-clock record of J_t and the derivation index

The change adds [the spectral-clock record](../../../evidence/a5-spectral-clock/README.md), its producer
`scripts/a5_spectral_clock.py`, ledger row A5-746, [the derivation index](../../../notes/topics/flagship-derivations.md)
and the `derivation` field of `ci/gates.json` (pull request 1159).

The owner chose two local reviewers. `codex` on `gpt-daybreak-blue-latest` at high effort ran read-only with every MCP
server off except arxiv and zbmath ([review-codex.md](review-codex.md)); its sandbox refused the connection to the
compute host, so each of its computed claims is marked not rerun. `agy` on `gemini-4-neon-medium` ran as red team and
reran its checks on the compute host under the pinned interpreter ([review-agy-neon.md](review-agy-neon.md)). Both
read head 44d002e7f on [one brief](brief.md); the worktree was clean after both runs. The brief and the reports are
retained with the worktree and workspace paths written as WORKTREE and WORKSPACE, the compute host named by role and
each Markdown link written as its target in code. The dispositions of the two reports are in 2d4350a32.
The Advisor reviewed last, on that head with both reports; its findings are in dd9e4e97d.

## Findings and dispositions

| Finding | Disposition |
|---|---|
| codex 1, agy 1: the left and right form programs t as two durations, a linear change of variables of (theta, t theta), so the sentence "the rates are then not programmed" is false and the rejection criterion rejects both forms | accepted. The README states that both forms program t, rejects the e_1 clock as a test of the multiplication, keeps it as a readout of a programmed encoded spectrum, and names what the second form still tests (the sign pattern of R against L, shared by every Cayley-Dickson unit). The design-level abandonment paragraph and the index section follow |
| agy 1, omitted limits: a transpiler merges the two commuting evolutions into the direct table; both arms are blind to the far mutant of K7 | accepted as limits 3 and 4; the transpiler statement is marked hypothesis, since no circuit is compiled |
| codex 3: K6 lists t = 1 and requires a reversed right rate to change the product, which fails there (zero right duration), so "every prediction held" and "none occurred" are false | accepted. predictions.md keeps its bytes; the README opening, the verdict row, the exact-level paragraph, a corrections section and row A5-746 state the failed clause |
| codex 2: the index said no hardware Ramsey rate is retained; the Tuna-17 coupler map retains conditional-arm fits, replayed by `core-333` | accepted; checked against claims `qi-tuna17-coupler-zz-map` and `proposed-conditional-ramsey-hamiltonian` of `research_state.json`. The class line names the measured conditional-arm fits and the unmeasured four-rate falsifier. agy's contrary reading ("no conditional Ramsey hardware rate is retained") is refuted by the same claims |
| codex 4: the pointer tests check consistency, and a gate of an indexed result can omit the field | fixed: `COHORTS` in `tests/ci/test_gate_derivations.py` names the programs of four indexed results, and a gate whose command runs one must carry that section's derivation, with a failing synthetic case. Five gates gained the field (`core-300`, `core-332`, `core-333` and the two bit-4 self-tests). The cohort list is maintained by hand; the Belenos, Cataldo and Rust sections have no gate |
| codex 5: the gain law was correct and held outside the record, cited as "a symbolic series in review" | fixed: `review_gain_law` checks the exact identity t_eff - t = (1 - t^2)(eps_L - eps_R)/(2 + (1 + t) eps_L + (1 - t) eps_R) on 54 rational cases, with a self-test control; the README gives the two rates and the quotient |
| agy 2: the t = 0 arm is no null arm for a direction-asymmetric or nonlinear gain, since both factors run theta/2 there and 3 theta/2, -theta/2 at t = 2 | accepted as argued; the README narrows the claim to a constant differential gain and marks the rest hypothesis |
| agy 3: `reference_phase` was a table of i^t that never read J_t; the three exact checks of `evolution` hold for exp(-theta J_t) or a wrong scale | fixed in part: `reference_phase` takes its rates from `forward(left(...))`, with a test that a changed generator changes it, and the float test covers all six t. The README states which checks fix sign and scale (the transfer and quadrature values) and that the exact step is the Euler form on planes where J_t^2 = -r^2 |
| agy 4: the README attributed qind's Gram-pair immunity to trace 32 at e_1, which q1 shares; "two rows change what the earlier records concluded" overstated; q1 is oscillatory after a rescaling, qind hyperbolic | accepted; the paragraph is rewritten. The traces of q1 at other units are the red team's computation and are labeled so |
| agy 5: the period pi/theta_1 needs delays that are multiples of theta_1; without the sign table t = 3 reads as t = -1 at pi/4 | accepted; both stated |
| agy 6: the Rust formula sits under "Derived repository-level insight" and the positron entry under "Candidate domain integrations" | fixed in the index |
| codex 5, voice: self-reference in the Markdown ("here", "this record") | partly applied in the rewritten paragraphs; the remaining instances stand |
| agy conjecture: the echo L_(e_1) L_(e_10) L_(e_1)^T L_(e_10)^T of four quarter turns is diagonal, +1 on the inputs with bit of value 4 set and -1 elsewhere, against -1 throughout at (e_1, e_9) | checked exactly and added as `review_group_commutator` with a test; `validate` ties the +1 set to the kernel-weight class of K13. Stated as an addition after review, with its two open falsifiers (a sign-table mutant; a compile that reduces it to one Z gate) |
| codex conjectures: an oracle-isolated spectral clock on L^(t)_(e_1 + e_10); a fixed-angle fourth-moment witness | recorded here; no computation run. Each needs a block encoding whose normalization is derived first |
| Advisor: the fix named record keys, docstrings and check messages after the review, the defect class of codex 5; a number of the red team stood in the README without a rerun | fixed in dd9e4e97d: the keys are `two_evolution_gain_law` and `quarter_turn_echo`, the q1 traces at other units are removed, and the README section is reduced to the corrections with one pointer here |
| Advisor: the echo was offered as the successor readout without its scope; "whether a compiler reduces it to one Z gate" is an identity, and the echo may restate K12 | accepted in dd9e4e97d: C = (L_(e_1) L_(e_10))^2 (checked as `equals_square_of_product`) equals -Z on one register qubit, follows from (L_(e_1) + L_(e_10))^2 = -2 + {L_(e_1), L_(e_10)}, is computed at t = 1 alone and does not separate B_1 from B_2; the README states all four |
| Advisor: `core-332` gained a pointer unread; `core-300` is a lint and type gate under a header that said "replay" | `core-332` runs the case check and the conformance mode of `qi_coupler_zz_map.py`, the conditional-Ramsey coupler map; the index header reads "the gates that run its programs" |
| Advisor: stale text beyond the files searched | the map row of `docs/README.md`, the bullet of the identifiability README, row A5-746 and the pull-request body follow the corrected conclusion; no file of the workspace cites the superseded record digest |
| Hosted Codex round on head aff982ca6, one thread: the single-flip, twist, conjugation, basis-weight and echo items ran in serial comprehensions | fixed in f809c83f5: each list maps through `parallel.ordered_map`; `--check` reproduces the record bytes |

## Open

- No circuit exists for any form; every compile statement is a proposal.
- The echo has no mutation test and no compile.
- No gate replays the Belenos mode-swap analysis or the three Cataldo scripts.
