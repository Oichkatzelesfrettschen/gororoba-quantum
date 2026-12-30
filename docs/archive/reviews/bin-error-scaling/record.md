# Review of the bin error scaling outside its choosing CCD

## Brief

Three claims: all three fields read "tie" under the rule committed before the run; the contrast needs no planted source; the jackknife over seven blocks
gives a fair error. Each reader gets the predictions, the records, the script and the falsifier of each claim.

## First pass

Gemini Neon high read b8ae31d42 and answered "fix first".

| # | Finding | Disposition |
|---|---|---|
| 1 | the shifted control of sector 66 fails by aliasing | Fixed: the all-shift baseline and the overlap stand in their own section, and that tie counts for neither side |
| 2 | the contrast is linear in the flux only at fixed pixel variance and background | Fixed: the page and the map say so, with the measured departures |
| 3 | the jackknife error is miscalibrated beyond its stated limits | Fixed: 400 synthetic arrays a case give a factor of 1.12 to 2.22, and the t distribution with six degrees is named |
| 4 | the self-test accepts three mutants and the script lacks input guards | Fixed: guards and tests that fail on the mutants |
| 5 | the start time of the run has no retained record | Fixed: the sentence is gone |
| 6 | hypothesis: scaling shortens the tails of the offset S/N | recorded as a hypothesis with its falsifier and a held-out test |

These fixes stand in 9b0205536 and 317362e24.

## Second pass

The T3 reader of the free order answered "fix first" and Mistral 5 Flash finished without a blocking finding, both on 317362e24. The fixes stand in a5c5d8ed0.

| # | Finding | Disposition |
|---|---|---|
| 1 | with the standard deviation as scatter the rule would read "holds" | Fixed: the page says so, and why it carries no verdict |
| 2 | the t distribution is named as the reference of correlated blocks | Fixed: the measured rates come first, and the t rate holds for independent normal blocks |
| 3 | `against` accepts a negative error at a zero ratio, and the tail function a negative argument | Fixed, with tests |
| 4 | the held-out falsifier has no threshold, and one of its quantities has no code | Fixed: the rule of two errors decides, and the page names the missing step |
| 5 | the prediction record keeps two wrong sentences | Fixed: a dated correction below the registered text |
| 6 | the 113 percent comes from a source on every offset track in turn | Fixed |
| 7 | Mistral: "within 21 bins of no shift" reads two ways | Fixed |
| 8 | Mistral: an error that is too large makes the ties conservative | Fixed: stated with its condition |
| 9 | Mistral: "straddles the forward track" is true in space and not in the array index | Boundary: the page speaks of tracks in space |

## Last local seat

The Advisor timed out three times on 2026-12-30 and then refused the session, so the fallback list filled the seat. Its earlier routes gave no
report: a spent pool, a free limit, a reader that ruled on no row and a time limit. DeepSeek v4.1 Flash at high effort read e19ba9f2b and answered "fix first".

| # | Finding | Disposition |
|---|---|---|
| 1 | the tie with the aliased control keeps sector 66 from "best", so it does count | Fixed |
| 2 | the held-out falsifier reads an error where the shape numbers have none | Fixed: they compare as numbers, and `shifted_row` takes a spread |
| 3 | the 113 percent comes from sources on all tracks at once, and the sentence on one track has no source | Fixed: the second sentence is gone |
| 4 | claims 2 and 3 of the brief fall to the retained records | Stands: the page and the dated correction limit both |
| 5 | the jackknife bias estimate is as large as the lead of scaling | Fixed: the corrected ratios stand on the page |
| 6 | "undecided" depends on the inflation of the error | Fixed: the page gives the two thresholds, 1.21 and 1.79 |
| 7 | the tolerance of the calibration is never enforced | Fixed: `gain_ratio` refuses, with a test |
| 8 | the docstring of `field_verdict` is wider than its code | Fixed |
| 9 | the second pass names no commit | Fixed |
| 10 | hosted round: the jackknife blocks run in a serial loop | Fixed: `parallel.ordered_map` runs them, and every record reproduces |

## Replays

The self-test, the three field records, the overall record and the exploratory records reproduce under Python 3.14.7.
