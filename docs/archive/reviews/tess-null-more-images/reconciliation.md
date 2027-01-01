# Reconciliation: the detection rank on sixteen further TESS images

Pull request 1680, tier T3 by the number of changed lines. The brief of the second pass is [brief.md](brief.md); the first pass read the same five claims.

| Pass | Reader | Head | Verdict |
|---|---|---|---|
| 1 | agy, gemini-4-neon-high | 182aad6c7 | fix first |
| 2 | opencode, deepseek-v4.1-flash | a4b1be255 | fix first |
| 2 | andorra, qwen4-35b | a4b1be255 | fix first |
| 2 | vibe, zai-glm-5-3 | a4b1be255 | fix first |
| - | the Advisor | 673d3f16e | fix the points below first |
| 3 | hosted Codex | e775f65f0 | one finding |

The report of vibe was read from its session journal, since its run left no report file.

## First pass

| # | Finding | Disposition |
|---|---|---|
| 1 | three figures of the table are misrounded; the spread between images is not smaller than in simulated noise | Fixed in 549eb52e5 and bb9935d0c |
| 2 | the seed of the reader's test belongs to another test | Fixed: values 507 and 508 of the draw, in the ledger of seeds |
| 3 | the t limit does not fit skewed shares; the second look, the shared detector and the fields at the edge are not named | Fixed: a bootstrap limit and the three limits stand beside the table |
| 4 | the band of the extension loses both its ends; images without a score vanish; an empty set gives NaN | Fixed, each with a test |
| 5 | four index products of the reader can wrap in 32 bits or leave a tile unwritten | Fixed: widened first, the loop beyond 32 bits, tiles by the side of the box |
| 6, 7 | the limits of the amendments; comments | Fixed in words |

## Second pass

| # | Finding | Readers | Disposition |
|---|---|---|---|
| 1 | the bootstrap limit misses a known mean more often than 2.5 percent | opencode | Confirmed by a simulation of its own, 3 to 7 percent on chip 4; the page says so, and `more_images.py coverage` gives the figures |
| 2 | "1.2 percent is not excluded" holds for chip 4 alone | andorra, vibe | Fixed |
| 3 | the extension is decided for each chip, and the prediction sends both | opencode | Fixed, with a test of unequal chips; both were in the band, so the run stands |
| 4 | the extent is the longer side here and the area in the earlier scorer | opencode | Stated with the rates by area: 0.49 and 0.81 percent, F4 holds either way |
| 5 | the equality of the fetch and of the reading leaves no file | all | Fixed: both held fields fetched again, the four fields of TESScut hashed, all 4,000 tracks read again and compared in every field; kept in more-images-checks.json |
| 6 | skewness 2.2 does not return | all | Fixed: 1.9, or 2.1 corrected |
| 7 | the fields "at the edge" need a definition | all | Fixed: further fields whose columns overlap those of the held one; a test holds the figures |
| 8 | the limits, the first rank and F6 are not pinned by a test, and no test sees F2, F4 or F6 false | andorra, vibe | Fixed: the table stands in the test, and each prediction fails on rows made for it |
| 9 | an uncovered field stops the run, where the prediction leaves it out | andorra, vibe | Fixed; no field was uncovered |
| 10 | F1 did not compare the extent | opencode, vibe | Fixed: every recorded field |
| - | the first rank's limits "hold 1 percent" reads as under it | vibe | Fixed: the upper limits are 1.27 and 1.52 |
| - | a form that returned 32,000 rows is named in the brief alone; "75 and 54 percent" lacks its quantity; the replay gives the table alone | andorra | Fixed in words on the page; the brief stays as it was read |
| - | the fetch keeps a field that TESScut had sent | opencode | Fixed: a field without the name of its object is fetched again |
| 11 | rounding of the record could move a pass | opencode | Refuted: 115 and 130 passes at 0.0082 and 156 and 188 at 0.01 before and after rounding |
| 12 | the reader's test meets no index beyond 32 bits and is skipped without a card | opencode, andorra | Boundary: such an image needs more memory than the card has; the switch to the loop is tested |
| 13 | rows of the first image were seen before the reader changed | opencode | Boundary: the amendment says so |

## The Advisor

| # | Finding | Disposition |
|---|---|---|
| 1 | the test of an image without a score no longer reads the extension | Fixed: read again |
| 2 | a field left out for its coverage would leave the count of images read | Fixed: its tracks are kept without a score, with a test |
| 3 | before the run F1 compared four fields and not all | Fixed in words |
| 4 | the rates by area come from rows that are not kept | Fixed: the page says so |
| 5 | rows missing from this record, and a wrong model name | Fixed |
| 6 | the lanes ran two commits back | Fixed: run again on the head that is merged |

## The hosted round

| # | Finding | Disposition |
|---|---|---|
| 1 | the bootstrap of the coverage stage runs 36,000 independent estimates one after another | Fixed: matrix products by blocks, mapped through parallel.py; 6 s for 36 s |
