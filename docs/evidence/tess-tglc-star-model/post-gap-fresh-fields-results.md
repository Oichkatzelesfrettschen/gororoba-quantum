# The after-gap offset bias on an unread field of sector 59

[Predictions](PREDICTIONS-post-gap-fresh-fields.md) (commit c07b25c88, pushed 2026-12-29T18:08:43Z; the first
fetch of a field began at 18:09:13Z), [script](post_gap_fresh_fields.py), records under
[post-gap-fresh-fields/](post-gap-fresh-fields/). Evidence class: measured, one field, on the compute workstation
under the pinned interpreter.

## Verdicts

| Prediction | Statistic | Value | Verdict |
|---|---|---|---|
| FF-1: field 1 passes the screen with a negative offset median | median score of the 84 offset tracks, magnitude 3 or more | -17.02 (scatter 10.06) | holds |
| FF-2: the share of the bins after the gap lies in 0.8 to 1.2 | 1 less the median without those ten bins (-0.23) over the median | 0.986 | holds |

The run ended at field 1 by its stop rule. Fields 2 to 14 were not placed, and none of their pixels was fetched.

## The field

Field 1 is the path of 2010 WD81 moved by 160 rows on the same columns: square corner (943, 1202) in one-based
FFI coordinates, 160 rows below the read square (943, 1362). At the first bin after the gap the track lies at
science column 967.85, row 1272.5, 5.148 columns below column 973 ([placement](post-gap-fresh-fields/placement-01.json);
one round, a miss of 0.001 pixel). The field holds no body. The table has 170 bins in two segments of 83 and 87
with a gap of 1.44 days.

## What the verdicts show

- **A second field of the sector has the bias.** 82 of the 84 offset tracks score below zero, and their
  median of -17.02 stands against -13.11 in the read square under the same settings and -1.37 to 0.59 in the six
  other retained fields (under the `gls` settings). The forward track, which follows no body here, scores -15.48, as an offset track does.
- **The bins after the gap hold it.** Without the ten bins after the gap the offset median is -0.23, zero within
  its error (a scatter of 10.06 over 84 tracks). The share of the record, 0.986, is that difference of two
  medians over the whole median. Two other measures of the same window agree with the band and differ from it,
  since medians do not add: the summed bin medians are -15.46 (0.91 of the median; control windows -0.65 to 0.23),
  and the median over tracks of the window sum is -15.62 (0.92).
- **What the test covers.** One field, chosen 5.15 columns below the strap group of the read square, in the same
  sector, CCD and orbit gap. The share now rests on two fields of one sector that share their columns and their
  scattered light. A field far from every listed column, another strap group and another sector are untested, and
  the background level of field 1 is unread. Because the motion follows a row, the 84 offset tracks lie on the
  same columns at other rows, so their median is one line of columns read 84 times.
- **A reading inside the method stays open.** The score weights each bin by the inverse of its variance. If the
  fit understates the variance of the bins after the gap, where the background is high and falling, those bins
  take too large a share in any field of the sector, whatever its columns. That reading and scattered light both
  predict the bias in a field far from every listed column; a column band predicts none there.

## Checks

- Before the record, `gls_forced_recovery.py tno2` at 47f4828e3 reran the read square: 155 s, and the retained
  `gls-gap` array of sector 59 byte for byte (sha256 3f39de92...). That script, `tno2_forced_recovery.py` and
  the package under `gororoba_quantum/` are the same files at c07b25c88, whose `gls` subcommand calls them.
- The read pixels of this CCD are the square at (943, 1362) and two strips of the cross-sector search, FFI rows
  1490 to 1627 over columns 1208 to 1726 and rows 1492 to 1739 over all columns. The record gives the second
  alone, and so does the freshness rule of the script: a square in columns 1208 to 1726 whose top rows are 1490
  or 1491 would pass it wrongly. None of the 14 fields reaches above row 1341, so none is exposed; the script
  keeps its bytes, and a later list of fields needs a successor with both strips.
- `place` checks the track at the first bin after the gap alone; the move is one shift of the whole path.
- `post_gap_fresh_fields.py --self-test` passes, and 22 one-line mutants of the screen, the share, the freshness
  rule and the moved table each fail it ([review record](../../archive/reviews/strap-distance/reconciliation.md)).
- `screen ... --check` and `share ... --check` reproduce both verdict records from the retained
  [track table](post-gap-fresh-fields/gls-01.tsv) and bin table (`gls-01.npz`, sha256 77d3fde0...) on a second
  host. [inputs.tsv](post-gap-fresh-fields/inputs.tsv) gives the digests of the moved ephemeris, the probe, the
  four tiles and the Gaia cone, which stay on the workstation.
- The first attempt stopped at the Gaia cone with HTTP 503 after the tiles were fetched; the rerun resumed at the
  cone. No flux was read between the two.

## Exploratory, after the bin table was opened

- **The decay after the gap repeats bin for bin.** The offset medians of the ten bins after the gap are -3.53,
  -3.39, -2.64, -1.86, -1.20, -1.00, -0.68, -0.57, -0.37, -0.23 in field 1 and -3.12, -3.02, -2.45, -1.62, -1.08,
  -0.94, -0.61, -0.53, -0.30, -0.11 in the read square (`gls-bins/tno2-59-gls-gap.npz`). Two squares with other
  stars, 160 rows apart on the same columns, give one profile, which a cause in the stars of one square does not
  predict. A cause that follows the columns predicts it, and so does scattered light that covers this part of the
  CCD after the gap whatever the column: the two squares share their columns, so they do not tell those apart. A
  field on the same rows far from every listed column would.
- **The reverse track scores +38.35.** Its bins 88 to 92 hold +5.7 to +6.5 each and its first two bins after
  the gap hold -3.6 and -4.9. hypothesis: the reverse track moves toward higher columns, from about 969.7 at the gap to about 971.5
  to 973 at bins 88 to 92 (from the linear path of the forward track, not from its own positions), so it rides
  onto the bright band, where a track scores positive while tracks beside it score negative. The reverse track of
  the read square holds +0.6 to +1.2 in the same bins. One track in each square; the positions of the reverse
  track and the raw profile of field 1 would test it.

## Consequences

- A score calibrated against offset tracks in this part of sector 59 carries the bias in its null: the offset
  median is the level the forward track is read against, and it comes from ten bins.
- The remedy to test on unread fields is one that drops or models the bins after the gap, or takes a column
  profile away, each with an injected source to measure the signal it costs. Fields 2 to 14 of the prediction
  remain unread for that test and for the other strap groups.
- The list of 14 holds no field far from a listed column. That control, and the raw column profile of field 1
  (`post_gap_patches.py columns` on tiles already fetched), each under a prediction of its own, separate a strap
  band from scattered light across the CCD.

## Replay

```sh
cd docs/evidence/tess-tglc-star-model
"$PYTHON" -B post_gap_fresh_fields.py --self-test
"$PYTHON" -B post_gap_fresh_fields.py screen post-gap-fresh-fields/gls-01.tsv --check post-gap-fresh-fields/screen-01.json
"$PYTHON" -B post_gap_fresh_fields.py share post-gap-fresh-fields/gls-01.npz --check post-gap-fresh-fields/share-01.json
```

Field 1 took about 5 minutes of tile fetches and 150 s of fitting on 8 workers.
