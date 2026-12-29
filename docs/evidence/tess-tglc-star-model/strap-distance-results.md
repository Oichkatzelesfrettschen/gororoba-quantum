# Strap distance and the after-gap offset bias: results

[PREDICTIONS-strap-distance.md](PREDICTIONS-strap-distance.md) was committed at 0cf3c484d (2026-12-29T17:20:29Z)
and pushed before the ED138 track columns and the raw profiles of sectors 19 and 73 were read. The script is
[strap_distance.py](strap_distance.py). Evidence class: measured on retained inputs, scored against a committed
prediction; the last section is exploratory and says so.

## Verdicts

| Id | Prediction | Result | Verdict |
|---|---|---|---|
| SD-1a | Each ED138 window with a bias lies within 7.5 columns of a listed strap column | sector 12: 5.24 and 2.01 columns from column 1844; sector 66: 23.63 columns from column 673 | fails |
| SD-1b | Each ED138 window without a bias lies beyond 7.5 columns | sector 39: 36.35; sector 104: 0.08 from column 1331 | fails |
| SD-2 | The M1 group of sector 73 stands 0.02 to 0.15 of the level above the line | the level after the gap is 17.0 at most, under the 50 the prediction asks | no test |
| SD-3 | Sector 19, with no listed column in its profile, shows no pattern of 0.01 of the level | the level after the gap is 12.5 at most | no test |

Records: [strap-distance/tracks.json](strap-distance/tracks.json) and [strap-distance/sd-1.json](strap-distance/sd-1.json)
for SD-1; [strap-distance/columns-73.json](strap-distance/columns-73.json) with
[strap-distance/sd-2.json](strap-distance/sd-2.json), and [strap-distance/columns-19.json](strap-distance/columns-19.json)
with [strap-distance/sd-3.json](strap-distance/sd-3.json).

## The windows

| Field | Common part | Controls | Bias | Track columns of the window | Least distance | Nearest listed column | Blind |
|---|---|---|---|---|---|---|---|
| 2010 WD81 sector 19 | -0.03 | -0.18 to 0.11 | no | 384.5 to 381.6 | 39.59 | 342 | no |
| 2010 WD81 sector 59 | -12.71 | -0.12 to 0.24 | yes | 967.9 to 965.0 | 5.15 | 973 | no |
| 2010 WD81 sector 73 | +0.19 | -0.46 to 0.15 | no | 1494.0 to 1491.0 | 29.98 | 1524 | no |
| ED138 sector 39 | 0.00 | -1.32 to 0.12 | no | 1286.7 to 1283.1 | 36.35 | 1323 | yes |
| ED138 sector 66 | -0.53 | -0.40 to 0.24 | yes | 649.4 to 646.1 | 23.63 | 673 | yes |
| ED138 sector 12, first gap | -0.98 | -0.31 to 1.35 | yes | 1863.8 to 1849.2 | 5.24 | 1844 | yes |
| ED138 sector 12, second gap | -1.02 | -0.31 to 1.35 | yes | 1849.5 to 1846.0 | 2.01 | 1844 | yes |
| ED138 sector 104 | -0.02 | -0.34 to 0.33 | no | 1329.1 to 1331.5 | 0.08 | 1331 | yes |

The first window of sector 12 holds 8 bins of its segment and 2 of the next. Its least distance of 5.24 comes
from those 2 bins; over its own 8 bins the track lies 19.8 to 17.05 columns from column 1844, and the common
part inside the segment is -0.70.

## What the verdicts show

- **The distance rule fails on the blind windows.** Two of the three ED138 windows with a bias lie beside a listed
  column by the recorded statistic and one lies 23.6 columns from the nearest. The two windows of sector 12 are
  one draw: the first is near only through the two bins it shares with the second. A column drawn at random lies
  within 7.5 of a listed column with probability 468 of 2048, or 0.23 (the prediction record prints 486 and
  0.24, and one time in 70 for three windows where 0.23 gives one in 84), so one near draw and one far draw is
  what chance gives. The common part of sector 66 (-0.53, against controls that reach -0.40) has another cause
  than a strap column inside the patch, or is a fluctuation of its controls. The second window of sector 12
  (-1.02, 2.01 columns from column 1844) stays undecided: the reading allows it and chance gives it one time
  in four.
- **A track on a listed column shows no bias in sector 104.** Read after the fact, two conditions of the reading
  are absent there, and neither was part of the prediction: the track of sector 104 moves along the unit vector
  (0.78, -0.62), so its offset tracks, displaced by up to 48 pixels along the normal, lie up to 30 columns from
  the forward track (2.1 columns in sector 12, under 0.5 in the 2010 WD81 sectors), and the background level of
  that window is unread. SD-1b fails as recorded.
- **The raw-flux clauses found no bin to score.** Neither sector reaches a level of 50 after its gap, against 1030
  in sector 59. The reading therefore keeps one sector of raw-flux support.
- **Sector 73 does not stand against the reading.** [post-gap-carrier-results.md](post-gap-carrier-results.md)
  set its small common part against the reading because its path crosses the M1 group. At the bins after its gap
  the track stands at science column 1498.4, and at the window of the bin-order record 30 columns from the group,
  so distance predicts no bias there. That agreement was read before the prediction and is no test.

## Checks

- The placement from tile headers reproduces the photometry's own: `strap_distance.py position` gives science
  columns 384.5021, 967.8528 and 1498.428 at times 1829.558, 2923.995 and 3306.252, the values the source reader
  of `tno2_forced_recovery.py` gives at the first bin after the largest gap of sectors 19, 59 and 73 (384.50,
  967.85, 1498.43).
- `strap_distance.py --self-test` rejects a bias beyond the distance, a quiet window near a strap, a record under
  another threshold, a strap without excess, a low level scored, and a pattern where no strap is listed. Twenty-seven
  one-line mutants of the script (each threshold moved, `all` for `any`, the median for one bin or one column,
  the window shifted by a bin, the collateral offset by one) each fail it; the list is in the review record.
  `tests/test_tess_strap_distance.py` runs the self-test in the tests lane and the three replays under the audit
  mark, on demand.
- The ED138 inputs were read in place on the workstation; their digests were not checked in this run.

## Exploratory, below the committed level

Read after the verdicts, with the statistic of SD-2 and SD-3 at levels the prediction excludes:

| Sector | Bins 0 to 5: level | Share of the scored columns | Scatter of the clear columns over the level |
|---|---|---|---|
| 73, listed M1 group | 17.0 to 3.5 | 0.035 to 0.054 | 0.013 to 0.050 |
| 19, pattern columns, no strap | 12.5 to 7.7 | -0.006 to 0.005 | 0.009 to 0.019 |
| 59, listed M2 group (calibration) | 1110 to 422 | 0.073 to 0.077 | 0.001 to 0.003 |

hypothesis: the M1 group answers at about 4 percent, near the handbook's figure for the weaker of its two strap
types, and the M2 group at 7.4 percent. The six bins of sector 73 share their background frames, so they are one
measurement, at a level where the residual of the scored columns (0.60 at the first bin) is 2.7 times the scatter
of the clear columns. A sector whose level after a gap passes 50 at a listed M1 group tests it.

## Consequences

- The strap reading stands for sector 59 as before, exploratory, on one sector of raw flux and the handbook's
  table. It does not extend to the ED138 common parts.
- A fresh-field test of the bias needs three conditions at once, each readable without the offset tracks: a track
  within 7.5 columns of a listed group, motion along a row, and a background level after the gap in the hundreds.
  The level is the scarce one: of three 2010 WD81 sectors only sector 59 has it.

## Replay

```sh
cd docs/evidence/tess-tglc-star-model
python3 strap_distance.py --self-test
python3 strap_distance.py score strap-distance/tracks.json --check strap-distance/sd-1.json
python3 strap_distance.py raw strap-distance/columns-73.json --check strap-distance/sd-2.json
python3 strap_distance.py raw strap-distance/columns-19.json --check strap-distance/sd-3.json
```

`tracks` and `columns` read the tiles and ephemerides of [tno2-forced-inputs.tsv](tno2-forced-inputs.tsv) and of
the ED138 controls on the workstation: `tracks` took 2 s, `columns` 127 s for sector 73 and 149 s for sector 19
under 8 workers.
