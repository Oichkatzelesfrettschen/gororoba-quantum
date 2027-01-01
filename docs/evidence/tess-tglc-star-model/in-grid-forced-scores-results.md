# In-grid forced scores: results

Results of [PREDICTIONS-in-grid-forced-scores.md](PREDICTIONS-in-grid-forced-scores.md) with its amendments, committed before any score. The
[scorer](in_grid_forced_scores.py) writes [forced-scores.tsv](in-grid-forced-scores/forced-scores.tsv) (27 bodies, 15 on CCD 3 and 12 on
CCD 4), [summary.txt](in-grid-forced-scores/summary.txt) and the earlier [FS-1 pass](in-grid-forced-scores/fs1-summary.txt). Evidence class:
measured on the retained sector 19 camera 1 binned cubes (CCD 3 under V4, CCD 4 under stage 3 V2k30), replayed through the stage 3
code of [blind_search_ccd.py](blind_search_ccd.py) on a GPU; the null seeds are ANU QRNG values 30812 (index 512, CCD 3) and 36583 (index 513,
CCD 4) of draw-2026-12-21T200802Z.json.

## Review finding before merge

The local review found that the null exclusion dropped slow-body positions just outside the frame, admitting frame pixels within 10 px of them; the fix pads the exclusion grid ([reconciliation](../../archive/reviews/in-grid-forced-scores/reconciliation.md)). The verdicts below were computed before the fix. The rerun on the fixed exclusion ([record](in-grid-forced-scores-rerun-record.md), written before it; [outputs](in-grid-forced-scores/fixed-exclusion/forced-scores.tsv), [summary](in-grid-forced-scores/fixed-exclusion/summary.txt)) drew fresh null pools from QRNG values 15515 (index 516, CCD 3) and 53068 (index 517, CCD 4) and leaves every verdict as it stands:
- FS-1 to FS-3: every score column of the 27 rows reproduces to the printed precision, inside the recorded 1e-4.
- The admitted fraction falls by 1e-4 in 7 rows and holds in 20, as recorded: the padded exclusion removes edge pixels.
- FS-4 by its rule: 2 of 3 deep bodies hold and 1 is inconclusive, with p of 0.002997, 0.000999 and 0.017982 against 0.004995, 0.000999 and 0.023976. 0 of 12 faint bodies reach p at or below 0.01; the smallest are 0.260 for (2004 VG131) and 0.280 for (2004 UE10).
- The record's bound on each p move, 1/sqrt(1000) = 0.032, fails as recorded for 6 of 54 values (p and p_nearest), with the largest move 0.054 at (2004 VZ130). Read after the fact, the bound was the spread of one pool, while two independent pools of 1,000 differ with spread sqrt(2p(1 - p)/1000), 0.022 near p = 0.5. On that spread, 2 of 54 moves pass 2 sigma (about 2.5 expected) and the largest is 2.45 sigma.

## Verdicts

| Prediction | Verdict | Measured |
| --- | --- | --- |
| FS-1, control | holds | 4 of 4 replays match the table to 0.001 or better |
| FS-2, grid loss | fails | 26 of 27 bodies differ by at most 0.5; (2010 WD81) differs by 0.643 |
| FS-3, consistency | holds | 23 of 23 unrecovered bodies score below R at the nearest trial |
| FS-4, depth | inconclusive | 2 of 3 deep bodies hold, 1 inconclusive; 0 of 12 faint bodies reach p at or below 0.01 |

## FS-1: retained peak replay

The retained peak trial of each recovered body (the lattice trial nearest its `delta_au`, `v_east_au_day` and `v_north_au_day`, within
a relative velocity gap of 2.1e-7) scores, at its retained pixel, the table value:

| Body | Replay | Table peak |
| --- | --- | --- |
| 470443 (2007 XV50), CCD 3 V4 | 8.3526 | 8.3526 (8.353 in the recovered table) |
| (2010 WD81), CCD 4 | 10.7656 | 10.7656 (10.766) |
| 19521 Chaos, CCD 4 | 10.0296 | 10.0296 (10.030) |
| 84922 (2003 VS2), CCD 4 | 17.5179 | 17.5179 (17.518) |

The two non-recovered peaks replay too: 118228 (1996 TQ66) 5.7120 and (2018 RW137) 5.4700, equal to their tables. The CPU
shift-and-add of `tess.blind_search.shift_sum` agrees with the GPU stack to 8e-7 on every nearest-trial map. The control holds
with the amended tolerance of 0.01; the falsifier (any body off by more than 0.01) is not met.

Measurement, not a prediction: the nearest trial (smallest largest miss to the body's two-body track) scores 0.964 (470443),
0.955 (WD81), 0.999 (Chaos) and 0.951 (84922) of the retained peak, and 0.779 of (2018 RW137)'s. The retained peak is the largest over
trials and pixels, so the ratio sits at or below one.

## FS-2: exact track against nearest trial

The largest difference is 0.643, (2010 WD81): exact 10.925, nearest 10.282. The other 26 differ by 0.43 or less ((2010 VE253)
0.430, (2018 RW137) 0.375, 118228 0.340). The falsifier (one body above 0.5) is met, so the trial spacing costs more than 0.5 of
snr for one in-grid body. The record's premise (misses below 0.13 px) does not hold for the lattice: the nearest lattice trial misses the
body's track by 0.10 to 0.35 px at its largest bin, and by 1.25 px for (2010 VE253), the census's 1.04 px body. The census figure of
0.008 to 0.13 px is the continuous-velocity fit of the census, not a lattice trial.

## FS-3: unrecovered bodies against R

All 23 score below R at the nearest trial. The largest are 118228 (1996 TQ66) 5.712 against R_s = 6.047 (shell 1), (2018 RW137) 4.263
against 7.013, 681280 (2004 VV130) 3.451 against 6.047, 143991 3.274 and (2010 VE253) 3.214 against 7.013, and (2002 CX224) 2.925 against 6.502.

## FS-4: depth

| Body | Predicted | Exact | Ratio | p | Reading |
| --- | --- | --- | --- | --- | --- |
| 143991 (2003 YO179) | 9.7 | 3.353 | 0.346 | 0.004995 | holds |
| (2018 RW137) | 10.8 | 4.638 | 0.429 | 0.000999 | holds |
| 757460 (2003 UP292) | 7.9 | 2.773 | 0.351 | 0.023976 | inconclusive |

On the fixed exclusion the p values are 0.002997, 0.000999 and 0.017982 in the same order, and the readings stand.

The ratios lie inside the 0.25 to 0.85 range of the recovered bodies (0.27 to 0.80). 757460 has p between 0.01 and 0.05, which the
amendment reads as neither holding nor falsifying; no deep body has p above 0.05. Of the 12 bodies predicted at 2.5 or less, none reaches p
at or below 0.01 (the smallest is 0.255 for (2004 VG131) and 0.320 for (2004 UE10); the falsifier is 4 or more). Outside the tested
groups, 118228 (predicted 3.7, p 0.000999) and 681280 (predicted 4.2, p 0.004995) reach p at or below 0.01 without reaching R.

An injection-calibrated, per-core successor of the predicted score (FS-4 v2) narrows on this sector to an absolute-scale
calibration: [fs4-v2-scale-calibration.md](fs4-v2-scale-calibration.md).

## Null and admitted area

Each body's null is 1,000 admitted positions of its exact shift pattern on the same CCD (the first 1,000 finite scores of a pool of
1,300), drawn from one generator per CCD in table order. A position is admitted when the pattern stays 10 px from the track of every
slow-table body at every bin (29 CCD 3 and 24 CCD 4 bodies, all with elements). The admitted area is 0.988 to 0.990 of the CCD 3 frame
and 0.995 to 0.998 of the CCD 4 frame, and every body drew 1,000 finite scores. A 3 x 3 window clips at its 256-pixel core boundary.

## Departures from the record and the brief

- The t0 pixel of each body is the Horizons pixel of the census row, with the displacement from the elements. The two-body t0 position
  lies 1.9 to 4.3 px from that pixel for 23 of 27 bodies and 6.4 to 18.4 px for (2010 VE253), (2003 UF292), (2000 YD2) and (2000 YQ142);
  a window about the two-body pixel scored the nearest trials of three recovered bodies at 0.28 or less of the retained peak in a first
  FS-1 pass.
- The census `mismatch_px` is a continuous-velocity fit, so the nearest trial of the lattice is taken from the lattice itself.
- a5-run takes a memory cap (16 GB) in place of a thread count; the pool ran 6 workers and one CUDA process.
- **Trial sets of 2026-12-25 and before.** The pass behind these tables inverted all tracks of a distance in one call, and
  the search inverts each alone. The solver iterates a call until its slowest point has converged, so the two places
  differ by up to 6e-6 px. On CCD 3 that moved one shift by one pixel in 30 of 1,020,544 trial tracks, and on CCD 4 in 21
  of 1,019,520, every one of them within 4.1e-6 px of a half pixel. Since 2026-12-31 both invert the tracks the same way:
  on CCD 3 the two routes list the same 1,020,539 tracks in the same order on all 64 cores. The scores of exact tracks do
  not pass through the trials. Those of nearest trials were not run again; for a body whose nearest trial were one of the
  30 the change is one pixel in one of its bins.
