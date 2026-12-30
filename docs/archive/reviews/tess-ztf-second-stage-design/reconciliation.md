# Reconciliation: design of a ZTF stack as the second stage for TESS peaks

Each finding carries a disposition: survives (with the fix), refuted (with the evidence) or boundary.

## First reader (on `fda5777b3`)

| Finding | Disposition |
|---|---|
| The manifests are half difference images (median 7.6 to 7.8 MB) and half PSF files (5.8 kB); the pooled median and the bytes of a small cutout were wrong | survives: verified by suffix; cost section rewritten |
| "The shell bars recover 67" read the single-bar column; the shell bars recover 127 | survives: verified; fixed |
| Check 3 could not fail on the retained detections; check 1 had no count; check 2 ignored three comparisons; check 4 should use the body's color | survives: each rewritten with counts and bounds |
| Offset and reversed cells differ within a place; the Gumbel bars came from 80 cells; the code's tail is exponential | survives: rank bound 1 / 81 by one null; both tail families from 161 cells |
| The depth comparison mixed frame counts and two definitions of S | survives: the source-scaling column removed, three caveats stated |
| The V scale may read 0.2 to 0.4 mag bright | survives: stated, with 0.36 e/s |
| Independence breaks for fixed residuals and ghosts | survives: stated |
| The design reduces to a two-stage screen with a Bonferroni bound, extreme-value tails and inverse-variance stacking | survives: named in the text, without citations that were not opened |

## Second reader (on `a6bdf2c2b`)

| Finding | Disposition |
|---|---|
| Every other number, the bounds and the Poisson counts recompute | holds |
| The exponential-tail bars read 9.11 and 9.96 by the code's formula, not 9.04 and 9.94 | survives: the first computation took the upper half with its median; recomputed with the code's definition and fixed, costs 0.10 and 0.11 mag |
| N p counts the independent part alone when TESS selection correlates with residuals | survives: stated, with a class split the stack's prediction record must fix |
| The cutout geometry had an unnamed padding and left fixed against per-image cutouts open | survives: one cutout per image on the reference track; the terms are named |

## Last reviewer (on `dc2d2dbb6`)

| Finding | Disposition |
|---|---|
| The named terms of the cutout sum to 872 px and 440 px, not 856 and 424 | survives: fixed, with 14.7 arcminutes and 0.43 to 0.51 GB |
| Check 1's count of 2,000 cells is not known to exist, and neighboring cells share pixels | survives: the count is left to the computation, the error comes from a block jackknife, and the check is unread below 500 cells |
| The pull request text overstated what the readers recomputed | survives: corrected |
| No test ran on the branch | survives: the test of the module that names this directory ran |
| The tail bars pool two nulls that differ | survives: stated as an assumption |
| Check 3 should use the 3 by 3 blocks a small cutout holds | survives: rewritten |
| No README sentence | survives: added |

## Hosted round (on `759e6bba4`)

| Finding | Disposition |
|---|---|
| A fit that passes at p = 0.01 is not validated at 0.05 / 142 | survives: a passing fit sets no detection bar; the design's bar is the rank bar pooled over places, which needs 20 or more null cells a place |
| The small-cutout check passed a total loss of recovery | survives: check 3 now carries the absolute power standard of the stack records at r 21.4 and 21.8 and a bound on the bar's range |
| The cutout sizes omit the orbit family's displacement | survives: the code's formula is stated, the sizes are lower bounds, and the earlier fix to 872 px is withdrawn (the code pads 12 px, so 857 px without the displacement) |
| The cell on 2007 XV50 distorts the standardizing | survives: cells within 3 arcsec of a catalogued body are dropped first |

## Read state

The second seat of the free pair did not answer (its high variant had no route). No outside reader other than
the hosted round read the commits that resolve the second reader's and the last reviewer's findings, and none
read the commit that resolves the hosted round's.
