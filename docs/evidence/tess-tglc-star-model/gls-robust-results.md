# Results: Huber M-estimate of the per-bin GLS amplitudes

Scored against [PREDICTIONS-robust-amplitude.md](PREDICTIONS-robust-amplitude.md), committed before any robust
score existed. Command: `gls_forced_recovery.py robust NPZ...` at commit 690f2d81e on the compute workstation, over
the retained per-bin amplitudes and variances (`gls.npz`, `gls-tmax3.npz`) of each field.
[gls-robust/spent.tsv](gls-robust/spent.tsv) holds the eight spent runs and
[gls-robust/heldout.tsv](gls-robust/heldout.tsv) the held-out ED138 sectors.

## Spent fields (calibrated scores, IVW then Huber)

| Run | null scatter | forward | reverse |
|---|---|---|---|
| ED138 39, 5.0 d | 3.143 -> 1.681 | 10.076 -> 14.718 | -1.204 -> -1.641 |
| ED138 66, 5.0 d | 5.186 -> 2.388 | 8.631 -> 13.695 | 0.579 -> 0.637 |
| ED138 66, 3.0 d | 2.402 -> 1.310 | 20.517 -> 22.069 | 4.055 -> 2.251 |
| 2010 WD81 19, 5.0 d | 3.916 -> 1.841 | 5.171 -> 9.889 | 0.037 -> -0.445 |
| 2010 WD81 59, 5.0 d | 12.328 -> 2.200 | 2.489 -> 5.889 | 0.890 -> -0.302 |
| 2010 WD81 73, 5.0 d | 4.195 -> 2.050 | 3.358 -> 5.417 | -0.485 -> 0.745 |
| 2010 WD81 19, 3.0 d | 4.922 -> 2.143 | 4.506 -> 8.964 | 0.508 -> 0.121 |
| 2010 WD81 73, 3.0 d | 3.967 -> 1.608 | 4.487 -> 7.256 | -0.093 -> 0.759 |

## Held-out ED138 sectors

| Sector | IVW forward | IVW reverse | Huber forward | Huber reverse |
|---|---|---|---|---|
| 12 | 4.565 | -1.410 | 6.681 | -0.635 |
| 93 | skip: the 140 pixel square leaves the science pixels (`ed138 ... 93` exits 1 with that message) | | | |
| 104 | 15.623 | -0.488 | 13.168 | 0.058 |

## Verdicts

| Prediction | Result | Verdict |
|---|---|---|
| RB-1: robust offset scatter at least 30 percent below IVW in 4 of 5 fields | 46 to 82 percent below in all 5 fields at 5.0 days | holds |
| RB-2: ED138 39 and 66 forward above 3 and at least 0.9 of IVW, reverse inside (-3, 3) | 14.72 and 13.70 forward (1.46 and 1.59 of IVW), reverses -1.64 and 0.64 | holds |
| RB-3: 2010 WD81 sectors 19 and 73 above 5.17 and 3.36 | 9.89 and 5.42 | holds |
| RB-4: ED138 66 reverse at 3.0 days inside (-3, 3) | 2.25 (IVW 4.06) | holds |
| RB-5a: held-out robust forward above 3 with reverse inside (-3, 3) in 2 of 3 sectors | 2 of the 2 measurable sectors | holds |
| RB-5b: held-out robust at least IVW in 2 of 3 sectors | sector 12 yes (6.68 against 4.57); sector 104 no (13.17 against 15.62) | fails |

## Reading

The Huber estimate removes most of the heavy-tail inflation of the offset null: the scatter of the offset S/N, which
measures how far the formal error understates the real one, falls from 2.4 to 12.3 to 1.3 to 2.6. Every forward score
of the spent fields rises, and every reverse stays inside (-3, 3). Against the published S/N of Han et al.
(arXiv:2611.18452; 10.1/10.3, 9.7/10.6 and 8.8/9.5 in sectors 19, 59 and 73), the robust scores reach 96 to 98
percent in sector 19 and 56 to 62 percent in sectors 59 and 73, against 26 to 51 percent for IVW.

RB-5b fails in sector 104, where IVW scores 15.62 and Huber 13.17 (0.84 of IVW). At a Gaussian the Huber estimate
at c = 1.345 has 95 percent efficiency, which raises its standard error by sqrt(1 / 0.95) = 1.026, so efficiency
alone explains under 3 of the 16 percent. A tested and refuted hypothesis: a bright source clips its own bins. The
fraction of bins with |x| > c on the forward track is 0.207 in sector 104 against an offset median of 0.226 (90th
percentile 0.262), and 0.122, 0.224 and 0.246 in sectors 12, 39 and 66 against offset medians of 0.244, 0.238 and
0.236 (`gls_forced_recovery.py clipfrac` on the retained `gls.npz`). [The two parts of
the score](gls-robust/score-split.tsv) (`gls-robust/score_split.py`), in one flux unit for both estimates, are 0.620 for
the signal and 1.361 for the scatter; their product is the whole ratio, 0.844, and as changes they do not add up (-0.380
and +0.361 against -0.156). In sectors 12, 39 and 66 the signal keeps 0.97 to 1.06 and the scatter alone gains. The
signal part of sector 104 is no loss of source flux: the last bin before the orbit gap holds 0.357 of the weighted sum
of the plain estimate and raises it ([bin order](bin-order-results.md)). Without that bin the signal part is 0.948 and the scatter part falls
to 0.982, so the ratio is 0.931 in this unit (15.92 against 17.10); the published kind of score, on the S/N, turns to
13.99 for Huber against 13.46. The bin accounts for the whole loss on the S/N and for just over half of it in flux. The
two kinds also differ elsewhere: 1.306 and 1.474 here in sectors 39 and 66, against 1.461 and 1.587 published.
The claim that survives is narrower: Huber dominates where the per-bin residuals are heavy-tailed (all eight spent runs
and sector 12), and reads 16 percent lower in sector 104, where one bin of the source's own track lifts the plain score.
A per-field choice between the estimators would need its own prediction,
since selecting the larger score after the fact inflates it.

Evidence class: measured on retained inputs; the held-out sectors were run after the prediction.
