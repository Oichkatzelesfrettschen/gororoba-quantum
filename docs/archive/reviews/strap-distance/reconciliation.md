# Reconciliation: strap distance predictions and their scores

Change: [PREDICTIONS-strap-distance.md](../../../evidence/tess-tglc-star-model/PREDICTIONS-strap-distance.md),
[strap_distance.py](../../../evidence/tess-tglc-star-model/strap_distance.py), the one-sided raw profile of
`post_gap_patches.py`, and [strap-distance-results.md](../../../evidence/tess-tglc-star-model/strap-distance-results.md).
Tier T3. The prediction file keeps the bytes of 0cf3c484d; a miscount in it is corrected in the results.

## agy (gemini-neon-high) on 2e7cecca6, "fix first"

| # | Finding | Disposition |
|---|---|---|
| 1 | `ruff format` and `ruff check` fail on strap_distance.py (long lines, an unused name, zip handles left open); the lint lane does not list the file | Fixed: formatted, the handles closed in a `with` |
| 2 | The self-test accepts `any` for `all` in both clauses of `score`, a dropped `abs`, a neighborhood of 0, the maximum for the median over bins, one column for the median over columns, and moved thresholds; `window_rows` is untested; `score` trusts the stored bias | Fixed: cases with two windows per clause, negative and near-limit shares, uneven bins, a spiked column, a wing, the level at its limit, a synthetic field through `window_rows`, and `score` recomputes the bias. Seventeen mutants fail the self-test: the six named, `HIGH_LEVEL` 35, `QUIET` 0.07, `VISIBLE` (0.01, 0.25), `DISTANCE` 7.7, `BIAS` 0.45, the window one bin late, the first distance for the least, the collateral offset by one, a bin before the gap scored, the band without its upper limit, the level limit exclusive |
| 3 | Two figures do not tie: 17.3 for 17.05, 0.036 for 0.035 | Fixed |
| 4 | 468 of 2048 columns lie within 7.5 of a listed column, where the prediction says 486; the two windows of sector 12 share two bins and are one draw | Fixed in the results; the prediction keeps its bytes |
| 5 | `PATTERN` assumes the profile starts at column 40; skipped bins are uncounted; `placement` omits the reader's disconnected-tile check; `frame` verifies no digest | Fixed: the pattern is in square columns and checked against the profile, `skipped_bins` is recorded (the two records gain the key, empty), the check is added. Kept: the digests are not checked, as the results say |
| 6 | Tilted tracks shift the offset columns by 48 times the tilt: 2.1 columns in ED138 sector 12, 30 in sector 104 | Fixed: stated in the results |

Confirmed by the reader: the prediction file is unchanged since 0cf3c484d and the constants match it; `STRAPS`
equals the 116 entries of Table A.3; `window_rows` matches the windows of `bin_order.py`; the derivation of 7.5
columns holds against the sector 59 records, with -0.66 left at 7.96 columns.
