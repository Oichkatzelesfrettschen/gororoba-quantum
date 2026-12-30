# Review of the censored ranking study and the prefix box search

## Brief

Four claims: the combined ranking recovers .60047 against .55971 on a constructed noise law; the median of five comparisons resists one contaminated comparison and no contrast sees equal contamination;
the prefix sums give the scores and the order of the sparse scan; no surveyed source supplies the joint exposure table. Each reader gets both pages, the replays and the falsifier of each claim.

## First pass

Gemini Neon high read 4f85aaedf and answered "fix first".

| # | Finding (first reader) | Disposition |
|---|---|---|
| 1 | block 1 of the box page misreads empty and out-of-range intervals | Fixed in ed0d7cd2e: the degenerate templates run through schedule and scan on both paths |
| 2 | the naive arm leaves out the exposure of the new survey | Fixed in ed0d7cd2e: the registered arm stays, an exploratory arm with exposure recovers .53960 |
| 3 | two catalog links answer 404 | Fixed: both use the current catalog address |
| 4 | the false-alarm prediction passes on scale alone; missed() stands apart | Fixed: both are said on the page, and the refusals have a test |
| 5 | block 2 checks one path, fixes the length and does not bound the phase | Fixed in ed0d7cd2e |
| 6 | hypothesis: unscaled log odds overweight the prior | Tested: registered in ee1c04428, it holds in 10 of 10 scrambled panels, mean gain .01686 |
| 7 | the five comparisons have unequal false-positive rates | Fixed: a table at an equal rate |

## Second pass

The T3 reader of the free order answered "fix first" and Mistral 5 Flash "proceed", both on cf869ed40. Both reproduced the tables.

| # | Finding | Disposition |
|---|---|---|
| 1 | an edge term taken from the first run of a template passes every control | Fixed: templates with several runs meet the dense reference, and that mutant fails |
| 2 | "derivations only" contradicts the correlated replay of the same page | Fixed |
| 3 | no control pins the cutoff on singular values | Fixed in part: the replay asserts the retained rank. Boundary: that rank holds for every cutoff between 9.3e-15 and 3.3e-3 in the correlated replay, and between 3.8e-15 and 0.11 in the diagonal one |
| 4 | the median loses its lead at three contaminated comparisons | Fixed: said below the table |
| 5 | hypothesis: the calibrated weight depends on the spread of depths | Boundary: the page names the depth law and claims no other |
| 6 | Mistral: the registered sentence on equal contamination leaves the target out | Fixed in the result text; the registered text stays |
| 7 | Mistral: thresholds set on the test empties are no frozen-threshold evidence | Boundary: the page marks them exploratory |
| 8 | Mistral, hypothesis: the lead over whitening alone rests on one panel | Tested: it holds in ten of ten scrambled panels |

## Last local seat

The Advisor timed out three times on 2026-12-30 and then refused the session, so the fallback list filled the seat. Its earlier routes gave no
report: a spent pool, a free limit, a reader that ruled on no row and a time limit. DeepSeek v4.1 Flash at high effort read 5d94e8513 and answered "fix first".
It let 14 of the 15 dispositions stand and reran all five blocks.

| # | Finding | Disposition |
|---|---|---|
| 1 | the range of cutoffs in row 3 holds for the diagonal replay alone | Fixed: both ranges stand there |
| 2 | "only the fixed-rate comparison" leaves out the frozen thresholds | Fixed: the page gives both leads |
| 3 | the third block reproduces three known values, not two | Fixed |
| 5 | hosted round: the ten panels run in a serial loop | Fixed: they map through `parallel.ordered_map` |
| 4 | hypothesis: the lead holds at rates matched on a third block | Boundary: the ten scrambled panels test the lead at matched rates |

## Replays

Each Python block of both pages exits 0 under Python 3.14.7. The Pi Mensae arm needs a file that this repository does not hold.
