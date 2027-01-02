# Review of the whole-band noise fit

Pull request 1696, tier T3. Every reader had the same [brief](brief.md), brought up to the head that it read.

| Reader | Head | Verdict |
|---|---|---|
| agy, Gemini 4 Neon high | `a5996c891` | fix first |
| opencode, DeepSeek V4.1 Flash high | `2e73a37d5` | fix first |
| vibe, Mistral 5 Flash max | `2e73a37d5` | fix first |
| Andorra Code | started at `2e73a37d5`; its quotes are of the page at `b5ded77bd` | fix first |

## First pass

| # | Finding | Disposition |
|---|---|---|
| 1 | The two orders had different bars: noise first let 0.3 percent of noise through and the joint fit 1.1, which is a third to three quarters of the gain at random periods | Confirmed by a run of its own, predicted before it ran: [controls.py](../../../evidence/spectra-band-noise/controls.py). With one bar the gain is 3 to 6 points and not 6 to 18. The page leads with that table |
| 2 | The bar of a power law does not hold for noise of another shape: 85 percent of bent noise gets a name in the worst case | Confirmed, and larger than any signal: 39 and 44 percent of all draws pass. Stated in the first paragraph. A search takes its bar from its own fit, so flat noise passes at 1.3 percent and not at 5 |
| 3 | The grid of laws stands 0.42 in log-likelihood under the best law for the strongest shallow noise | Confirmed; stated in the docstring and on the page, and the test covers such a law |
| 4 | `fit` can stop at a local best, and begins nowhere at a flat law | Fixed, and worse than found: up to 15 in log-likelihood for strong shallow noise. The search begins at more places and runs twice. The earlier form fails the new test |
| 5 | Noise first does name some signals over 1,000 days | Fixed: "nearly every", with the shares |
| 6 | `open_peaks.py` read the peak of J0023+0923 at 49 days, where the open one lies at 53 | Fixed: it reads both. [PREDICTIONS-joint.md](../../../evidence/spectra-band-noise/PREDICTIONS-joint.md) keeps its sentence, which bounds the 53-day peak with the number of the other; the peak read 16.7, above that bound |
| 7 | The page says the sets were unscanned, though J1022+1001 had been a pilot; medians of medians; a missing link | Fixed |
| 8 | The floor for a usable frequency compares two eigenvalues where `timing.py` takes the generalized one | Refuted as a defect: the smallest eigenvalue over the largest white one is never above the generalized one, so the rule here leaves out at least as much |
| 9 | `read` fails for a vector without a second axis | Boundary: the docstring asks for columns |
| 10 | No test has noise waves in the data, as the chromatic noise of the release is | Fixed: a test holds the scan against the dense one |
| 11 | B4, K1, K2 and K4 could hardly fail | Fixed: stated |

## Second pass

Three readers computed scan, likelihood, sizes and joint statistic anew over the arrivals and agree with the code, the likelihood to 3e-9 or better. All three find that `fit` now reaches the best law on all 48 data sets, to 0.0012 in log-likelihood.

| # | Finding | By | Disposition |
|---|---|---|---|
| 12 | The grid of laws stands 0.42 under the best law for J1012+5307 in `DR2full`, where the page said 0.4 | all three | Fixed: 0.42 and its place, and that a statistic can move by 0.84 |
| 13 | "Summed timing error" has no definition; fourteen other measures give -0.84 to -0.94 and other values | both | Fixed: it is the error of the weighted mean. Computed again: 2.98, 3.01 and 7.40 ns, and 130 to 148 ns |
| 14 | No record holds the numbers of the repeat with the repaired search | both | Fixed: [band-scan-repaired.json](../../../evidence/spectra-band-noise/band-scan-repaired.json) |
| 15 | The sentence on five names that a finer grid leaves has no record | both | Fixed: taken out; the page says that the question has no record |
| 16 | The tests of `sizes` and `joint` compare the class with itself | DeepSeek | Fixed: both now compare with a dense computation |
| 17 | The test of the search allows 1 in log-likelihood and compares with the grid alone | both | Fixed: the search must reach the best of 651 laws around its own to 0.01. The synthetic case stands 0.804 over the grid, so the docstring says 0.81 |
| 18 | The open peak of J0023+0923 reads 21.0 under one law against the bar of another | DeepSeek | Fixed: stated, and that it passes no test |
| 19 | A flat part beside the power law removes the excess under bent noise: 0 of 40 and 2 of 60 draws pass | both | Taken as the next step; the page gives both trials as the readers' own. It needs a prediction and all pulsars |
| 20 | A calibration without finite falls gives a drop of 1e9, and the scan then names nothing without a message | vibe | Boundary: that is the safe side, and the record holds the drop. All 48 are 3.6 to 8.2 |
| 21 | C3 could hardly fail, since flat noise lies inside the family of laws | vibe | Correct; the page states it with the verdicts |
| 22 | The three least precise pulsars pass in 0.8, 0.8 and 2.0 percent, where the page said 1 to 2 | Andorra | Fixed |
| 23 | The test allows a grid gap of 0.9, where the pulsars show 0.42 | Andorra | Boundary: its noise is stronger than that of any pulsar and stands 0.804 over the grid. The test that the search reaches the best law carries the weight |
| 24 | That one law cannot hold both parts is stated and not tested | Andorra | Fixed: the page calls it the likely reason |
| 25 | Its own trial of a second part changed 3 of 120 draws to none, with planted signals of a wrong size | Andorra | Not used: by its own account half of the trial is void, and its one-law share differs from that of vibe on the same pulsar |

## Advisor

Read at `e9f23ccdb`: fix first, no verdict changes.

| Finding | Disposition |
|---|---|
| Nothing tied the repeat with the repaired search to the committed code | Fixed: the whole scan ran again at `e9f23ccdb`. Every count is equal, no statistic moves by more than 2.5e-6, and B1 to B6 hold and B7 fails as before. The page names both commits |
| The new test of `sizes` took away the only one of `gram` | Fixed: the same test holds `gram` to the dense matrix |
| The spelling check had run without a base | Run with `origin/main`: passes |

## Hosted round

Codex read `6ef9d7002` and found one point.

| Finding | Disposition |
|---|---|
| `judge` fits its columns one after the other | Fixed: each column is an item of `parallel.ordered_map`. For 400 draws of J1713+0747 the values are the same bits, in 3.7 s with six workers for 15.0 s. Inside the pool of pulsars the map stays in its worker, so the records do not change |
