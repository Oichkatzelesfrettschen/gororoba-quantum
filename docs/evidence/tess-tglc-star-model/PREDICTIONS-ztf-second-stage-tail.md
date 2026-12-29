# Prediction for the tail of the null cells (check 1)

Recorded 2026-12-28T21:23Z, before any map or search outside the first grid was computed. The question and its falsifier are
check 1 of [DESIGN-ztf-second-stage.md](DESIGN-ztf-second-stage.md); this record fixes what that text leaves open.

## Inputs

- The place is the body of CCD 3: 99 forward images, all retained, no new request.
- A cell counts as covered when images that hold it carry at least half of the stack's weight, 10^(0.8 maglimit).
  `ztf_second_stage_tail.py cover` gives 574 such cells from the frame table alone, the target's cell among them, so
  M is at most 573. The table is `ztf-second-stage/tail-cover.tsv`.
- Nine tiles of 9 by 9 cells surround the first grid. Each runs the stack's own prepare and search stages with every
  path moved by a whole number of cells.
- The two fits use the first 161 cells, 80 offset and 81 reversed, and put p = 0.01 at 8.266 (the exponential tail of
  the stack's reading) and 8.184 (a Gumbel by moments). One of the 161 lies above each.

## Rule

The rule is the design's: a fit is refuted when the expected count 0.01 M differs from the count found by more than two
jackknife errors over blocks of 3 by 3 cells, and the check is unread below M = 500. With 5.7 cells expected the rule
is not symmetric. Under a Poisson count of independent cells it refutes a true fit at 2 cells or fewer (about 8
percent) and near 13 or more (about 1 percent), so a refutation from below is weak evidence.

## Predictions

- **T-1, control.** A grid moved by one cell reproduces the shared cells of the tracked grid within 0.3 in S, and
  finds the body in the cell west of its center. The noise blocks of 32 px fall differently, so equality is not
  expected. Beyond 0.3 no tile runs.
- **T-2, both fits stand.** Between 3 and 12 cells lie above each bar. Against it: a verdict of refuted for either.

Counts outside the first grid, without cells at 10.4 or more, and by coverage are printed beside the verdict and
decide nothing.

## Outcome of T-1 and its revision, 2026-12-28T21:48Z

T-1 failed. The grid moved one cell east finds the body at 12.36 in the cell west of its center, but its 72 shared
cells differ from the tracked ones by up to 0.358, over the limit of 0.3 (sd 0.147). No tile ran.

The cause is the phase of the noise blocks. Each image is cropped to the grid and its noise is measured in blocks of
32 detector pixels counted from the crop's corner, so another grid cuts other blocks. An exploratory test scored 71
fixed tracks on both grids: as run they differ by 0.19 sd, and with every crop corner pinned to a multiple of 32
pixels by 0.000. The move of the paths is therefore exact. The limit of 0.3 had no derivation, and S itself carries
this error whichever grid reads it.

Recorded before the run that tests it:

- **T-1b, control on a second axis.** A grid moved one cell north differs over its 71 shared null cells by an sd of at most
  0.20, by at most 0.6 in any cell, and by at most 0.06 in the mean, and finds the body in the cell south of its center
  between 12.0 and 12.8. Beyond any of these no tile runs.

T-2 stands as first written. The tiles run as the first grid did, each with the block phase its crop gives it.

## Outcome, 2026-12-29T00:28Z

T-1b holds: the 71 shared cells differ by 0.017 in the mean, sd 0.156, at most 0.357, and the body reads 12.27.

T-2 holds, for the exponential at the edge of its range. Of 573 covered cells 3 lie above the exponential bar and 7 above
the Gumbel's, where 5.7 are expected, with jackknife errors of 1.7 and 2.9. Neither fit is refuted. The limits of the rule and
of these cells are in [the results](ztf-second-stage-results.md).

Two remarks on the text above, which stays as written. The first control has 71 shared null cells and an sd of 0.149 once
the target's own cell is left out, as `tail.txt` counts it. T-1b is no independent test: its limits were set after the
first control was read, on the same images and mostly the same cells.
