# Review: two sector 19 peaks in ground archives

Tier T3 by the diff and by its numerics. Each reader was asked to refute the claims of the [Pan-STARRS1 results](../../../evidence/tess-tglc-star-model/po175-ps1-stack-results.md) and of the
[CCD 4 record](../../../evidence/tess-tglc-star-model/PREDICTIONS-blind-s19-ccd4-ztf-stack.md).

| Reader | Head | Outcome |
|---|---|---|
| agy, `gemini-4-neon-high` | 3a3489e8b | the body confirmed; 9 findings, 3 of them defects of the stack's code |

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
