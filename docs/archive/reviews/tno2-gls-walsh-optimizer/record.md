# Review record: GLS patch photometry, dyadic detector and GLS-Walsh scores (PR 1311)

Tier T3 (over 300 lines, hard numerics). Readers on one brief (docs/local/briefs/tno2-gls-walsh-optimizer.md,
ignored): agy on gemini-4-neon-low read head 8423523d9; opencode-go/subq-savant-1.4-free read head a56c25998 with its
shell refused, from the working tree; a peer session measured the dyadic detector at 445996d94 on the compute
workstation; the Advisor reads last. The hosted Codex round is omitted (owner, 2026-12-18; Codex usage spent until
2026-12-21).

## Peer measurement of the dyadic detector

| Finding | Disposition |
|---|---|
| The absolute `degenerate_atol = 1e-11` makes the detector depend on data units: a 1e-12 rescale drops four live octaves, and a noiseless drift at a 1e5 offset passes the guard with a rounding S/N of 6.2e8 | survives: the signal is centred on its median and every floor is relative (`degenerate_rtol * eps * N * max|x - median(x)|`); a test holds the transit fixture's S/N at 1e-12, 1 and 1e8 and flags the offset drift degenerate |
| The Schur identity holds and the empirical null is calibrated on white noise | holds |
| `nominal_snr` spreads below one on white noise | survives as a docstring sentence without the unretained trial counts (Savant 7) |

## agy (gemini-4-neon-low)

| Finding | Disposition |
|---|---|
| `_stack` discards the bins of a track too sparse for the Walsh step | survives: the driver calls `gls_track_amplitudes` and `summary` reports each statistic alone |
| The record misstates why sector 59 dominates the combination | survives: its standard errors are 12.5 and 9.6 times smaller, so it holds 98 percent of the weight |
| G-W3 and G-W4 do not name the IVW or Walsh score | survives: the record reads both and states where their sector patterns differ |
| `nan_tracks` counts the IVW column only | survives: it counts a NaN in either statistic |
| `gls_track_stack` does not check time order | survives: `gls_track_amplitudes` requires strictly increasing finite times |
| Claims 1 to 6 (GLS algebra, stacking, annihilation and scale invariance, infimum, score formula, pre-run commit) | hold (proved by the reader) |

## Savant (opencode-go/subq-savant-1.4-free)

| Finding | Disposition |
|---|---|
| 1. "The Walsh column gives the same verdicts" holds only for the overall verdicts | survives: restated |
| 2. "About 13 times smaller" holds for sector 19 only | survives: 12.5 and 9.6 (standard errors), 13.7 and 7.0 (amplitudes) |
| 3. The cause of the understated scatter is stated flat | survives: marked hypothesis |
| 4. The absolute pixel variance floor 1e-12 | survives: the floor is 1e-6 times the patch's median positive variance, and a patch with none returns None |
| 5. `combine` trusts sector order and uniqueness | survives: a repeated sector or unordered times stop the driver |
| 6. Tests miss the GLS variance entry and PVI unit invariance | survives: both tested; the "beats unweighted S/N by 3x" assertion compares a Walsh S/N with an OLS standard error of the mean, which the test names as its baseline (boundary) |
| 7. An unretained measurement in a docstring | survives: numbers removed |
| Claims 1 to 5 hold; claim 6 unverifiable without git | holds; agy verified the commit order |

## agy repair pass (gemini-4-neon-low, diff 8423523d9..ca7718680)

| Finding | Disposition |
|---|---|
| Claims 1 to 7 (relative floor, combine guard, time-order guard, GLS variance test, PVI invariance test, tail table, prediction order) | hold (proved by the reader) |
| The record says two background samples per side; the code admits one per side | survives: restated |
| `variance_floor` is not checked positive | survives: a non-finite or non-positive floor raises |

## Replay

The retained tables in docs/evidence/tess-tglc-star-model/gls-walsh/ come from the driver at 4f21defa0, and the
G-W verdicts stand on them. The replay runs the same fields at 93396d9b6, whose pixel variance floor changed after
those scores were read, so it measures a revised estimator and adds a second table beside the first.

Prediction, written before any replay output is read: the ED138 39 and 66 rows and the 2010 WD81 19 and 73 rows
change by less than 1e-6 relative, since their per-bin variances (SE^2 x bins about 1.8e-10 and 7e-11 in sectors 19
and 73) sit far above the old absolute floor of 1e-12; the sector 59 rows can move, since its per-bin variance (about
1.2e-12) sits at that floor's magnitude, and a move there means the old floor set sector 59's weights. Against: a
change above 1e-6 relative in any of the four other fields. A G-W verdict changes only if a calibrated score crosses 3.

Result (workstation, code at 93396d9b6, 2026-12-19 20:55 to 23:00 UTC; sectors 59 and 73 and the combination ran with
`GOROROBA_WORKERS=12` after two cgroup OOM kills at the 16 GiB cap with 32 workers): all six tables equal the committed
tables entry for entry, a maximum relative change of 0 in each. The four fixed fields match the prediction. Sector 59
did not move either, so neither the old absolute floor nor the relative floor binds a pixel in these fields, and the
sector 59 weight paragraph of the results record stands.

The relative floor bounds a pixel's weight at 1e6 times the patch's median weight; a pixel with two background
samples per side can still reach that bound. A minimum-sample rule is open work (boundary of Savant 4).
