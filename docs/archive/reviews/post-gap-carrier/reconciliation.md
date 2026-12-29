# Reconciliation: per-bin patch tables of sector 59 and the column band

Record under review: [post-gap-carrier-results.md](../../../evidence/tess-tglc-star-model/post-gap-carrier-results.md),
its [prediction](../../../evidence/tess-tglc-star-model/PREDICTIONS-post-gap-carrier.md) and
[post_gap_patches.py](../../../evidence/tess-tglc-star-model/post_gap_patches.py). Brief: [brief.md](brief.md). Review
tier T3 (over 300 changed lines). Each finding was checked against the source or replayed before its disposition.

## First pass: agy (gemini-4-neon-high) on 94485f830, verdict "fix first"

| # | Finding | Disposition |
|---|---|---|
| 1 | The self-test accepts ten mutants across the window, surface, frame, profile and verdict functions | Fixed in e8944fafa: each has a check; 17 mutants were run and rejected |
| 2 | The spread between windows is laid on the background median; the core-less-annulus sums differ by 6 percent while the amplitudes differ 2.4 times, so the pixel weights carry it | Fixed in e8944fafa and 6e153f73d: replayed (-7.15, -7.25, -7.52, -7.06), stored under `reported.windows`, and tested by CW-1 |
| 2b | The one-sided windows accept four samples on one side and change the weights, which the prediction does not state | Fixed in 6e153f73d and a4879ca82: stated in the results and in the module docstring; the prediction keeps its bytes |
| 3 | The README, the title and three consequences state post hoc findings without a label | Fixed in 6e153f73d: title, README sentence and section headings carry the label |
| 4 | Five numbers do not tie (a dropped sign, an undeclared column range, 11 for 11.8, the speed, two numbers from the table alone) | Fixed in 6e153f73d and a4879ca82: each is a key or stated arithmetic; the speed is 2.59 pixels a day |
| 5a | The read omits the forward and reverse tracks that the prediction lists as reported | Fixed in e8944fafa: `reported.forward`, `reported.reverse` |
| 5b | The verdicts compare rounded values, the sample gain sits on its threshold, and one lookup lacks a guard | Fixed in e8944fafa (guard); boundary: the rounding and the threshold are stated under Limits |
| 5c | The square's surface drops zero-spread pixels where the patch fit floors them | Boundary: stated under Limits; the table keeps its bytes |
| 6 | The smooth share cannot separate a smooth surface from a column band | Accepted: stated under Consequences; the reader's ratios for model bands were not replayed |
| 7 | The prediction precedes the read | Confirmed |
| 8a | The offset tracks split by patch center and the amplitude steps with it | Replayed and adopted: `tracks_by_center_column` |
| 8b | The reverse track changes sign as it crosses the band | Replayed and adopted: `reported.reverse` |
| 9 | The factor of 2.82 comes from the inverse-variance weights (a model with raised variances) | Tested: CW-1, recorded before its run, gives 0.89, 0.78 and 1.03; the reader's model is named among its prompts |
| 10 | The curvature across columns is ten times that along them | Adopted: stated with the table's fields |
| 11 | Amplitude and log variance correlate at -0.43 across the offset tracks of bin 0 | Replayed (-0.431) and stated under Limits |
| 12 | The +40.56 of the earlier-side window comes from bins 0 to 9 among the earlier frames | Adopted without the reader's frame count, which was not replayed |
| 13 | Conjecture: the other gap fields show the excess only near a strap triplet | Open: named under Limits as the cheapest next test |

## Second pass: opencode (DeepSeek v4.1 Flash, high) on 6e153f73d, verdict "fix first"

| # | Finding | Disposition |
|---|---|---|
| 1 | The self-test accepts ten further mutants (one-sided thresholds, the level, surface weights, the core in the annulus, frame weights and level, the column variance, a floored center, the gain boundary, a wider band) | Fixed in a4879ca82: 31 mutants run and rejected |
| 2 | Two values of the bin -10 row are wrong, "0.3 to 0.6 above the rest" does not hold for one pair column, the speed is 2.59, "three pairs" for twelve columns, the pixel count varies by bin | Fixed in a4879ca82 |
| 3 | The docstring says the windows change the background alone | Fixed in a4879ca82 |
| 4 | A missing scored quantity reads "fails" | Fixed in a4879ca82: "no test"; the scored keys of `sector-59.json` are unchanged |
| 5 | The column arithmetic is right; the CW-1 table prints "holds" although one clause fails | Fixed in a4879ca82: the column is the ratio clause, and CW-1 as recorded fails |
| 6 | Readings under "What the table shows" lack a label | Fixed in a4879ca82: the heading and the evidence paragraph label them |
| 7 | The kernel leak bounds a source on the track alone | Accepted: stated under Consequences |
| 8 | In bins 4 to 9 the patch holds none of the twelve columns; the level and column 78 correlate at -0.99, so pairs, wing and level are confounded | Accepted under Limits; the raw-flux columns of e9cdd2769 show the level and the band as one response |
| 9 | Step 1's "10 of 56" argument holds for the two-sided window alone | Adopted: stated |
| 10 | Conjecture (a): the level and the band are one scattered-light response | Tested in part: the raw band is 0.08 to 0.10 of the raw level over bins 0 to 15 |
| 11 | Conjecture (b): the offset median removes the band from a score only in part | Open: stated under Limits as unmeasured |
| 12 | The table holds the full forward and reverse tracks, the per-track tails and the frame fields over all bins | Boundary: the record reports the ten bins after the gap; the table is retained for the rest |

## Third pass: the Advisor on a4879ca82

| # | Finding | Disposition |
|---|---|---|
| 1 | The pull-request body is stale | Fixed with this record |
| 2 | Numbers of CW-1 come from scratch scripts | Fixed in e9cdd2769 and the commit after it: `share` writes `column-share-59.json`, with a self-test case |
| 3 | CW-1's prompts omit the reader's model; `verdicts()` changed after the read; the README gives the holding clause alone | Fixed in the same commit as this record |
| 4 | Findings without a disposition (agy 10 to 13, opencode 9 to 11) | Fixed: the rows above |
| 5 | Raw flux: does the band appear before the star model | Run: `raw_columns`; the band is 0.08 to 0.10 of the raw background level |
| 6 | The citation's author and the list's indexing | Author resolved through OpenAlex; the indexing stays open and is stated |
| 7 | Full digests of the table and the profile | Fixed |

## Hosted round: Codex on 9a4faf883, four threads

| # | Finding | Disposition |
|---|---|---|
| 1 | `frame_rows` and `column_profile` loop serially over independent bins | Fixed in 0396813c8: both map through `parallel.ordered_map`; the reruns of `measure` and `columns` at that commit give an identical table and the same profile digest |
| 2 | A control bin without a profile counts as quiet in CW-1 | Fixed in 0396813c8: the quiet clause reads "no test" without full coverage, with a self-test case; the retained profile covers every bin |
| 3 | The sample gain of PG-1 subtracts two medians where the prediction asks a median gain | Fixed in 0396813c8: `core_gain` is the median of the paired gains (4.0, the same verdict), with the reader's counterexample as a self-test case |
| 4 | "No field-wide surface carries it" exceeds what PG-5 tests | Fixed in 0396813c8: the README and the results name the fitted quadratic |

## Follow-up: the handbook sources (a prose change to the results)

Three recomputations of every number in the merged results against the JSON files (Haiku agents, one per part)
found two misstatements, both corrected: the column variances of the weighted profile, and a median printed as
-9.83 for -9.835. One reported mismatch was refuted: the earlier sample gain of PG-1 is (27.5 - 27.5) + (32 - 28) =
4.0, as the results say.

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | agy (gemini-helium-medium) on e99ec1e41, "proceed" | The handbook gives no share for layer M1 | Fixed in ada455a91 |
| 2 | agy | "A seventh to a third" is nearer an eighth to a third | Fixed in ada455a91 |
| 3 | agy | The TESSreduce quotes were not supplied as local sources | Fixed: the paper's HTML, `cat_mask.py` and the list were downloaded and the quoted strings found; sections corrected to 3, 3.1 and 3.3 |
| 4 | The Advisor | Sector 19's track ends 8.5 columns from a strap, inside the radius used for sector 73 | Fixed: the distances are stated and the orbit-start columns named as not computed |
| 5 | The Advisor | The handbook's 8 to 10 percent holds at 1 micron | Fixed: "comparable to", with the bandpass named |
| 6 | opencode (iceman-free) on ada455a91, "proceed" | "Sector 19 has no offset bias" has no source in the change | Fixed: the after-gap common parts of sectors 19 and 73 are cited from bin-order-results.md, and the small part of sector 73 is stated against the hypothesis |
| 7 | opencode | The handbook gives shares by strap type, not by layer | Kept: the sentence says the handbook gives no separate share for layer M1 |
| 8 | A sweep for stale text | Three records still call the cause of the sector 59 bias open | Fixed: one pointer sentence in each |

| 9 | Codex hosted round on 889b546a8, one thread | The pointer in detector-falsification.md says the tables refute a field-wide surface; PG-5 fits a quadratic only | Fixed: narrowed to the quadratic surface, with higher orders named as untested; thread resolved |

The free pair returned one report: the first seat's variant had no route and its fallback ran.

## Checks on the head

    "$PYTHON" -B docs/evidence/tess-tglc-star-model/post_gap_patches.py --self-test                      passed
    ... read post-gap-carrier/patches-59.npz --check post-gap-carrier/sector-59.json                    reproduced
    ... share post-gap-carrier/patches-59.npz post-gap-carrier/columns-59.json --check ...               reproduced
    ruff format, ruff check, mypy (pinned) on the script                                                clean
    ci/check_us_spelling.py origin/main                                                                 passed

The `measure` and `columns` runs need the cutouts on the compute workstation and were run there at the commits the
results name, and again at 0396813c8 with identical output.
