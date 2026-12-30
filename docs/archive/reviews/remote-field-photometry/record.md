# Review record: remote-field photometry runners (gororoba-quantum PR 1308)

Tier T3 (spend-free, hard numerics, over 300 changed lines). Reviewed head 016452925 on one brief, and the repairs through cd4d77b10 on a delta brief read by `agy` (exit 0), kept with the raw
reports in the ignored local review directory because it names local paths. Readers: `agy` gemini-4-neon-low through
the adversarial run script (exit 0, tree unchanged) and `opencode-go/subq-savant-1.4-free` through
`workspace/opencode-redteam.sh` (verdict ok). Savant read the tree while the agy fixes landed and could run no shell
command; its line numbers refer to 23e2146e2.

| Finding | Readers | Disposition |
|---|---|---|
| The stage 4 table holds start-up lines and no result row | agy, Savant | Survives. Fixed in 23e2146e2: both shakedown tables hold the header and rows only. |
| "284 s" and "128 tiles" disagree with the tables | agy, Savant | Survives. Fixed: wall time and the table's cumulative seconds are named apart; the plan reads 128 crop tiles and 192 with field squares. |
| Tiles planned at row -2 cannot be fetched | agy | Refuted by measurement: TESScut returns an 84 by 84 cutout at row -3, within the one-pixel allowance, NaN on rows -3 to 0 and finite on row 1 in every accepted exposure. The same request exposed a two-member zip (camera 2 CCD 4 beside the planned cutout); `fetch` and `read_field` now select the planned CCD's member (23e2146e2, test with a neighbor member). |
| A mosaic step of 83 or 84 pixels opens a gap | agy | Survives. Fixed in 23e2146e2: `tile_corners` refuses a step above 82. |
| Lower-crop grids are indexed by the field's bin ordinal | agy | Survives. Fixed in 23e2146e2: each exposure takes the lower-crop bin with its three-hour label; a missing bin stops the copy. |
| The admitted gate drops bins with nonfinite kernels | agy | Survives. Fixed in 23e2146e2: admitted means B1 support, and a nonfinite kernel there fails `stability`. |
| No minimum admitted-bin count | agy | Survives. Fixed: fewer than 50 admitted bins fail the gate, checked before `stability`; the count rests on the owner's gate decision, still open. |
| B1 support admits bins the fit drops, so one thin bin fails a field | Savant, Advisor | Survives. Fixed in cd4d77b10: an admitted bin is one the B1 fit admits on the center track; with bin 37 thinned below 60 pixels the shakedown keeps 97 bins and passes at 1.000000. The spent crop gives 98 bins under both definitions, so the earlier rerun did not discriminate them. |
| Stage 4 fits the copies before intersecting their pixels | Savant | Survives. Fixed in 1d167ae5a through `paired_fit`; values unchanged to five decimals on the spent crop. |
| The injection-only reference uses the original grids | Savant | Refuted: the design fits the difference "through the unchanged B1 pipeline with the original masks and weights" (remote-template-calibration.md). |
| Bin labels from bin means may miss exposures | Savant | Survives as a guard: the hook requires one label per field bin and each label among the exposure labels. |
| Serial per-bin loops in `b1_masks` and the injection-only fit | Savant | Survives. Fixed in 1d167ae5a: both run through `parallel.ordered_map`. |
| The injected kernel uses the offset track's phase | Savant | Boundary. The injected source lies on the offset track, so its phase is the physical one; the record now states it. |
| The replay keeps the original pixel mask | Savant | Boundary. The mask changes only through saturation at 80000 counts, far above the injected 0.5 to 2 e/s. |
| `tiles-check` tests relative spacing | Savant | Boundary. Absolute placement rests on `tile_corner`, confirmed by sky beginning at column 45 on a tile planned at column 20. |
| `crop_origin` accepts non-integers | agy | Survives. Fixed in 23e2146e2 with a test. |
| Stage 4 measures all 85 tracks to use three | agy | Fixed by replacement: the paired fit reads the three tracks alone. |
| Exposure and bin normals may differ; out-of-cone rows could replace missing ones; cached tiles are unverified | agy, Savant | Boundary, each a hypothesis: the injection takes its normal from the exposure track by contract, `CONTAINS` bounds every row to the cone, and `fetch` prints each tile's sha256 for the stage 1 record. |
| No driver runs a selected field from fetched tiles and cones | Savant, Advisor | Survives. Fixed in cd4d77b10: `run_field` and `driver-shakedown` (identical grids through the planned layout; a dropped lower-crop bin refused, an extra one ignored). Open: the registered translation, a lower crop from another square, and the sector 39 target path, whose retained crop is 146 pixels. |
| The WCS comes from one tile member | Savant | Boundary. The four tiles cut one FFI, and `read_field` requires equal pixels on every overlap. |
| The hook runs after the flux-median check and the saturation mask follows the injected flux | Savant | Boundary. The median check reads the original cube by design; saturation needs 80000 counts. |
| Claim 7 rests on the cadence key alone | Savant | Survives. The record now names the bin-label join across crops and the tile row within one field. |
| A debug print in `injection_stage` | Advisor | Survives. Removed in cd4d77b10. |
| Delta read (agy Neon low on 016452925..cd4d77b10): the crop gate filters nonfinite lower-crop bins | agy | Survives. Fixed in d0b7a24b4: the crop gate reads every bin, and a nonfinite kernel fails it. |
| Delta read: field flux opens before the crop gate; pixel and source-ID intersections unchecked | agy | Survives. Fixed in d0b7a24b4: the field reads after a passing crop gate; square overlap and shared designations each stop the run. |
| Delta read: `align_grids` matches within 45 minutes and can cross a window | agy | Survives. Fixed in d0b7a24b4: crops on one CCD share accepted exposures, so bins join on equal mean times (1e-9 day); the driver shakedown passes again. |
| Delta read: `driver_shakedown` and `tiles_check` read the first zip member | agy | Survives. Fixed in d0b7a24b4 through `tile_member`; tiles-check exits 0. |
| Delta read: the stage 3 wall time is stale after the third row | agy | Survives. Fixed: 378 s for three rows. |
| `run_field` never executed; its first run would fall on preregistered pixels | Advisor | Survives. Fixed in 5def7460c: explicit field rows, and an end-to-end run on three sector 104 support squares through fetch, cones and every stage. |
| `square_source` dropped the cone-coverage check | Advisor | Survives. Fixed in 5def7460c: the recorded cone must reach the corners five pixels beyond the square. |
| A failed registration still applied its translation | Advisor | Survives. Fixed in 5def7460c: a failed registration shifts nothing and withholds acceptance; the sector 12 shakedown moves to 0.6089/0.6096 and a reverse null of -0.97. |
| A failed crop gate ended the run before the nulls | (found in the end-to-end run) | Survives. Fixed in 5def7460c: the verdict prints before field flux and the nulls are still measured. |
| Repairs in d0b7a24b4 after the delta read | Advisor | Read by the Advisor: no defect beyond the cone check above. |
| Literal against admitted field gate | agy, Savant | Owner decision, 2026-12-18: the gate over the bins the B1 fit admits (cd4d77b10, at least 50) scores the field gate and prediction 6, with the literal gate reported beside it. Both readers found that the text requires every bin and that edge bins never have support. |

Validation on the compute workstation, Python 3.14.7 with the pinned requirements: `ci/pinned_tool.py` ruff check,
format and mypy exit 0 on the runner and `field_reader.py`; pytest `tests/test_tess_paired.py`, 13 passed; the
stage 3, stage 4 and catalog shakedowns reproduce the values the record cites.

Further readers: offered through the question tool after the pair, the delta read and the Advisor; the owner declined them on 2026-12-18.

## Results round (2026-12-19)

Reviewed head 089d58dc6 (delta from a8e282f0f: the 16 field tables, the scoring, the edge-variance replays) on one
brief, kept with the raw reports in the ignored local review directory. Readers: `agy` gemini-4-neon-low through the
adversarial run script (exit 0, tree unchanged) and `opencode-go/subq-savant-1.4-free` through
`workspace/opencode-redteam.sh` (verdict ok; its shell ran only `ls`, `pwd` and `git`, so it recomputed by hand).
Both readers recount claims 1, 2, 4, 5 and 7 and find every count and median as recorded.

| Finding | Readers | Disposition |
|---|---|---|
| `scatter` reads fit index 0, the median-template fit, labeled B1 | agy | Survives. Fixed: the text names the median-template fit (null weights) and the bin-template fit (injection gate); `scatter` reports both, which agree within 0.06. |
| "In every copy ... first or last bin" while bin 96 is next to an edge | agy, Savant | Survives. Fixed: "or the bin next to one". |
| Robust scatter centers on the subset median; RMS does not | agy | Survives. Fixed: the column definition states it. |
| The first replay log cannot come from the committed script | agy, Savant | Survives. Fixed: the text names the earlier form (sha256 c30dc9e2...cc15), its extra columns and its call numbering; the second replay ran the committed form. |
| The scatter test cannot separate an understated variance from bias or a median artifact | agy, Savant | Survives. Fixed by the readers' tests, each predicted first: `scatter` prints the raw spread in track units, the signed median for run starts and ends apart, and the edge-over-interior understatement (6.81, 12.32 and 3.95 on the three replays); the cross-track variance ratio mixes the spread of stated variances with shared structure and is not read as calibration. |
| `scatter` uses the offset track's variance while the weights use the center plus offset variance | Savant | Boundary. `pairs` reads the actual pair weights for the heaviest-bin claim; `scatter` describes the per-track stated variance, and the text keeps the two apart. |
| A `nan` null is missing data, not a failed gate | Savant | Survives. Fixed: the predecessor's "Missing data withhold judgment" governs the three nulls; prediction 3 is refuted by the 18 copies that fail the 30-effective-bin requirement. |
| Prediction 6 holds only under the owner's admitted-bin rule | Savant | Survives. Fixed: the bullet states the rule and the literal-gate refutation. |
| Predictions 2 and 4 read "holds" while the design says every sector | Savant | Survives. Fixed: sector 93 is named unscored. |
| The template forecast shares inputs with the injection-only response | Savant | Boundary. Already labeled exploratory and after the fact, with near-equality expected by the decomposition. |
| Only `scores[3]` is checked as the null | Savant | Refuted: B1 is the primary arm ("B1 alone governs recovery", ed138-calibration.md). |
| `replay` leaves its spies installed and the output folder uncreated | agy, Savant | Survives. Fixed: the spies are restored in `finally` and the folder is created. Degenerate inputs (an all-invalid track) raise, which an exploratory tool may do. |
| `pairs` reimplements the weights of `contrast`; pooled bins are correlated | Savant | Boundary. `pairs` reproduces the kept-pair count (15 of 42 pairs, 30 failing sides); the scatter table claims no significance. |

Conjectures recorded, each a hypothesis with its cheapest test:

- **Admitted window size (Savant).** Rejected copies and missing nulls occur only in sectors 12 and 66, with 98 and 109
  admitted bins, against 139 and 137 in sectors 39 and 104: fewer bins give each edge bin a larger weight share.
  Falsifier: a rejection in sector 39 or 104, or a field with an edge-variance ratio below 0.03 that keeps every copy.
  Test: print the minimum and median variance for kept copies too.
- **Density (agy).** The same four fields lie in the two densest sectors. Falsifier: `scatter` on a sector 39 or 104
  field shows the same 0.28 edge ratio without a rejection, which would make the edge effect universal and density
  only the push below 30.
- **CCD 4 crop failures (agy, Savant).** Three of four crop-gate failures lie on CCD 4, which holds 6 of 16 fields
  (Fisher p about 0.07 by hand). Falsifier: a crop failure on CCD 1 to 3 beside a passing CCD 4 field.

Advisor, last, on the reconciliation:

| Finding | Disposition |
|---|---|
| Prediction 3 classified the missing nulls and the rejected copies by different rules | Survives. Fixed: the predecessor's injection gate counts usable tracks per sector and level (18 of 20 required); sectors 12 and 66 keep 17 at every level, a failed gate, while the three missing nulls withhold judgment. |
| "Without bias" pooled run starts and ends | Survives. Fixed: `scatter` splits them; the text gives both shifts per field. |
| "About 6 and 11 times" were edge-only ratios | Survives. Fixed: the tool prints the edge-over-interior ratio (6.81, 12.32). |
| The cross-track ratio's cause was untested | Survives. Fixed: the text names both candidate causes and reads the ratio as neither calibration nor evidence. |
| Test universality on a field with no rejection before releasing tiles | Survives. Run: 104 1 225/1801 keeps all 42 pairs, edge variance 0.685 of the track median, understatement 3.95; the below-0.5 prediction fails and the universality falsifier is not met. |

The hosted Codex round is omitted under the owner's ruling of 2026-12-18 (usage spent until 2026-12-21); PR 1308
stays a draft until the owner's word.

