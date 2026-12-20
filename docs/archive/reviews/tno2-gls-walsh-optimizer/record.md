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

The relative floor bounds a pixel's weight at 1e6 times the patch's median weight; a pixel with one finite
background sample on each side, the least that `gls_matched_patch` admits, can still reach that bound. A minimum-sample rule is open work (boundary of Savant 4).

## Further readers (owner, 2026-12-19: vibe, grok, a free Nemotron, free Muse and free DeepSeek, as available)

One brief (docs/local/reviews/tno2-gls-walsh-optimizer/final/brief.md, ignored) at head ac96bb528. vibe ran
`zai-glm-5-3-flash-vibe-free` interactively in tmux in the review sandbox; grok ran through `workspace/grok-review.sh`;
opencode ran `opencode/nemotron-3.5-lightning-free` after `opencode/nemotron-3.5-super-vl-free` refused. Muse and
DeepSeek did not run: the OpenCode Zen free limit refused both at 00:56 and 01:10 UTC on 2026-12-20.

| Reader | Finding | Disposition |
|---|---|---|
| Nemotron | Claims 1 to 7 hold | holds |
| Nemotron | The calibrated forward scores are about 1.32, 0.20 and 0.80, so G-W4 holds | refuted: the `ivw_forward` column of scores.tsv is already the calibrated score (5.17, 2.49, 3.36); the reader's values occur nowhere in the tree |
| vibe | Claims 1, 2, 5, 6 hold; 7 is consistent | holds |
| vibe | F1: `multisector_ivw_combine` carries none of the driver's guards | survives: it refuses a repeated result and states its order contract, since a result carries no times; tested |
| vibe | F2: the replay section still says two samples per side | survives: the earlier repair missed a line-wrapped sentence; restated |
| vibe | F3: `calibrated()` divides by an unchecked MAD scale | survives: a scale that is not finite and positive raises |
| vibe | F4: offset invariance holds in exact arithmetic; stored inputs at offset O carry rounding noise near eps * O | survives: the docstring states the scope (degenerate only while O stays below about N times the variation) |
| vibe | F5: the replay premise compares a per-bin variance with a per-pixel floor | survives as a note: the prediction was conservative; the per-pixel variances sit above the per-bin ones, so the old floor was further from binding than the premise said |
| vibe | F6: `kills_complete_support=False` is one-directional | boundary: the `self_exclusion_band` docstring states that sampled lags blank at least as many pixels |
| vibe | The 1/85 rank reading fails: offsets are not independent draws, two cells were selected from 8 looks, and the combination reuses sector 19's 165 bins | survives: the results record states the corrected bound (at most 8/85, about 0.09, over 8 looks) and the shared bins, and withdraws the separation reading |
| vibe | Proposed test: score each offset as the forward and count rank 1 | refuted as a test: within one table exactly one of 85 tracks holds rank 1, so the frequency is 1/85 by construction; exchangeability is the open question, read below |
| grok | Claims 1, 2, 4, 5, 6 hold; claim 3 fails for `multisector_ivw_combine` | survives, as vibe F1 |
| grok | The `empirical_snr` docstring describes recomputing details on a shifted signal; the code shifts the detail coefficients | survives: the docstring states the mechanism |
| grok | G-W1's range "3.1 to 12.3" omits the combined 12.535 | survives: 3.1 to 12.5, and 3 to 13 in the README |
| grok | The 84 offsets sample one curve at 40/41 px spacing inside an 11 px patch | survives: the results record bounds a rank-1 p-value near 1/9 per cell |
| grok | Proposed test: recount on an 11 px grid | refuted as a test: a subset of offsets cannot exceed the forward track more often than the full set, which reads zero |
| grok | Conjecture: the three sectors do not share a flux unit, and the combination's Walsh rank belongs to the join | open: the flux-scale check (median ePSF kernel sum and cube flux unit per sector) tests it; the scratch data stays for it (owner, 2026-12-19) |
| vibe | Conjecture: sector 59's offset null carries a smooth low-sequency residual that the IVW S/N reads and the high-sequency Walsh S/N rejects | open, tested below |

### Exchangeability and the sector 59 null (measured from the committed tables)

`gls_forced_recovery.py nulltrend` writes `gls-walsh/null-trend.tsv`. The raw offset S/N shows no trend with distance
from the track: the Spearman rank correlation of S/N with |offset| lies between -0.14 and 0.19 for both statistics in all
six tables. The sector 59 offsets are biased: their raw IVW S/N has median -11.5 within 16 px of the track and -12.6
beyond 32 px, against medians between -1.6 and 0.1 in the other four fields; the Walsh medians are -2.7 and -3.1. A residual that is constant along each track enters the IVW sum and
cancels in the Walsh controls under uniform weights (`walsh_hadamard_null_calibration` docstring), which matches the
pattern.

Prediction for the decisive test, written before it runs: `drift_ratio` (low-sequency over high-sequency control
scatter) per offset track, from the retained per-bin amplitudes of sectors 19, 59 and 73, has a median above 2 in
sector 59 and below 1.5 in sectors 19 and 73. Against: comparable medians across the three sectors, which returns the
cause to the flux-normalization hypothesis of the results record.

Result (workstation, on the retained per-bin amplitudes, 2026-12-20 01:18 UTC; `gls_forced_recovery.py drift` writes
the same values to `gls-walsh/drift-ratio.tsv`): the offset tracks' `drift_ratio` has median 1.78 (quartiles 1.38 and 2.86) in sector 19, 1.42 (1.12 and 1.75) in sector 59 and 1.67
(1.42 and 2.12) in sector 73. The prediction fails: sector 59 has the lowest median, so no low-sequency drift
concentrates there, and the conjecture as stated is refuted. Read after the result: a residual exactly constant along a
track enters `W[0]` alone and cancels in every control, low and high, so `drift_ratio` cannot see it, and the test
refutes a drifting residual only. A constant negative residual along the sector 59 tracks stays a hypothesis that fits
the sign pattern (IVW offset median about -11, Walsh about -3, their ratio near the factor by which the IVW standard
errors understate the scatter); the median residual flux in each sector's background annulus separates it from the
flux-normalization hypothesis.

### Flux-scale check of sector 59 (prediction, written before the run)

`gls_forced_recovery.py fluxscale` re-fits the star model of each sector (19, 59, 73) and prints its cadence count
and spacing, the sum and peak of the median 23x23 ePSF grid, the median science-pixel flux of the cube, and the
forward IVW amplitude times the grid sum. `gls_track_amplitudes` samples that grid as the kernel without
normalizing it, so the amplitude scales inversely with the grid.

Prediction: the grid sum of sector 59 exceeds that of sector 19 by a factor in (6.8, 27) and that of sector 73 by a
factor in (3.5, 14), the amplitude ratios 13.7 and 7.0 each within a factor 2, and the forward amplitude times the
grid sum agrees across the three sectors within a factor 2. Then the sectors do not share an amplitude unit, the
concatenated combination row is void, and renormalization waits for a later change. Against: grid sums within a
factor 1.5 of each other, which moves the cause to the cube flux (median science-pixel flux and cadence) printed
beside them.

Result (workstation, unit a5-gls-fluxscale3, 2026-12-20 01:41 UTC; `gls-walsh/flux-scale.tsv`): grid sums 1.82e5,
2.87e6 and 3.35e5 for sectors 19, 59 and 73, ratios 15.8 and 8.6; forward amplitude times grid sum 3.72, 4.28 and
3.49; median science-pixel flux 235, 239 and 241; 190, 201 and 156 bins of 0.125 d. The prediction holds on all three
counts: the combination row is void, and the per-sector scores stand. The grid normalization explains the amplitude
scale and leaves the sector 59 offset scatter and bias, which are unit-free, open.

## agy repair pass (gemini-4-neon-low, diff ac96bb528..babbc8381)

| Finding | Disposition |
|---|---|
| Claims 1 to 3 and 5 to 7 (combine guard, score-scale guard, detector docstring, unit chain of the void combination, rank bounds, prediction order) | hold (proved by the reader) |
| `nulltrend` breaks the 42 pairs of tied |offset| by array order, which is not Spearman's coefficient | survives: ties take their average rank (`scipy.stats.rankdata`); the regenerated table moves no value by more than 0.002 |

## Advisor

| Round | Item | Disposition |
|---|---|---|
| 1 | A replay prediction precedes the replay result | done: c99bd8984 before the result |
| 1 | The variance floor's sample-count boundary | survives: one finite sample per side, stated; a minimum-sample rule is open |
| 1 | The repair diff 8423523d9..ca7718680 needs a reader | done: the first agy repair pass |
| 1 | The tail of the offset null | done: the tail columns and section (ca7718680) |
| 1 | The kernel-sum caveat of the combination | superseded: the flux-scale check measured it, and the combination is void |
| 1 | The detector docstring names a constant of another module | survives: dd1bd9ac4 |
| 2 | Null-trend and drift numbers came from unretained snippets | survives: `nulltrend` and `drift` write `gls-walsh/null-trend.tsv` and `drift-ratio.tsv`, which the records quote |
| 2 | The flux-scale check is named in three records and unrun | done: prediction 638f650c7, result babbc8381 |
| 2 | The worker cap is undocumented | survives: the driver docstring states it |
| 2 | The repair diff needs one short read | done: the agy pass above |
| 2 | Draft checks may be absent | refuted: `pr.yml` runs on `pull_request` for drafts; the absence was a cancelled run between pushes |

