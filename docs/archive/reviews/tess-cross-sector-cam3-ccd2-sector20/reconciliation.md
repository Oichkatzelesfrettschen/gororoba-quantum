# Review reconciliation: the sector 20 read of the camera 3 CCD 2 peak

Tier T3. The registered outcome ("not seen", both predictions hold) was confirmed by both outside readers and
did not change. Every finding below concerns the exploratory text around it or the gate repair that rides on the
change. The prediction record was merged before the one data request; no reader saw a pixel before that.

## First reader: agy, Neon high, on `f5dd2f0c1`

| # | Finding | Disposition |
|---|---|---|
| 1 | The exploratory odds factors (2.0, 3.0, 6.1) form a one-sided tail ratio, which favors "no body" at any interior rank, and assume exchangeable places | Survives. The factors are removed; the registered factors stay with binomial intervals and a caveat on their independence. |
| 2 | The edge and bin-count hypothesis for the excess near the family's place is refuted: a saturated column and bright stars in the rows below the family's damp seven registered places | Survives. The record carries a table by offset rows, the saturated pixels recomputed from the pinned cube, and the counts regrouped by row band. The reader's CPU replay (170 bins at every pixel, 3 px inside the frame) is cited as the reader's and is not rerun. |
| 3 | The ring table's 99th percentiles use a step quantile | Survives. Every ring cell uses linear interpolation. |
| 4 | No request time in `provenance.json`; the one-attempt download was a wrapper; the neighbor rule covers sector 20 bins alone | Survives. The three sentences are corrected. |
| 5 | "3.5 to 3.7" is a rounding of rounded cells, and the stand-ins are unnamed | Survives. Now 3.6 to 3.7 on the two stand-ins with the sector 19 tracks and 2.2 to 2.7 on the three shaped like sector 20. |
| 6 | The README sentence drops "12 of 16 for the tracks injected" | Survives. Restored. |
| 7 | One rank differs by 1 in 1,577 when recomputed from the rounded table | Boundary: rounding of the table, no code error. |
| missing | An injection between members | Not run; named in the record's closing list and queued as its own work with a prediction record first. |
| missing | A read with the bright pixels masked, and the split by offset rows | The split is in the record. The masked read is not run; it is named in the closing list as the read that costs no download and is queued as the next read. |
| missing | `rerun` of the family is absent from `provenance.json` | Boundary: `rerun` rebuilds a family beside the saved one and compares bytes; the read does not use it, and the family file is pinned by digest. |
| missing | Numbers without a tracked table (family span, track extent, bin spread) | Survives. The record marks them as read from the pinned family file. |
| caveat | The registered places rank among 1,576 or 1,776 places that include the high scores near the family's place; the family's place ranks among 1,312 | Survives. A bullet states the three thresholds (3.12, 3.28, 3.10). |
| caveat | Half of the 16 injected members are the family's companion members | Boundary: the registered rule takes evenly spaced members of the whole family; the record states the tracks are members' exact tracks. |
| caveat | `score_images` clips without subtracting the frame median, which the reader computes as a positive `null_mean` | Boundary: the engine is outside this change and the reader's figures are not rerun; the question goes with the masked read. |

## Second reader: the paid DeepSeek seat (`opencode-go/deepseek-v4.1-flash`, high), answering `auto-t3`, on `08f3cb22a`

| # | Finding | Disposition |
|---|---|---|
| 1 | The own-place injection adds flux to pixels that already hold any body, so "a body of 0.26 e/s would have left the place at 3.2 to 4.1" is no exclusion; 4 of the 16 scores do not exceed every ring's 99th percentile; "fainter than about 0.2 e/s is not reached" is too broad | Survives. The sentences are removed and the table is described as a response to added flux. The control the reader names was run: `subtract` removes a body along each track and ranks the score left from below, with two stamped prediction records tracked beside the tables. |
| 2 | The gate test misses `from gororoba_quantum import parallel` and can match an import inside a string | Survives. The test walks the syntax tree; planted cases cover the dotted form, the `from package import` form, a subpackage, a docstring and a relative import. It fails on the old import and passes on the repaired one. |
| 3 | The row table puts the counts of dy at or below 0 in the row of dy at or below -8 | Survives. Regrouped: 3, 5, 7 of 7; 1, 2, 2 of 2; 1, 3, 3 of 7. |
| 4 | "neither rank reaches 0.01" contradicts the one reversed uninjected hit; "is the median" is 0.02 off | Survives. Both sentences are corrected. |
| 5 | The saturation figures are approximate and name no statistic | Survives. The record gives the threshold, the statistic and the extent from the pinned cube. |
| 6 | The binomial intervals assume independent injections | Survives. The caveat is in the record. |
| missing | The own tables hold no reversed rank | Survives. Stated beside the table. |
| missing | A tracked reproduction of the first reader's CPU replay | Boundary: cited as the reader's; the facts the record relies on are recomputed from the pinned cube. |
| question 4 | A masked or local star-model read of the existing cutout decides more per byte than the full-frame download and should come first | Adopted as the next read; the record's closing list says so. |

## The Advisor, on `a5a65d8b9`

| # | Finding | Disposition |
|---|---|---|
| 1 | The subtraction control is headlined beyond its stamped criteria: the first record counted fewer than 8 of 16 as no exclusion (0 found), the second required 8 or more (6 found), the 5 percent column is in neither, and the midpoint statistic was chosen after the first run on the same pixels | Survives. The lead, the README sentence and the closing state the registered outcome alone and say the controls exclude no flux read; the section calls the control inconclusive at 0.50 e/s and the midpoint counts a description. No further statistic is added. |
| 2 | One track ranks at 0.992 from below as observed, an upper tail under 0.01, beside "no evidence favors a body" | Survives. The record names the two neighboring tracks (0.992 and 0.989), their multiplicity (2 of 16 read, of 84, on a statistic chosen after the result) and the registered rank of 0.239; the tie to the ring excess is marked a hypothesis; the closing says "no registered statistic". |
| 3 | The prediction files of the control exist in scratch alone; the pull-request text is stale | Survives. `subtracted-own-predictions.txt` is tracked beside the tables; the pull-request text is rewritten. |
| 4 | Every reader item needs a disposition, and the answering model of the second seat a name | Done in this file. |
| 5 | The masked read and the between-member injection are work to queue, each with a prediction first | Queued outside this change. |
| 6 | Byte identity of every registered table at head; a subpackage case in the gate test | Done: `forced.tsv`, `forced-places.tsv` and `injections1-{0,0.26,0.4,0.5}.tsv` are rewritten byte for byte by the changed scorer; the test's package set includes the subpackages and a planted subpackage import. |

## Hosted Codex round, on `6ea235825`

| # | Finding | Disposition |
|---|---|---|
| 1 | `subtract` counts a track with no rank (no score at its midpoint, or no far place) as a track above the 1 percent rank, so an unread control prints "0 of 16" | Fixed: `low_counts` counts the finite ranks, the summary gives them as its denominator, and the command exits with an error when a track is unread. The six tracked tables hold 16 finite ranks each and are unchanged. |

## Checks at the head that carries these dispositions

- `pytest tests/ci/test_sources_gate_partition.py tests/test_tess_blind_s19_cross_search.py tests/test_tess_blind_s19_cross_data.py`: 71 passed.
- The docs type gate (gate `sources-122` of `ci/gates.json`) exits 0 on this tree merged with `main` at `380d1e440`; on `main` before this change it exits 1.
- Pinned ruff format and check, pinned mypy on the two changed test files, the spelling check and the Markdown link check pass.
- Not run: `aer_width_sweep.py` itself (it needs the card's simulator), the other gates of `ci/gates.json`, and any outside read of the head that carries the subtraction control and the Advisor's corrections; the hosted round is that head's one outside reader.
