# Review of the whole-band noise fit

Pull request 1696, tier T3. Every reader had the same [brief](brief.md), brought up to the head that it read.

| Reader | Head | Verdict |
|---|---|---|
| agy, Gemini 4 Neon high | `a5996c891` | fix first |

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
