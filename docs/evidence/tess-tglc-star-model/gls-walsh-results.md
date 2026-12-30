# GLS-Walsh forced photometry along 2010 WD81: scores against PREDICTIONS-gls-walsh.md

Exploratory: sectors 19, 59 and 73 of 2010 WD81 carry the matched-cleaner scores of
[tno2-forced-recovery.md](tno2-forced-recovery.md), so every outcome here concerns spent sectors and none is a
confirmatory detection. [PREDICTIONS-gls-walsh.md](PREDICTIONS-gls-walsh.md) was committed (4f21defa0) before the
run, which used gls_forced_recovery.py at that commit on the compute workstation (2026-12-19, 19:49 to 20:06 UTC,
`a5-run gls-walsh 16 --lease workstation`).

## Tables

[gls-walsh/](gls-walsh/) holds one table per field: the forward track, 84 offset tracks 8 to 48 pixels to each side
of the path and the time-reversed track, each with its IVW amplitude, standard error and S/N, its bin count and its
Walsh high-sequency S/N. `tno2-combined.tsv` concatenates the bins of the three sectors per track.
[scores.tsv](gls-walsh/scores.tsv) is the output of `gls_forced_recovery.py score` on those tables: the robust
scatter (1.4826 MAD) of the 84 offset S/N and the calibrated forward and reversed scores,
(S/N - median of the offset S/N) / scatter. Every track of every table has a finite S/N.

| Field | IVW offset scatter | IVW forward | IVW reverse | Walsh offset scatter | Walsh forward | Walsh reverse |
|---|---:|---:|---:|---:|---:|---:|
| ED138 39 | 3.14 | 10.08 | -1.20 | 3.66 | 7.59 | -1.09 |
| ED138 66 | 5.19 | 8.63 | 0.58 | 5.00 | 6.48 | 0.47 |
| 2010 WD81 19 | 3.92 | 5.17 | 0.04 | 3.17 | 4.90 | -0.01 |
| 2010 WD81 59 | 12.33 | 2.49 | 0.89 | 2.25 | 4.74 | 1.03 |
| 2010 WD81 73 | 4.20 | 3.36 | -0.49 | 3.53 | 1.60 | -0.63 |
| 2010 WD81 combined | 12.54 | 2.68 | 0.87 | 4.75 | 4.94 | 1.00 |

## Outcomes

PREDICTIONS-gls-walsh.md defines both statistics and states G-W3 and G-W4 for "the calibrated forward score"
without naming one; the table reads them on the IVW score, the first statistic the predictions define. The Walsh
column gives the same overall verdicts with a different sector pattern: G-W3 holds (7.59 and 6.48, reverses -1.09
and 0.47), and G-W4 fails in sectors 19 and 59 (4.90 and 4.74, reverses inside (-3, 3)), while sector 73 scores 1.60; the
combination (4.94) is void.

| Prediction | Outcome |
|---|---|
| G-W1: offset IVW scatter above 2 in every field | holds: 3.1 to 12.5; the IVW standard errors understate the scatter of the offset tracks by these factors (hypothesis: spatially correlated residual and shared background bins, which per-pixel variances omit) |
| G-W2: offset Walsh scatter above 1.5 in every field | holds: 2.2 to 5.0 |
| G-W3: ED138 calibrated forward above 3, reverse within (-3, 3), sectors 39 and 66 | holds: 10.08 and 8.63, reverses -1.20 and 0.58 |
| G-W4: 2010 WD81 calibrated forward below 3 in every sector and the combination | refuted: sector 19 scores 5.17 and sector 73 scores 3.36, each with its reverse inside (-3, 3); sector 59 (2.49) stays below 3; the combination (2.68) is void, its sectors mixing amplitude units |

The matched cleaner of tno2-forced-recovery.md gave partial-support forward scores of 1.42, 1.16 and 2.42 in the
same sectors, from `paired_contrast` over the same 84 offset tracks. The GLS calibrated score is a different
statistic over those tracks, so the two rank the pipelines on one null and leave the size of the gain unmeasured.
Hypothesis: the wider 1.5 to 5.0 day background window restores background support below the complete-support rate
limit of 2.67 pixels per day, and the inverse-variance patch weights add the rest; a GLS run with the 1.5 to 3.0 day
window, scored both ways, separates the two ([PREDICTIONS-gls-window.md](PREDICTIONS-gls-window.md)); the
[window ablation](gls-window-results.md) keeps both sectors above 3 at the narrower window and finds gap-edge bins
inside the sector 73 score.

## The tail of the offset null

The calibrated score divides by a MAD scale, which a heavy tail of the offset null leaves small. The largest offset
score of each field and the number of offset tracks whose S/N reaches the forward S/N (columns `*_offset_max` and
`*_offsets_at_or_above` of scores.tsv) read that tail directly:

| Field | IVW forward | largest IVW offset | offsets at or above | Walsh forward | largest Walsh offset | offsets at or above |
|---|---:|---:|---:|---:|---:|---:|
| ED138 39 | 10.08 | 3.98 | 0 | 7.59 | 4.02 | 0 |
| ED138 66 | 8.63 | 3.21 | 0 | 6.48 | 3.03 | 0 |
| 2010 WD81 19 | 5.17 | 6.51 | 1 | 4.90 | 3.05 | 0 |
| 2010 WD81 59 | 2.49 | 2.74 | 1 | 4.74 | 8.28 | 3 |
| 2010 WD81 73 | 3.36 | 3.38 | 1 | 1.60 | 3.57 | 5 |
| 2010 WD81 combined | 2.68 | 2.68 | 1 | 4.94 | 3.48 | 0 |

ED138 tops all 84 offsets on both statistics in both sectors. 2010 WD81 tops them only on the Walsh statistic in
sector 19 and in the void combination, which reuses sector 19's 165 bins; on the IVW statistic an offset track reaches or
passes it in every table, and in sector 19 one offset scores 6.51 against the forward 5.17. A rank of 1 in 85 is a
one-sided p-value of 1/85 only for exchangeable tracks, and these two cells were read from 8 (two statistics, four
tables), which bounds the smaller p-value at 8/85, about 0.09, before any allowance for the shared bins. The 84 offsets also
sample one curve at 40/41 px spacing inside an 11 px patch; offsets at least 11 px apart number about eight, which
bounds a rank-1 p-value near 1/9 per cell. The offset
tracks show no S/N trend with distance from the path (Spearman rank correlation between -0.14 and 0.19 in every table,
`gls-walsh/null-trend.tsv`),
which leaves exchangeability open rather than shown. The refutation of G-W4 holds by its pre-registered threshold;
the rank readings do not separate 2010 WD81 from its offset null in these spent sectors.

The sector 59 offset null is biased: its offset tracks' raw IVW S/N has median -11.5 within 16 px of the path and
-12.6 beyond 32 px, against medians between -1.6 and 0.1 elsewhere, and the Walsh medians are -2.7 and -3.1. A low-sequency drift does not explain
it: the offset tracks' Walsh drift ratio is lowest in sector 59 (median 1.42, against 1.78 and 1.67;
`gls-walsh/drift-ratio.tsv`). Hypothesis: a
residual constant along each track, which enters the IVW sum and cancels in every Walsh control; the median residual
flux in each sector's background annulus is its test (review record,
docs/archive/reviews/tno2-gls-walsh-optimizer/record.md).

## The combination

The concatenated combination is void: its three sectors do not share an amplitude unit. `gls_track_amplitudes`
samples the fitted 23x23 ePSF grid as its kernel without normalizing it, and the grid of sector 59 sums to 15.8 and
8.6 times the grids of sectors 19 and 73 (2.87e6, 1.82e5 and 3.35e5; `gls-walsh/flux-scale.tsv`, from
`gls_forced_recovery.py fluxscale`). The forward amplitude times the grid sum agrees within 23 percent across the
three sectors (3.72, 4.28 and 3.49), and the median science-pixel flux of the cubes agrees within 3 percent (235 to
241), so the amplitude ratios of 13.7 and 7.0 come from the grid normalization, as predicted in the review record
before the run. Inverse-variance weights scale with the square of that factor, which gave sector 59 its 98 percent of
the weight; the combination's scores (IVW 2.68, Walsh 4.94) are reported in the tables only as computed and carry no
verdict. A combination needs either a unit-normalized kernel or a combination of per-sector calibrated scores; the
latter, (5.17 + 2.49 + 3.36) / sqrt(3) = 6.36, is a post hoc proposal from these same numbers (hypothesis) that needs
a prediction and fields outside these three sectors, and the ED138 sectors 12, 93 and 104 are the available controls.

Each per-sector S/N is unit-free, so the grid normalization leaves every per-sector score unchanged. The sector 59
offset scatter (12.3 times its formal error, against 3.9 and 4.2) and its negative offset bias stay open (hypothesis:
a residual constant along each track);
[annulus-residual-results.md](annulus-residual-results.md) refutes its annulus-pedestal form, and
[post-gap-carrier-results.md](post-gap-carrier-results.md) traces the bias, as an exploratory finding, to strap
columns beside the track after each orbit gap.
