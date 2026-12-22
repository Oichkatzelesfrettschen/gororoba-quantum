# Results: the empirical null at the CCD 3 core 5,7 peak

The peak's snr excess over R survives fresh and larger draws of the null: NS-0, NS-1 and NS-2 of
[PREDICTIONS-blind-s19-ccd3-null-scale.md](PREDICTIONS-blind-s19-ccd3-null-scale.md) hold. The null scale at core 5,7
is lower than at the reversed cores that set R in every draw, so the snr statistic ranks the peak above them because
the core is quieter, and the 24-track estimate is not the source of the excess. The cross-sector phase for this peak
proceeds.

## Run

[blind_s19_ccd3_null_scale.py](blind_s19_ccd3_null_scale.py) as committed at d5e2f0061 (the first run used d1b0079a3, the
record's commit) on the build host's
GPU, numpy 2.5.5, scipy 1.18.1, astropy 8.0.3, torch 2.15.0, the binned sector 19 CCD 3 inputs whose sha256 the
in-sector vetting record names; output [null-scale.tsv](blind-s19-ccd3/null-scale/null-scale.tsv) (sha256 prefix
746b7537cc5fffb6). Seeds: indices 11 to 15 of
[draw-2026-12-21T032937Z.json](../anu_qrng/draw-2026-12-21T032937Z.json) for the five 24-track draws (17723, 1444,
50745, 30137, 26819) and index 0 of
[draw-2026-12-21T200802Z.json](../anu_qrng/draw-2026-12-21T200802Z.json) (63111) for the 200-track draw. The record
named index 11 again for the 200-track draw, which breaks the repository's rule that each drawn value is used once;
the first run (null-scale.tsv sha256 prefix 0613d0f6d89f51e5) followed the record, and the hosted review of PR 1332
asked for an unspent value. The rerun at the fresh seed reproduces every other row byte for byte and moves the
200-track rows by at most 0.5 percent in scale; the table holds the rerun.

## Checks

| Point | Registered scale | Fresh 24-track scales, mean (CV) | 200-track scale / registered | snr: registered, fresh range, 200 tracks |
|---|---|---|---|---|
| 5,7 forward (1433, 1998) | 1.308 | 1.298 (1.3%) | 0.992 | 7.657, 7.598 to 7.870, 7.719 |
| 5,7 reverse (1557, 1995) | 1.267 | 1.258 (1.2%) | 0.995 | 5.879, 5.856 to 6.010, 5.914 |
| 0,4 reverse (196, 1158) | 1.460 | 1.457 (1.6%) | 1.000 | 7.167, 7.060 to 7.334, 7.163 |
| 6,5 reverse (1758, 1428) | 1.407 | 1.403 (1.7%) | 0.996 | 6.912, 6.813 to 7.095, 6.944 |
| 5,2 reverse (1496, 640) | 1.344 | 1.348 (1.8%) | 1.005 | 6.718, 6.568 to 6.866, 6.682 |

- NS-0 holds: the registered draw reproduces every point's registered snr to the fourth decimal.
- NS-1 holds: at the forward peak the fresh 24-track scales have a coefficient of variation of 1.3 percent (limit 5),
  and the 200-track scale lies 0.8 percent below the registered one (limit 5).
- NS-2 holds: under 200 tracks the forward peak's snr is 7.719, against 7.163, 6.944 and 6.682 at the reversed points.
  The ordering also holds within every fresh 24-track draw: the forward peak's lowest snr (7.598) exceeds the highest
  reversed snr at core 0,4 (7.334).

## Reading

The null scale differs between cores by more than any draw moves it: 1.26 to 1.31 at core 5,7 in both cube
directions, 1.40 to 1.48 at cores 0,4 and 6,5. Pooling 24 tracks over 101 x 101 pixels already averages most of the
sampling noise, so the robust score, which assumes independent bins, overstates the significance of a peak in a core
with more correlated residual (cores 0,4 and 6,5) and understates it in a quieter one. Core 5,7's reversed cube also
carries the lower scale (1.26 at (1557, 1995), 124 px from the peak), which suggests the quieter residual is a property
of the core's pixels rather than of the forward cube; one reversed point does not settle it, and a scale map over the
core's 64 windows would. The check settles the
calibration of the statistic that selected the peak; it says nothing about whether a body made it, which remains the
question of the sector 59 and 73 stacks. The limit the record names stands: the other 59 reversed cores were not
recomputed, and their maxima could shift within the 1.2 to 1.8 percent the draws show.
