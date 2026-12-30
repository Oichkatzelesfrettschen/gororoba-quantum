# Review of the scatter after the orbit gap of sector 59

## Brief

Four claims: 89 to 95 percent of the scatter of a half bin comes back in disjoint cadences; the shared part is fixed to the pixels and grows with the background; the pixel weights
do not make it on two fields; the page excludes and leaves open what these tests allow. Each reader gets the predictions, the arrays, the script and the falsifier of each claim.

## First pass

Gemini Neon high read db4368e6b and answered "fix first".

| # | Finding (first reader) | Disposition |
|---|---|---|
| 1 | the level fit accepts a constant step and a rising ramp as "follows the level" | Fixed in b3dfcbc22: a fit on bins 0 to 9 alone, a constant alone, and both mutants in the self-test. Refuted in part: the made-up rising ramps read "neither" for their residual |
| 2 | columns or a smooth background can scatter the tracks through the pixel weights | Tested: registered in bc6e342c1, "the weights do not" on the far field and field 2 in 0eeda72b8. The read square stays untested |
| 3 | 26 tracks of the read square leave the shares through readings that no share uses | Fixed: the page gives the shares of all 84 tracks beside the registered ones |
| 4 | the reading of field 2 names a cause for a coincidence | Fixed: "coincide", with the strap correlation beside it |
| 5 | the inputs that both halves share are not listed | Fixed |
| 6 | the mean column move reads 0.16, not 0.15 | Fixed, with its error |
| 7 | the dominance metric and the exclusion of a constant term are misstated | Fixed |
| 8 | hypotheses: the constant is the subtracted background; the noise is photon noise | Boundary: both stand on the page with their falsifiers |

## Second pass

The T3 reader of the free order answered "fix first" and Mistral 5 Flash "proceed", both on b3dfcbc22. Both reproduced the three records.

| # | Finding | Disposition |
|---|---|---|
| 1 | no test asserts the verdicts of the window fit, and the text does not say which fit reads the ramp | Fixed: the self-test and a unit test assert both fits, and the text names them |
| 2 | the run section points field 2 at the inputs of field 1 | Fixed: a dated note below the registered text |
| 3 | both: no control plants a smooth background, which the page excludes | Tested, and the page narrows: a background smooth over 24 pixels is lost at equal weights, one over 3 to 12 pixels is not |
| 4 | a rerun that differs from the retained halves would pass | Fixed: the script refuses it |
| 5 | noise correlated beyond a half bin and shared inputs are missing among the open causes | Fixed |
| 6 | the equal weights raise the scatter | Fixed: the page says so |
| 7 | the 26 tracks miss values of three column moves alone | Fixed |
| 8 | Mistral: the row of FH-5 hides that the registered fit accepts a step | Fixed: the row says so |

## Replays

The self-test passes, and verdict.json, window.json and weights.json reproduce under Python 3.14.7.
