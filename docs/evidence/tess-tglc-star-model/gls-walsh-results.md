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
and 0.47), and G-W4 fails in sectors 19 and 59 and in the combination (4.90, 4.74 and 4.94, reverses inside
(-3, 3)), while sector 73 scores 1.60.

| Prediction | Outcome |
|---|---|
| G-W1: offset IVW scatter above 2 in every field | holds: 3.1 to 12.3; the IVW standard errors understate the scatter of the offset tracks by these factors (hypothesis: spatially correlated residual and shared background bins, which per-pixel variances omit) |
| G-W2: offset Walsh scatter above 1.5 in every field | holds: 2.2 to 5.0 |
| G-W3: ED138 calibrated forward above 3, reverse within (-3, 3), sectors 39 and 66 | holds: 10.08 and 8.63, reverses -1.20 and 0.58 |
| G-W4: 2010 WD81 calibrated forward below 3 in every sector and the combination | refuted: sector 19 scores 5.17 and sector 73 scores 3.36, each with its reverse inside (-3, 3); sector 59 (2.49) and the combination (2.68) stay below 3 |

The matched cleaner of tno2-forced-recovery.md gave partial-support forward scores of 1.42, 1.16 and 2.42 in the
same sectors, from `paired_contrast` over the same 84 offset tracks. The GLS calibrated score is a different
statistic over those tracks, so the two rank the pipelines on one null and leave the size of the gain unmeasured.
Hypothesis: the wider 1.5 to 5.0 day background window restores background support below the complete-support rate
limit of 2.67 pixels per day, and the inverse-variance patch weights add the rest; a GLS run with the 1.5 to 3.0 day
window, scored both ways, separates the two.

## The combination

The concatenated combination weights each bin by its inverse variance. Sector 59 carries forward standard errors 12.5
and 9.6 times smaller than sectors 19 and 73 (8.3e-8, 1.04e-6 and 7.9e-7) and amplitudes 13.7 and 7.0 times
smaller, so it holds 98 percent of the weight, and the combination scores 2.68, close to sector 59 alone. Its variance model
also understates its offset scatter most (12.3 times, against 3.9 and 4.2). Hypothesis: the amplitude scale of
sector 59 differs from the other two through the flux normalization of its frames or of its ePSF grid; the median
ePSF kernel sum and the flux unit of each sector's cube separate the candidates. A combination of per-sector calibrated scores,
(5.17 + 2.49 + 3.36) / sqrt(3) = 6.36, is a post hoc proposal from these same numbers (hypothesis): it needs a
prediction and fields outside these three sectors before it carries weight, and the ED138 sectors 12, 93 and 104
are the available controls.
