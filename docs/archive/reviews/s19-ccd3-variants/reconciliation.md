# Review reconciliation: CCD 3 background-variant results (pull request 1325)

The brief is [brief.md](brief.md). Both readers read head 2b60bfeed: agy on gemini-4-neon-low and opencode on
muse-ember-1.1-free (high variant). Muse's harness refused shell and paths outside the worktree, so it read the
committed files and did not decompress the `.gz` peak files; agy parsed every output, `peaks-forward.tsv.gz` included.

| Finding | Source | Disposition |
|---|---|---|
| The V-3 mechanism is overstated across the V2k30 to V4 boundary: window length, median implementation and spatial filter differ as well as the mode count | Muse 1 | Survives. The Result and Forced amplitudes sections now claim the temporal modes from the V4 family alone (1.016, 1.007, 0.844 for 0, 3, 10 modes), leave V2k30's 0.480 unsplit between modes and its 5-day window, and name a V2k0 pass as the separating check. agy confirmed the within-family part from `stage3_background`. |
| V-5 divides by finite widths, while the prediction counts reversed maxima | Muse 2 | Survives. The Predictions row now gives counts of 64 (V4k10 57 of 64, one fit without a finite width); no verdict changes. |
| Core 5,7's V4k3 and V4k10 scores and the normalized-width medians have no plain-text source | Muse 3 | Survives. The record cites each variant's `peaks-forward.tsv.gz` (agy read 7.2533 and 7.1479 there) and states the width computation (`sigma` over `epsf_sigma` of the recovered grid7 and null rows of `V4/shape/stamps.tsv`) and that the ePSF is the tile nearest the core centre. |
| V4k3 R_S1 rounds to 6.52, not 6.53 | Muse 4a | Fixed in the V-1 row. |
| "Two peaks under one background" counts three stamps; core 0,5's second peak sits at column 278; its chi-square values are reversed in the prose | Muse 4b, agy 2 | Fixed: the table gives 274 and 278, and the prose says three stamps at two positions, 15.6 and 10.5 at 78 and 104 au. |
| "null-like" table labels sit beside "admits nothing by shape" | Muse 4c | Survives as wording: the labels read "marked null-like", the record's own term for a width above 0.69 px. |
| `tasks()` checks grid7 rows by membership and total count, so a duplicate in place of a missing row passes | Muse 5 | Fixed: the rows must cover each grid7 injection once; `TasksTest` fails on the committed probe and passes after. |
| `--limit` slices admitted peaks first, against the docstring | Muse 5 | Fixed in the docstring. |
| DEST is not tied to `--variant` | Muse 5 | Boundary: DEST is a free output path, as in `blind_s19_shape.py`. |
| The probe sets CCD 3 but never calls `check_field` | agy 3 | Fixed: `main` calls `check_field` on BINNED after `set_ccd(3)`. |
| `unittest.main()` precedes `PixelVarianceTests` and `ColumnMedianTests`, so direct invocation skips them | agy 1 | Fixed: the block moves to the end; `python3 tests/test_tess_blind_search_ccd.py` runs 19 tests. |
| Claims 1 to 7 otherwise | agy, Muse | Confirmed: tables, the probe's grid7 injection path (identical to `search_core`'s), the selection reading and `column_median_subtract`. |

## Conjectures

- Muse: V4 reversed maxima widen by stacking stationary structure along slow tracks, so null width rises with trial
  distance. Exploratory test on the retained stamps: Spearman ρ of null width against distance is 0.15, -0.09, -0.26
  and 0.13 (V2k30, V4, V4k3, V4k10), so the predicted rise is absent; the same rows show where the maxima sit (V2k30 52
  of 64 at 30 or 33 au, V4 36 of 64 in S4), which the record adds to the V-1 hypothesis.
- agy: unremoved smooth temporal structure widens the V4 nulls, so modes should narrow them toward the ePSF width.
  Measured medians: 1.66 (V4), 1.53 (V4k3), 1.28 (V4k10) px against an ePSF of 0.65 px, a partial narrowing; open.
- Both readers name the same cheapest decisive test of core 5,7: a four-segment refit of the stamp on the retained V4
  cube, with the off-track and fixed-pixel controls agy adds. It is the record's next check.

## Advisor round

- The discovery standard is a peak above its shell threshold, which `admit3` does not list: the record now tables
  every uncatalogued forward shell exceedance (2 to 4 per variant, about the 64/65 per shell that chance gives) and
  names core 5,7 as the only one that recurs across backgrounds.
- V-1's registered falsifier (V2k30 only) is not met, 6.52 against 8.23; the table carries it as its own row.
- Core 5,7's tangential speed is 0.97 of the grid's escape bound (eccentricity at least 0.88 if bound); rank-1 maxima
  show no strong clustering at that edge (6 to 14 of 64 against about 6 uniform). The CCD 4 candidate shares the core
  row and an eastward velocity. An arc-long known-object query joins the next checks.
- The method note now states what was measured (V2k30 and V4k3 stalled at 8 workers, V4k10 did not) and labels the
  allocator cause a hypothesis.
- The rank-margin paragraph now cites `blind-s19-ccd3/star-model-rank-margins.tsv` (225 tiles) and compares tile 112
  with the retained tile.
- The committed probe accepts the four retained admission folders (`check_field`, then `tasks()`: 256 grid7 items and
  64 reversed maxima each).

## Validation

- `python3 -m pytest tests/test_tess_blind_s19_ccd3_shape.py tests/test_tess_blind_search_ccd.py`: 26 passed.
- `ruff format`, `ruff check`, `mypy` through `ci/pinned_tool.py` on every touched Python file, both test files included: pass.
