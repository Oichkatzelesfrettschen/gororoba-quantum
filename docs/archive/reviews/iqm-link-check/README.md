# Review of the Garnet coupler check

The case [a5-kernel-link-check-garnet](../../../../results/iqm/proposals/a5-kernel-link-check-garnet/CASE.md) and its script `scripts/iqm_link_check.py`, tier T3, read on 2026-12-25 before any job. Both readers ran the code in a worktree of the read commit.

## First reader: agy, gemini-4-neon-high, on 8609120b0

The launcher exited 5, since other sessions changed branch entries of the shared git configuration during the run. The reviewed tree was unchanged, and the report stands without a rerun.

| Finding | Disposition |
|---|---|
| The mean of all correlators saturates under pure Z or ZZ dephasing, so a coupler that loses phase reads "links do not explain" | Fixed in 5f87951e4: inputs and operators are read apart, and three dephasing factors per coupler enter the model. Planted rows of both kinds |
| Unbalanced outcome bits and a fit under the published readout bias the loss per gate by up to 0.013 | Fixed: frame pairs with complementary outcomes, and correlators corrected with the readout of the same job |
| The frame test fires at 4.8 times its level on the published model and at 160 times with shorter T1, and under unequal variances | Fixed: the model's expectation is subtracted, and the null law comes from permutations |
| Four mutants pass every test, and three tests run for 22 s | Fixed: tests of the readout, the inputs, the counts and the lost signal. The slowest takes 13 s beside other jobs |
| Excited start, relaxation, leakage, crosstalk, drift and large losses are misread or crash the analysis | Fixed: outcomes "unread", "unstable" and "start state explains", T1 and T2 from the waiting leaves, a closed form without a root search. Leakage and coherent phases stand as limits in CASE.md |
| CASE.md differs from the code in four places | Fixed |
| Proposal: depths 2 and 18, complementary pairs, waiting qubits, alternating couplers | Taken with depths 2 and 16 |

## Second reader: opencode, deepseek-v4.1-flash high, on 5f87951e4

| Finding | Disposition |
|---|---|
| T1 of a waiting leaf depends on the drawn inputs: at a tenth of the published T1 and T2 the fit returns 0.56 to 1.54 of the planted T1 | Fixed: the two Z-basis frames hold complementary states, and the fit takes a second step. Planted row "T1 and T2 at a tenth" |
| The permutation test fires in 0.05 to 0.07 of null runs when one frame scatters six times more than the others in both jobs | Fixed: two null laws flip the signs of deviations from the median, and the largest level counts. Rates over 400 null runs of both patterns stand in CASE.md |
| Two mutants pass: no fit of T1 and T2, and another bound for "unstable" | Fixed: the recovered T1 and T2 and both sides of each bound are tested |
| "Recovered" accepts a contrast above the published figure | Stated in CASE.md |
| Start shares above 1 break the mixture | Fixed: more than 0.9 reads "unread" |
| "Five standard errors" is 7.1 for the pooled frames and 4.5 for the copies | Fixed: each contrast takes the error of its own shots |
| No uncertainty is printed for "growing" | The scatter over simulated runs stands in CASE.md |
| Claims 3 (no kernel data in the fit) and 6 (no change of retained records) hold | Confirmed |

## Advisor, on d622474b0

| Finding | Disposition |
|---|---|
| The star circuits decide nothing, so an error of two active couplers would confirm the prediction for a wrong reason | Fixed: outcome "couplers in turn lose more", with a planted row |
| The level of the frame test is not measured at the rate the second reader found | Fixed: 400 null runs per pattern. The sign law of that head still fired in 13 and 9 of 400, so its center moved from the mean to the median |
| The prediction leaves out a loss on one operand only | Fixed: undecided |
| The retained CZ trains of 2026-12-24 may bear on the couplers | Checked: they ran on the second star and read phases, not losses |
| An unread run reports no numbers of its link circuits | Fixed (own finding): the correlators are listed |
| The gate time is not measured, and the pull-request text is stale | Fixed |

## Third reader: opencode, iceman-contributor-free, on the result at 74868f232

Verdict: proceed. The reader replayed both records byte for byte and ran the tests.

| Finding | Disposition |
|---|---|
| "Loss per CZ gate" is a fitted number and no raw ratio, and two dephasing factors exceed 1 | Stated in CASE.md with the range of the raw slopes |
| The remainder on s124 lies at the bound | Already stated; the claim rests on s808 |
| A frame effect may act on s808 alone | Stated as a hypothesis: the registered rule reads both operands together |
| Three tests exceed the time budget of 10 s on a busy host | Fixed: they send two of the five frames |
| "No change of the script after the registration" | Corrected: the `spread` command came later. The registered script at a78adf4ff wrote analysis.json, and the present one replays it |
| Next measurement: more frames on s808 and a probe of leakage | Kept as a proposal; no job is planned |

## Advisor, on the result at c4d32bdae

| Finding | Disposition |
|---|---|
| The levels of the link circuits show a loss on equator inputs that does not depend on the depth and that no fit reads | Confirmed and added to spread.json and CASE.md: it strikes the qubits in the same shots |
| "The fixed loss is not confirmed" contradicts the precision of the fit | Corrected: one loss near 0.27 stays possible |
| No planted row has the errors of the fitted device | Added: the remainder comes back as 0.00 and 0.17 where 0 and 0.17 are planted |
| Two rounds of the fit may not converge at these sizes | Checked: 1 to 6 rounds give the same remainder |
| The merge of main was pushed without a rerun | Both replays and the state check run on the head that adds this section |

## Hosted Codex round, on 941c93493

| Finding | Disposition |
|---|---|
| `laws_of` simulates independent circuits in a serial loop | Fixed: `parallel.ordered_map` |
| The analyzer lives in a script | Fixed: `gororoba_quantum/coupler_probe_analysis.py` holds it, and the script keeps the case, the planted devices and the command line |
| The analysis loads circuits from the case directory, whose bytes no digest check covers | Fixed: circuits and calibration come from the run, whose digests the reader checks. A test runs without the circuits of the case |
