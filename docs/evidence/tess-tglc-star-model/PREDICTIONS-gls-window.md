# Predictions: GLS background-window ablation (1.5 to 3.0 days)

Written 2026-12-20 before any run at the narrower window. Exploratory: the sectors are spent, since every earlier
statistic on them has been read.

## Question

[gls-walsh-results.md](gls-walsh-results.md) attributes the GLS calibrated scores of 2010 WD81 to two mechanisms: the
1.5 to 5.0 day background window, which restores background support below the complete-support rate limit of 2.67
pixels per day, and the inverse-variance patch weights. A rerun with lags of 1.5 to 3.0 days, the matched cleaner's
window, keeps the weights and removes the added support, so it separates the two.

## Inputs and procedure

- Code: `gls_forced_recovery.py` at the commit that adds this file; `tno2 OUT SECTOR 3` and `ed138 CONTROLS SECTOR 3`
  write `gls-tmax3.npz` and `gls-tmax3.tsv` beside the 5.0 day files, and `score` reads them.
- Fields: 2026 ED138 in sectors 39 and 66 (known-answer controls) and 2010 WD81 in sectors 19, 59 and 73, on the
  retained inputs of the 5.0 day run (`gls-walsh/`). No combination is formed (the sectors mix amplitude units).
- Baseline: the 5.0 day calibrated IVW forward scores 10.08 and 8.63 (ED138) and 5.17, 2.49 and 3.36 (2010 WD81),
  from `gls-walsh/scores.tsv`.

## Predictions

- **GW-1 (support).** The forward track's valid-bin count at 3.0 days is at most its count at 5.0 days in each of the
  five fields. Against: a larger count anywhere, which would mean the window enters the bin admission differently than
  the self-exclusion geometry says.
- **GW-2 (control).** ED138's calibrated IVW forward stays above 5 in sectors 39 and 66, each reverse inside (-3, 3).
  Against: either forward at or below 5, which charges the narrow window with a loss on a known object as well.
- **GW-3 (decisive).** If the window carries the gain, 2010 WD81's calibrated IVW forward falls below 3 in both
  sectors 19 and 73; if the weights carry it, both stay above 3. One above and one below separates neither mechanism.
  The Walsh column is reported beside it and decides nothing.
