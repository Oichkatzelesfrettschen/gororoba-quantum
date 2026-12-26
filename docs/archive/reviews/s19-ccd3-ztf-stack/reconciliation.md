# Review: the ZTF stack along the CCD 3 core 5,7 track

Tier T3 by the diff. Every reader was asked to refute the claims of the results note. None found an error in S, the nulls, the blinding or the identity.

| Reader | Head | Outcome |
|---|---|---|
| agy, `gemini-4-neon-high` | ce0f01ab2 | 12 findings |
| opencode, `iceman-free` (Zen free) | 7976965ea | 6 findings |
| Advisor | d982cde66 | confirms the 18 dispositions but agy 2 and 11; five checks before the hosted round |
| Codex, hosted | 2ee3f94d1 | 5 findings |
| agy, delta read | a2e6cbd3d | 6 findings |
| agy, second delta read | afc3c4504 | 5 findings |
| agy, third delta read | 76b4f97ff | 3 findings; no retained result affected |
| agy, fourth delta read | 8d325d478 | 2 findings, both in one test file |
| opencode, `deepseek-v4.1-flash` (paid) | - | `not run`: the weekly allowance is spent |

The first reader's run ended with exit 5: the state file shows other sessions' branch-tracking entries and worktrees in the shared repository configuration, and no change to
the reviewed tree.

## First reader

| Finding | Disposition |
|---|---|
| 1. The JPL comparison spans 97.5 days, not 99 | fixed: the query starts earlier and covers 100 days |
| 2. Six numbers have no retained file | fixed: `control.txt`, `catalogs.txt`, `mpc-observations.tsv`, `skybot.txt` |
| 3. r = 21.7 contradicts the direct photometry | fixed: 21.9 +- 0.1, from the flux on the path and the injected bodies' flux return |
| 4. `opened.txt` misses two lines | fixed from the run's own output |
| 5. Injected bodies leak into neighboring cells | measured: 64, 64, 64 and 52 of 64 exceed the bar on their own orbits with neighbors' nights left out |
| 6. The point-source stamp fails on a dropped night or an absent PSF (P1) | fixed, with a test; neither occurs in the retained runs |
| 7. The halves and the width use linear resampling | fixed: 11.14, 4.29 and 0.98; the first reading is kept |
| 8. The weight is summed on a coarser grid with its own rounding | documented in `scan`; an image that gives no map is passed over |
| 9. The amendments do not say that the control's maps had been read | fixed in the record's wording |
| 10. "V 22.0" and "from the TESS position" are loose | fixed |
| 11. The scan's test cannot see a weight, bend or group-shift error | fixed: a five-day group, bends on both axes, unequal and missing weight |
| 12. The edge-noise guard, the g images and the stamp have no test | fixed; `along` and `verdict_stage` stay without a unit test (boundary: the control runs both) |

## Second reader

| Finding | Disposition |
|---|---|
| 1. The amendment's own rewording is not stated | fixed in the results note |
| 2. The reading on the injected orbits still holds other bodies' light | fixed: nights with another body within 8 arcsec are left out (56 becomes 52 at r = 22.2) |
| 3. Later code changes are disclosed in part | fixed: the note lists them |
| 4. One flux return stands for four | fixed: 90 to 94 percent |
| 5. The point-source stamp still uses linear resampling | fixed; the ratio stayed 0.98, and is 1.01 after the hosted round |
| 6. The note does not say plainly that code changed after the opening | fixed |

## Advisor

| Finding | Disposition |
|---|---|
| The rewritten scan test may still pass on a wrong weight shift | confirmed: 4 of 7 deliberate faults passed. Two tests added; all 7 now fail |
| Some numbers still have no retained file (agy 2) | labeled in the results note as session readings |
| The control's TESS offset exceeds the record's 10.6 arcsec | confirmed: 15.70 at most, 8.09 median; the 10.6 describes the track's shape. Stated in the note |
| The cross-sector family may not hold the body's distance | confirmed: 34.65 to 38.115 au against 39.4. Stated in both notes |
| `calibrate` loops over bodies one at a time | fixed: 17.6 ms a body, now through `parallel.ordered_map`, output identical |

## Hosted round

| Finding | Disposition |
|---|---|
| The verdict stands in the offset null for a reversed null that was not run (P1) | fixed: the discovery standard then reads "not evaluated". The target's reversed null had run; the control's had not, and its verdict now says so |
| A cell without coverage enters the null as an unrelated pixel (P1) | fixed: it is written "uncovered" and left out. All 80 cells of both fields are covered |
| The scan tests fail where Torch is absent (P1) | fixed: they are skipped there |
| The SkyBoT stage reads a file no stage writes (P2) | fixed: it derives its epochs as `known` does; all three queries answered |
| The point-source stamp weights a night's images equally (P2) | fixed: each image has its own weight on the track; width ratio 1.01 for the target, 1.11 for the control |

## Delta read after the hosted round

| Finding | Disposition |
|---|---|
| A stamp without images reads as a point source of 1.50 arcsec (P1) | fixed: it raises, with a test |
| The uncovered-cell test cannot fail for the pixel it names (P1) | fixed: both edges are tested |
| Four fixed behaviors have no failing test | fixed: tests for the image weights, the verdict without its reversed null, both coverage errors and the epochs. 13 deliberate faults each fail a test |
| `reading` hides a failed test behind "not evaluated" | fixed |
| One invalid pixel drops a covered cell; files are written before the coverage check | fixed, with tests; no retained map holds an invalid value |
| The note does not say that the reversed-null guard changes the control's reading | fixed |

The changes touch guards and tests. Rerun, both verdicts equal the retained files.

## Second delta read

| Finding | Disposition |
|---|---|
| `reading` counts a test that was not run as passed, unless it is the reversed null (P2) | fixed: any such test leaves the standard open. The last round's simplification had introduced it |
| The image-weight test passes with the trial's offset or rate removed (P2) | fixed: offset and rate each carry half the way off the image |
| The epoch test passes with the middle image taken by count, or with the reversed rows | fixed |
| The note shortens the control's reading and places the stamp guard in a search map | fixed |
| A reversed run that covers only the home cell is refused | fixed: that cell counts as a null cell there |

21 deliberate faults now each fail a test, from a passing baseline: the scan's shifts, weights and floor (7), the cell and stamp guards (4), the image weights (5), the
reading of the tests (3) and the epochs (2). Both verdicts again equal the retained files.

## Third delta read

| Finding | Disposition |
|---|---|
| `reading` leaves the standard open when the offset null is missing and another test failed; no caller can reach it | fixed: a missing offset null raises |
| The image-weight test no longer sees the ground path, the north axis or a joint sign turn | fixed: all 64 sign combinations of path, offset and rate are read, and one alone meets the blank patch |
| The epoch test passes with the middle of the span in place of T0 | fixed |

25 deliberate faults now each fail a test, the 21 above and four from this read. Both verdicts equal the retained files.

## Fourth delta read

The reader finds the code, the coverage rules, the stamp guard and the text sound. Its two findings are lines of one test file, fixed as it proposes: the missing offset null is
also tried beside a failed test, and the check of a map that holds data reads the blank patch the test uses.
