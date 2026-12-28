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
