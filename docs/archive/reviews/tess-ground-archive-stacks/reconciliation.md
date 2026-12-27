# Review: two sector 19 peaks in ground archives

Tier T3 by the diff and by its numerics. Each reader was asked to refute the claims of the [Pan-STARRS1 results](../../../evidence/tess-tglc-star-model/po175-ps1-stack-results.md) and of the
[CCD 4 record](../../../evidence/tess-tglc-star-model/PREDICTIONS-blind-s19-ccd4-ztf-stack.md).

| Reader | Head | Outcome |
|---|---|---|
| agy, `gemini-4-neon-high` | 3a3489e8b | the body confirmed; 9 findings, 3 of them defects of the stack's code |
| OpenCode Zen, Iceman free | 26d9fb283 | the CCD 4 body confirmed; the color -0.1 is a reading error |
| agy, `gemini-4-neon-high` | 26d9fb283 | the same reading error found independently; comets missing from the catalog query |
| agy, `gemini-4-neon-high` | d0c9f93e0 | both confirmations and the resonance hold; 5 findings, all accepted |
| agy, `gemini-4-neon-high` | 9c85a6c80 | the fixes: order, night weights, tracklets and resonance hold; 7 findings, all accepted |

The run ended with exit 5: the state file shows two worktrees that other sessions created in the shared repository, and no change to the reviewed tree. The CCD 4 readings did not exist at that head.

## First reader

| Finding | Disposition |
|---|---|
| 1. The CCD 4 brightness uses a scale 0.41 mag brighter than the one its flux was measured on | confirmed in the stage 3 results and the cross-sector record; amended before any score (b4b267861) |
| 2. The CCD 4 rules leave no verdict when r = 21.4 passes and 21.8 fails | confirmed; the amendment states the bound for each outcome |
| 3. The sky level includes static sources, which lowers S and reddens g - r by 0.09 | confirmed for S: the null mean moves to -0.12. The color did not follow: it moves from 1.08 to 1.14 |
| 4. S over the null offsets has a spread of 1.30, so the errors are too small | confirmed: 1.32 after the fixes; stated, and carried into the error of g - r. The verdicts use null cells, not units of S |
| 5. The inverse of the asinh scale is never called | fixed, with a test through `read_image` |
| 6. The first of two warps is kept, not the fuller | fixed, with a test |
| 7. No test checks the mean and spread of S on noise | fixed: a white-noise test and a test that static sources leave the sky unchanged |
| 8. "The body and its orbit rest on two surveys" overstates | reworded: the images confirm the ZTF orbit carried back, and measure none independently |
| 9. Numbers without a retained file: 0.69 +- 0.08, 45 exposures, the orbit's error, 158 px and 5.3 | the first is replaced by 0.67 +- 0.10 from a retained table, the second removed, the third named as constants of the code, the last two marked in the amendment |

Three conjectures of the reader stay untested: that the offset in declination is constant in time and so belongs to the images' frame, that the body's color places it among the very red high-inclination objects, and that the scatter between exposures
falls once stars of the same cutouts calibrate the flux. All three need star matching in the retained cutouts.

## Second and third readers (head 26d9fb283)

| Finding | Disposition |
|---|---|
| g - r = -0.1 leaves out the assumed color of 0.65 | fixed: 0.57 +- 0.22 (985bf0468) |
| The JPL query leaves out comets | asked again with comets: C/1999 N2 alone, V 31, at least 6,633 arcsec away |
| A stacked Pan-STARRS1 image without data gives a zero scatter and marks nothing as static | fixed: such an exposure gives no map, with a test (cf0ed089f) |
| The control's null offsets have mean 0.34 and spread 1.40 | stated beside the target's -0.12 and 1.32 |
| The Pan-STARRS1 magnitudes share the color error | refuted by injections of known magnitude |
| A warp is chosen again after an injection, by its weight | boundary: an injected source can only mask pixels of its own warp, which lowers its recovery and leaves the nulls as they are |
| The tail probability is an extrapolation of a fitted law | boundary: the verdicts require the home cell above every null cell as well, and no result rests on the size of p alone |
| The files of injected cells carry the bodies in their null cells | boundary: their names say `inject`, and every bar is read from the file without them |
| The column `btjd` counts from UTC | boundary: every reader of the column in this folder takes it as UTC, and the 69 s to TDB is 0.05 arcsec of the body's motion |

## Fourth reader (head d0c9f93e0)

| Finding | Disposition |
|---|---|
| 1. The star calibration counts warps twice, takes exposures without weight and an unweighted median | fixed: each exposure is scaled by its own stars and weighted as the stack weights it. r moves from 22.28 to 22.22, g - r from 0.52 to 0.51 +- 0.23 (with the next reader's point 4). For 2018 PO175 the table of the earlier falsification stands in its place |
| 2. The catalog and tracklet checks, S = 19.32 and 0.25 arcsec have no retained file; a filter on semimajor axis could miss a lost object | fixed: scripts, outputs and digests are retained. The check had compared all 4,475 short-arc objects beyond 20 au at their own last night; the text named three of them. The box of the tracklet search is widened to hold the track back to 1996 |
| 3. The far-peak amendment came one second after the first image, and its bar for two tracks is uneven | fixed: the order is stated as git shows it, and each track pays for two looks. Rewritten before any cell was scored |
| 4. The errors leave out the measured spread of S | fixed: 1.28 for Pan-STARRS1 and 1.14 for the seasons |
| 5. Planet centers with system masses, and an epoch 69 s off | fixed and run again: 60 of 60 orbits librate, over 48 to 57 degrees where the first run read 60 to 69 |

## Fifth reader, on the fixes (head 9c85a6c80)

| Finding | Disposition |
|---|---|
| 1. The short-arc check leaves out nominal semimajor axes under 20 au | the text states it: the claim is narrowed, and the check stays as it ran |
| 2. The Palomar search box is smaller than the body's motion in its window, and no footprint is tested | fixed (windows of 10 days, a box of 0.6 degrees, the image's own corners) and run again: three images on two nights, where the first count was four |
| 3. 7.7 au mixes two distances | fixed: 8.6 au |
| 4. Stars are pooled by number, not by exposure | fixed: r 22.28 to 22.22 |
| 5. The error of g - r leaves out the scatter of the stars | fixed: 0.23, printed by the module |
| 6. The width test of the far peak weights its reference star without the night weights | fixed before either home cell was opened, with a test; the two-look bar is now applied by the code as well |
| 7. The seasons' printed flux error lacks its factor of 1.14 | the results table states the arithmetic |

The run of the fourth reader ended with exit 5 for branch-tracking entries of the shared repository alone. Open from the reader's list: one orbit fitted to all eleven years with the planets in the fit, and the seasons of 2021 to 2025.

## Hosted Codex round (head a62fd3cce)

| Finding | Disposition |
|---|---|
| A cell without any covered trial counts as a null reading of zero | fixed: a trial without weight reads as minus infinity and an uncovered cell is listed as such and left out, with a test. No retained cell was uncovered (the least null value is 1.92), and the Pan-STARRS1 cells come out byte for byte the same |
| The orbits of the Pan-STARRS1 test are propagated one after another | fixed: they go through `parallel.ordered_map` |
| The moved walker can be its own donor in both samplers | fixed, with a test. Both samplers ran again on their own seeds: a stays 39.392 au, the middle 68 percent of a widens by 12 percent, and in the one-season sample 4.05 percent of the orbits spread outside the registered range of distance ([resampled.txt](../../../evidence/tess-tglc-star-model/blind-s19-ccd4/seasons/resampled.txt)); the registered tests keep the orbits they used |

## Sixth reader, on the answers to the hosted round (agy, `gemini-4-neon-high`, head af3ed88ff)

| Finding | Disposition |
|---|---|
| 1. An uncovered home cell prints as withheld, and the search stage has no test of an uncovered cell | fixed in both scripts, with a test of an uncovered null cell and home cell |
| 2. "About 3 percent wider" understates the wider errors | fixed: the text gives the measured ranges |
| 3. The one-season summary mixes distance and semimajor axis and calls two tails a group | fixed: r and a are named, 4.05 percent, both sides |
| 4. The brightness readings D-3 and E-3 lie within the variation from orbit to orbit of their limits | accepted: the text says so and separates them from the detections |

## The far peak's result (agy, `gemini-4-neon-high`, head 69da02fef)

The reader recomputed bars, counts, quartiles and tail probabilities from the retained tables and found the order of the commits right. Its five findings concern the text.

| Finding | Disposition |
|---|---|
| 1. The core 0,7 body ran without night weights, so it is no control of them | fixed: the text says so, and that body is read on its own trial with them (12.56 to 10.56) |
| 2. Injected bodies read 23 to 26 percent under the expected S, unreported | fixed: reported, with what was not run |
| 3. The lead and the limits overstate the exclusion | fixed: the lead gives the readings; steady source, color, scale, unbound orbits and the search box are named |
| 4. The night rule is described the wrong way round | fixed |
| 5. The reversed null and the two dropped attempts are left out | fixed |

Hosted round (head c0d08a38c): one finding, that the control computes its nights one after another. Fixed: they go through `parallel.ordered_map`, with the same output.

A last read by the same reader (head 5ae5766be) recomputed every number and asked for four changes of wording, all made: the reach of the trials on each axis, the source and the color assumption of the magnitude scale, the uncovered faint end, and the mild nights of the control.
