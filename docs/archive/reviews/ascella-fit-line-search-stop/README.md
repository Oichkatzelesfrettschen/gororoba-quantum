# Review record: fit_parameters accepts a line-search stop at a verified optimum

Tier T2 by `workspace/review_tier.py`. Route: pull request, merge commit. The readers read the change on one
[brief](brief.md). Raw reports stay in ignored files.

## What the change does

`scripts/ascella_physical_models.py` `fit_parameters` required L-BFGS-B to report convergence. On macOS arm64 the
planted heater-gain fit ends inside the line search 5e-9 from the optimum (issue 805). A stop of status 2 is now
accepted when the Newton step from it to the stationary point, sqrt(g^T F^-1 g) with score g and expected information
F over the parameters no bound holds, is at most 0.01 standard errors. An iteration limit and a displaced stop stay
refused. The strict macOS expectation of `test_planted_heater_gain_is_recovered` is removed.

## Evidence

| Check | Class | Result |
|---|---|---|
| Stop of the issue, [0.002, 0.01999999] | measured, Linux x64 | distance 2.4e-4 standard errors, accepted |
| Stops displaced by 0.05 and 3 standard errors | measured, Linux x64 | distance within a factor 2 of the displacement, refused |
| Iterates of the real optimizer cut at 1 to 12 iterations, six families | measured, Linux x64 | no accepted iterate a standard error from the optimum; each family accepts at least one |
| Three removals (bound exclusion, threshold 5, status gate) | measured, Linux x64 | each turns a new test red |
| Replay of the retained physical-models record | measured, Linux x64 | exit 0; every fit converges there, so the new branch does not run: a no-change control |
| Planted fit on darwin-arm64 | not run | the Mac did not answer and GitHub's macOS runners were down on 2026-12-24 |

The written prediction expected four of the five first tests to pass on the earlier code; all five failed, since they
expected RuntimeError where `require` raises ValueError. With the class corrected the earlier code refuses every stop,
so only the accepted-stop test separates the two versions.

The owner chose on 2026-12-25 to merge without a macOS run. Issue 805 stays open until a native darwin-arm64 run
shows the planted test passing through the new branch.

## Findings

| Reader | Finding | Disposition |
|---|---|---|
| Advisor (plan) | the rule accepted any unconverged stop, an iteration limit included | fixed: gated on status 2, with a test |
| Advisor (plan) | the bound test did not reach the bound branch | fixed: counts planted beyond the bound; removal of the exclusion turns it red |
| Advisor (plan) | the falsifier ran on hand-picked points of one family | fixed: sweep of real iterates over six families |
| Advisor (plan) | the strict macOS expectation would fail once the rule works | fixed: entry removed |
| Advisor (plan) | no darwin-arm64 run | boundary: recorded as not run; issue 805 stays open |
| opencode free reader 1 | the iterate sweep calls `stop_distance` and not `fit_parameters`, so removing the status gate leaves it green | boundary: the sweep guards the threshold (raising it to 5 turns two families red) and the status gate has its own test |
| opencode free reader 2 | no darwin-arm64 run backs the removal of the macOS expectation; on Accelerate the stop may lie farther than 0.01 | boundary: recorded as not run. If the planted test fails there once runners return, the entry returns with the measured distance and issue 805 stays open |
| opencode free reader 2 | the retained-record replay was not completed in the review | refuted for the first version of the rule: the replay gate exited 0 on this host; the full suite reruns it on the final head |
| Codex (hosted round, head 9bb6b7005) | the iterate sweep ran twelve independent fits per family serially, outside `parallel.ordered_map` | fixed: the fits map through `ordered_map` and the acceptance checks follow |

Both free readers confirmed the score and information against `log_likelihood` and `setting_probabilities`, the
bound rule, and that removing each guard turns a test red.
