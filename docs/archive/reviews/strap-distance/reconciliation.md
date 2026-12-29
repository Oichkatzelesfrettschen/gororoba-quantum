# Reconciliation: strap distance predictions and their scores

Change: [PREDICTIONS-strap-distance.md](../../../evidence/tess-tglc-star-model/PREDICTIONS-strap-distance.md),
[strap_distance.py](../../../evidence/tess-tglc-star-model/strap_distance.py), the one-sided raw profile of
`post_gap_patches.py`, and [strap-distance-results.md](../../../evidence/tess-tglc-star-model/strap-distance-results.md).
Tier T3. The prediction file keeps the bytes of 0cf3c484d; a miscount in it is corrected in the results.

## agy (gemini-neon-high) on 2e7cecca6, "fix first"

| # | Finding | Disposition |
|---|---|---|
| 1 | `ruff format` and `ruff check` fail on strap_distance.py (long lines, an unused name, zip handles left open); the lint lane does not list the file | Fixed: formatted, the handles closed in a `with`, and the file listed in the lint lane of `ci/pr_checks.sh` |
| 2 | The self-test accepts `any` for `all` in both clauses of `score`, a dropped `abs`, a neighborhood of 0, the maximum for the median over bins, one column for the median over columns, and moved thresholds; `window_rows` is untested; `score` trusts the stored bias | Fixed: cases with two windows per clause, negative and near-limit shares, uneven bins, a spiked column, a wing, the level at its limit, a synthetic field through `window_rows`, and `score` recomputes the bias. Seventeen mutants fail the self-test: the six named, `HIGH_LEVEL` 35, `QUIET` 0.07, `VISIBLE` (0.01, 0.25), `DISTANCE` 7.7, `BIAS` 0.45, the window one bin late, the first distance for the least, the collateral offset by one, a bin before the gap scored, the band without its upper limit, the level limit exclusive |
| 3 | Two figures do not tie: 17.3 for 17.05, 0.036 for 0.035 | Fixed |
| 4 | 468 of 2048 columns lie within 7.5 of a listed column, where the prediction says 486; the two windows of sector 12 share two bins and are one draw | Fixed in the results; the prediction keeps its bytes |
| 5 | `PATTERN` assumes the profile starts at column 40; skipped bins are uncounted; `placement` omits the reader's disconnected-tile check; `frame` verifies no digest | Fixed: the pattern is in square columns and checked against the profile, `skipped_bins` is recorded (the two records gain the key, empty), the check is added. Kept: the digests are not checked, as the results say |
| 6 | Tilted tracks shift the offset columns by 48 times the tilt: 2.1 columns in ED138 sector 12, 30 in sector 104 | Fixed: stated in the results |

Confirmed by the reader: the prediction file is unchanged since 0cf3c484d and the constants match it; `STRAPS`
equals the 116 entries of Table A.3; `window_rows` matches the windows of `bin_order.py`; the derivation of 7.5
columns holds against the sector 59 records, with -0.66 left at 7.96 columns.

## opencode-go deepseek-v4.1-flash (high) on 5a83e79c8, "fix first"

| # | Finding | Disposition |
|---|---|---|
| 1 | The self-test accepts the least bin for the median over bins, the mean and 24 columns for the level, `>=` for `>` in the clear mask, and inclusive limits | Fixed: a bin at zero among three, a level stepped at column 12, one bright level column, a column exactly four from a strap, and shares 0.0001 either side of 0.02 and 0.15. With those, 27 mutants fail: the 17 above and the least and the largest bin, 24 level columns, the mean level, `>=` in the mask, the neighborhood at 0, `VISIBLE` (0.021, 0.15) and (0.02, 0.149), `QUIET` 0.011, the science check removed. Kept: an inclusive against a strict limit differs on one float value and has no case |
| 2 | The lint and types lanes do not list the script, and no gate runs its self-test or replays | Fixed: the lint lane lists it, and `tests/test_tess_strap_distance.py` runs the self-test in the tests lane and the replays under the audit mark. Kept: the script carries no annotations and stays out of the types lane, like `post_gap_patches.py` beside it |
| 3 | `PATTERN` changed after 0cf3c484d, from columns of the profile (34, ...) to columns of the square (74, ...) | Recorded here: the two name the same six columns of a profile that starts at column 40, the prediction states the square columns, and the verdict of SD-3 is the same under both |
| 4 | `placement` omits the reader's science-pixel check; `frame` omits the digest, camera and CCD checks of sector 39 | Fixed: the science-pixel check. Kept: the digests, as the results say |
| 5 | The 486 of the prediction is not explained by the sensor columns; three windows give one in 84 | Fixed: the results state the two printed figures and the corrected ones |
| 6 | At a distance of exactly 7.5 the rounding of the patch center decides whether the wing is inside | Kept: no scored window lies at the tie (the nearest are 5.24 and 23.63) |

Confirmed by the reader: the bytes of the prediction and its thresholds, the 116 strap columns, the pairing of
windows and common parts, every figure of the results against the records, the labels of the post hoc readings, and
the unchanged record of a two-sided bin.

## Joined commits

The tests lane of the first head failed `tests/test_tess_box_efficiency.py::test_the_retained_table` on one host and
passed on another. Each residual by distance in that table is a count less a quarter of the total (39.5, 15.75,
57.75), so one decimal rounds a tie. The generator writes two decimals; the test passes on both hosts.

## agy (gemini-helium-medium) on the staged fresh-field prediction, before its commit, "fix first"

The reader saw [PREDICTIONS-post-gap-fresh-fields.md](../../../evidence/tess-tglc-star-model/PREDICTIONS-post-gap-fresh-fields.md)
and [post_gap_fresh_fields.py](../../../evidence/tess-tglc-star-model/post_gap_fresh_fields.py) staged; every fix
below entered the commit that fixed the record's bytes (c07b25c88), before any pixel of a field was fetched.

| # | Finding | Disposition |
|---|---|---|
| 1 | `place` reuses the probe cutout of its first round, so a large first miss leaves later rounds on a WCS far from its tangent point | Fixed: each further round renames the probe and fetches one at the corrected midpoint |
| 2 | A share over 1.2 does not mean the bias lies elsewhere; a low background is not the reading's one way out when FF-1 fails | Fixed: the outcome lines state both sides of the band and three ways a failed FF-1 could arise |
| 3 | A positive median that passes, and a field that cannot be placed, have no rule; the worker count is missing from the commands | Fixed: a sign rule, a skip rule and the worker count |
| 4 | The self-test accepts eight mutants of `fresh`, `moved_table`, `screen` and `share` | Fixed: squares above the strip and beside the read square, positions to nine decimals, a positive median, the scatter, two gaps, a table without a gap. 22 mutants fail |
| 5 | `place` does not assert the strap distance or the layer | Fixed: the realized column lies below the aimed M2 group within the tolerance, or the field fails |
| 6 | The retained sector 59 inputs carry no digest check in `place`; the replay of the retained array needs the workstation | Kept: the replay ran on the workstation before the record and wrote the retained array byte for byte |

Confirmed by the reader: the two shares and medians of the read square, the 14 places, their freshness and the
5.147 columns of each.

After main gained another change, `tests/ci/test_runner_image_records.py` failed on it for one record:
`results/iqm/idle_neighbor_analysis.json`, which the gate `core-iqm-idle-neighbor-result` replays with `cmp`, was
neither bound nor exempt. `ci/runner_image_records.py write` reran its producer in the runner image (21 s) and the
file came back byte for byte (sha256 7f6da7cf...), `add` bound it under the unchanged image digest, and
`ci/runner_image_rebind.sh` gains the producer. `ci/runner_image_records.py check` exits 0 and the 13 tests of
that file pass.

## Advisor on c36447eef

| # | Finding | Disposition |
|---|---|---|
| 1 | The tests lane of main stays red on a record of another change, so the order of landing matters | Fixed: main is merged into the branch, and the one record left unbound there is bound here (above) |
| 2 | No outside reader saw the scored fresh-field results, the new test or the efficiency commit | Fixed: the reader below |
| 3 | The control replay ran `gls_forced_recovery.py tno2` at 47f4828e3, where the results say the script of the prediction's commit | Fixed: the results name the commit, and the pipeline files are the same at both (`git diff 47f4828e3 c07b25c88` over them is empty) |
| 4 | A second read strip of the CCD starts at row 1490, where the record says 1492 | Fixed in the results; no field reaches above row 1341, and the record keeps its bytes |
| 5 | The bin-for-bin repeat is also what scattered light across the CCD predicts | Fixed: the results say so and name the control that separates the two |
| 6 | The ledger row of the study drops fields 2 to 14, the remedies and a control far from the straps when it closes | Carried: a successor row in the work ledger holds them |
| 7 | Whether the handbook digest needs a registry entry | Checked: `docs/verify_sources.py` verifies the entries of its registry and does not ask one of a PDF that an evidence page cites by digest; the citation is on main and its gate passes |

## opencode-go iceman-contributor-free on 582da2066, "proceed"

| # | Finding | Disposition |
|---|---|---|
| 1 | "98 percent of the offset tracks" is 82 of 84 | Fixed: the results give the count |
| 2 | The share 1 - W/M is unstable near a median of zero; the stronger fact is the median of -0.23 without the ten bins | Kept: the screen holds the median at 3 or more before the share is scored, and the results give both numbers |
| 3 | One field on the columns of the read square does not separate a strap band from scattered light; the raw profile, a control far from the straps, another group and another sector are missing | Carried: the results state it, and the successor row of the work ledger holds each |

Confirmed by the reader: the fixed bytes of the fresh-field record and script, every number of the results against
the two arrays, the rules as applied, the placement and the read strips, the quarter multiples of the efficiency
table with no other consumer of its column, the producer of the bound record against its gate, and that a damaged
verdict record fails the replay test.

## Hosted Codex round on 7e8e9963e

| # | Finding | Disposition |
|---|---|---|
| 1 | P1: the replays of the retained verdict records are unmarked, so the nightly tests lane would run historical replays, which the repository guide keeps on demand | Fixed: the three replay tests carry the audit mark, which the tests lane deselects and the on-demand audit gate runs; the two synthetic self-tests stay in the lane |

## Two further readers on 30bea5b56, at the owner's request

opencode-go deepseek-v4.1-flash (high) and vibe on mistral-5-0-flash (max), both "fix first". The free DeepSeek
row of OpenCode refused with its usage limit reached.

| # | Finding | Readers | Disposition |
|---|---|---|---|
| 1 | The reverse track of the read square holds +0.60 to +1.16 in bins 88 to 92, where the results say +1.0 to +1.2; of field 1's first bins after the gap one holds -4.9 and the other -3.6 | both | Fixed |
| 2 | The freshness rule of the script omits the strip at rows 1490 to 1627, columns 1208 to 1726: a square at (1208, 1352) passes it. No listed field reaches above row 1341 | both | Recorded in the results: the script keeps the bytes of its commit, no field is exposed, and a later list needs a successor |
| 3 | The share 0.986 is a difference of medians; the summed bin medians give 0.91 and the median window sum 0.92, and the text set -15.46 beside 0.986 as if they were one measure | DeepSeek | Fixed: the results give the three and say which the record scores |
| 4 | The score weights bins by inverse variance, so an understated variance after the gap would put the bias in that window in every field of the sector | vibe | Fixed: the results state it as an open reading with the control that separates it |
| 5 | The field is a 160 row move on the same columns, the offset tracks lie on those columns, and the placement is checked at one bin | DeepSeek | Fixed: the results say each |
| 6 | The ten per-bin values sum to -15.47 against a window sum of -15.46 | vibe | Kept: each figure ties at its own rounding |

Confirmed by both: the fixed bytes of the record and script, every other number against the arrays, the rules as
applied, the unread pixels of field 1, the efficiency derivation, the bound record against its gate, and the audit
marks with a damaged record failing its replay.
