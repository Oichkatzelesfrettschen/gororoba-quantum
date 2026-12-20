# GLS background-window ablation: results

Exploratory, on spent sectors. Predictions: [PREDICTIONS-gls-window.md](PREDICTIONS-gls-window.md), committed at
5e76c7960 before the run. The run used `gls_forced_recovery.py tno2 OUT SECTOR 3` and `ed138 CONTROLS SECTOR 3` at that
commit on the compute workstation (2026-12-20 02:22 to 02:32 UTC, `GOROROBA_WORKERS=12`). Tables:
`gls-window/*.tsv`; scores: `gls-window/scores.tsv` (`score`); per-bin shares: `gls-window/*-contrib.tsv`
(`contrib`). Times are UTC. The 5.0 day baseline is `gls-walsh/`.

| Field | Forward bins 5.0 / 3.0 | IVW forward 5.0 / 3.0 | IVW reverse 3.0 | IVW null scatter 5.0 / 3.0 | Walsh forward 3.0 |
|---|---|---|---|---|---|
| ED138 sector 39 | 143 / 143 | 10.08 / 8.65 | -0.63 | 3.14 / 4.44 | 9.20 |
| ED138 sector 66 | 142 / 118 | 8.63 / 20.52 | 4.06 | 5.19 / 2.40 | 19.11 |
| 2010 WD81 sector 19 | 165 / 163 | 5.17 / 4.51 | 0.51 | 3.92 / 4.92 | 4.56 |
| 2010 WD81 sector 59 | 175 / 175 | 2.49 / 2.43 | 0.25 | 12.33 / 12.58 | 3.35 |
| 2010 WD81 sector 73 | 112 / 112 | 3.36 / 4.49 | -0.09 | 4.20 / 3.97 | 2.85 |

| Prediction | Verdict |
|---|---|
| GW-1: forward bins at 3.0 days at most those at 5.0 | holds in all five fields |
| GW-2: ED138 forward above 5, each reverse inside (-3, 3) | fails: both forwards hold (8.65 and 20.52), and the sector 66 reverse scores 4.06 through one gap-edge bin (below) |
| GW-3: 2010 WD81 forward in sectors 19 and 73 below 3 (window) or both above 3 (weights) | both above 3 (4.51 and 4.49): read literally, the weights carry the gain; the window also sets the weights, and gap-edge bins carry part of sector 73 (below) |

## Gap-edge bins (diagnostic after the result)

One bin carries 5.50 of the sector 66 reverse track's raw S/N of 10.13 at 3.0 days: the last bin before the 2.93 day
orbit gap (2.855 days before mid-sector; `gls-window/ed138-66-contrib.tsv`). Of its later lags of 1.5 to 3.0 days, only
the first cadence after the gap (+0.077 days, lag 2.93 days) lies outside the gap, and that cadence is what admits
the bin. Its variance, estimated from samples crowded onto the earlier side, is 0.23 times the track median; at 5.0
days the same bin has 1.48 times the median and a share of 0.41. The object does not raise the reverse score: at the
first cadence after the gap the reversed path passes within about half a pixel of ED138, and that bin's share is
-0.47 (bin S/N -10.6), with the bins within 0.5 day after the gap negative at 5.0 days as well. Inference: the
mechanism is the open minimum-sample defect of `gls_matched_patch`, which admits a pixel with one finite background
sample per side; per-pixel sample counts are not retained, so the count at this bin is read from the geometry, not
measured.

The ED138 sector 66 forward score of 20.52 is mostly a change of null scale: its raw S/N moves from 44.05 to 49.67
while the offset scatter falls from 5.19 to 2.40, and its largest single-bin share is 2.07 of 49.67.

The window sets the background support and the per-pixel variances together, so GW-3 separates the two mechanisms
only partly: in sector 73 the valid bin set is the same at both windows, and its move from 3.36 to 4.49 is a change
of weights and null alone. The 2010 WD81 forward tracks split on the gap-edge defect. In sector 19, whose gap is 1.6
days, the largest single-bin share is 0.62 of 21.3 at 3.0 days and 0.56 of 19.7 at 5.0 days. In sector 73 the
largest shares cluster 1.6 to 2.7 days after the end of its 6.4 day gap, in bins whose variance is 0.04 to 0.24
times the median, at both windows: four of the five largest shares at 3.0 days (3.99 of 18.7) and all five at 5.0
days (3.80 of 13.1). The offset tracks share low variances in that stretch (`gls-window/gap-variance.tsv`, from `gapvar`: median
0.42 and 0.35 of each track's median at 3.0 and 5.0 days, over +8.5 to +9.8 days), so the calibrated null carries
part of the gap-edge weighting; the forward's 0.25 and 0.15 sit below the offsets' lower quartile (0.29 and 0.25).
The sector 73 scores of 3.36 and 4.49 thus concentrate on a few gap-edge bins whose variance is low for every track
and lowest for the forward (hypothesis: underestimated variance, not flux). Sector 19 is the one 2010 WD81 field whose score these diagnostics do not trace
to gap-edge bins, and one of its 84 offset tracks still scores above it at both windows (IVW offset maximum 5.80
against 4.51, and 6.51 against 5.17). A minimum-sample rule, a gap-aware variance, and the size of the 1e-6 variance
floor each need their own prediction.
