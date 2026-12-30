# Reconciliation: block nulls and the edge component of the TESS GLS arrays

Record under review: [bin-order-results.md](../../../evidence/tess-tglc-star-model/bin-order-results.md), its
[prediction](../../../evidence/tess-tglc-star-model/PREDICTIONS-bin-order.md) and
[bin_order.py](../../../evidence/tess-tglc-star-model/bin_order.py). Brief: [brief.md](brief.md). Review tier T3
(over 300 changed lines). Each finding was checked against the source or replayed before its disposition.

## First pass: agy (gemini-4-neon-high) on 005acd3b6, verdict "fix first"

| # | Finding | Disposition |
|---|---|---|
| 1 | `exchange_tails()` falls below the truth for a row below the pool and for values beside a cell boundary | Fixed in 8559d48da: values move toward the tail, a row below the pool has an upper tail of 1; the self-test brackets each tail by listed composites and holds both counterexamples |
| 2 | `sign_tails()` counts sign vectors short of the track's sum (tolerance 1e-9 of the L1 norm) | Fixed in 8559d48da: the track's sum takes the rounding of the all-plus vector, tolerance 1e-12 |
| 3 | Bins that a track lacks enter medians and centered values as zeros (151 cells in two spent fields) | Fixed in 8559d48da: such shares are NaN, medians skip them; sign false alarms 5 to 6 (sector 59) and 5 to 4 (ED138 39) |
| 4 | The first window of sector 12 crosses the next gap | Fixed in 8559d48da: each window also gives its part inside the segment (-0.70 over 8 bins); EC-3 stays scored on ten bins as predicted |
| 5 | The Walsh high-sequency statistic reads bin order and is published | Fixed in 8559d48da: the permutation statement covers the inverse-variance and Huber scores |
| 6 | The four-sample reading of the sector 104 bin is contradicted by 28 and 21 bin times in the lags | Fixed in 8559d48da and 3141138ef: withdrawn, replayed in `edges.json`, replaced by a frame-residual hypothesis with its test |
| 7a | "Near twice nominal" leaves out the contrast at 7 of 42 | Fixed in 8559d48da |
| 7b | BO-1 reads offset tracks, so the forward share does not explain its failure | Fixed in 8559d48da: the bin holds 0.666 of the offset squares, and the statistics without it are in `edges.json` |
| 7c | The component of sector 104 is one bin; a variance share of 1.05 comes from a negative covariance | Fixed in 8559d48da |
| 7d | "About half the time" overstates the chance of EC-1 | Fixed in 8559d48da, corrected again in 3141138ef |
| 7e | "Below 1e-12" against a stored floor | Fixed in 8559d48da |
| 7f | The sign of a loading follows the SVD | Fixed in 8559d48da: the profile's largest entry is positive; 3141138ef tests it |
| 8 | A zero spread, an empty pool, no control window, an empty time array, -0.0, a self-test inequality | Fixed in 8559d48da |
| 8b | Two printed values lie within 2e-4 of a rounding boundary | Boundary: stated under Limits |
| 9 | The three nulls break their exchangeability assumptions | Boundary: stated with the reader's figures; the false-alarm counts carry the level |
| 10 | The self-test accepts wrong tails, segment ends and track indexing | Fixed in 8559d48da |
| 11 | The four-sample and 3.0 day runs keep the edge component | Fixed in 8559d48da: ten such runs in `edges.json` |
| 12 | Conjectures: a frame-level residual in sector 104; a low-rank edge basis as an estimator | Boundary: the first is the stated hypothesis; the second needs a prediction on unread sectors |

## Second pass: opencode (DeepSeek v4.1 Flash, high) on 8559d48da, verdict "fix first"

| # | Finding | Disposition |
|---|---|---|
| 1 | Two exchange p values in the prose are stale (0.0093, 0.0020) | Fixed in 3141138ef |
| 2 | `runs_with_seven_edge_bins` counts runs across gaps (0.36 and 0.21) | Fixed in 3141138ef: runs inside one segment, 0.25 and 0.16 |
| 3 | `sign_tails()` is exact only up to its relative tolerance | Fixed in 3141138ef: the docstring and the results state the tolerance; the self-test holds a block of 1e-11 |
| 4 | The self-test accepts unit variances, a miscounted edge mask, unequal blocks, a flipped profile and a tail below the truth | Fixed in 3141138ef: each is checked, with a hand value of the scatter ratio and three refused inputs |
| 5 | Numbers without a key (72.23, 28 and 21, 207.6, 153.8, 9.7, 0.96) | Fixed in 3141138ef: all are keys of `edges.json`; the Huber weight and the block correlation stay attributed to the readers |
| 6 | "Inside every predicted range" is wider than the stored subset | Refuted: the sentence names four statistics, each a key of `heaviest_offset_bin` |
| 7 | The offset pairs of the contrast use plain shares | Refuted: the prediction defines the contrast on plain block sums, and a common part cancels in a difference |
| 8 | The edge variance is not rank one (0.36 to 0.89 remains at the edges) | Fixed in 3141138ef: key and sentence |
| 9 | Conjecture: loadings follow the offset geometry | Boundary: open, not scored here |

## Last local reader: the Advisor, on 3141138ef

The Advisor confirmed every disposition above and added six findings on the results page.

| # | Finding | Disposition |
|---|---|---|
| 1 | The exchange z restates the published calibration; only its tail p is new | Fixed: the page says so and names what BO-2 tested |
| 2 | The order under the contrast is unanswered in the prose | Fixed: sectors 59 and 73 change places |
| 3 | A failed EC-3 is read as support; sector 73 reads +0.19 outside its controls | Fixed: the reading is labeled post hoc and lists all four fields |
| 4 | "Refuted" for the four-sample reading is too strong | Fixed: "contradicted", with a four-sample run of sector 104 as the test |
| 5 | Edge bins are the minimum lag, so a one-sided background explains EC-1 as well | Fixed: both explanations stand, with the lag support of each heaviest bin |
| 6 | The prediction's calibration table quotes the first `spent.json` | Fixed: the page names the commits of the first writings |
