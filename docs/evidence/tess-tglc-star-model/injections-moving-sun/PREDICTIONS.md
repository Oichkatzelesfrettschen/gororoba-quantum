# Predictions: injections drawn from a model that the search does not use

Recorded on 2026-12-30, before any score of a body on a moving-Sun track. The control rows below exist already and are cited, not predicted.

## Question

The cross-sector searches of the TESS record hold the Sun at rest, and so did the bodies that were injected to measure their power
([propagator models](../propagator-models/RESULT.md)). Such an injection cannot show a loss that comes from the model. Here the same bodies
move about a Sun that the giant planets pull, and the unchanged search looks for them.

## Method

One script, [nbody_injections.py](nbody_injections.py). Each body starts from the state of its retained twin at the middle of sector 19. Its
heliocentric path comes from REBOUND with the Sun and the four giant planets of DE440s; observer, pixel map, images, kernel, family, null
offsets and seeds stay those of the retained runs. Each body is scored in two arms, Sun at rest and Sun moving, in its own copy of the images.

- **CCD 3** (blind_s19_ccd3_cross_score.py, narrow family): the 16 retained orbits at 0.45, 0.68 and 0.91 e/s, and at 0, 1.5 and 2.5 e/s. The two larger values are
  new, since at the retained ones at most 2 of 16 bodies pass and a loss would not show. A seventeenth body sits at box coordinates (-0.5567, 1, -1, -1):
  the near, eastward edge at the inward escape limit, where the family misses a moving-Sun orbit by 2.3 pixels.
- **CCD 4** (blind_s19_cross_search.py, dense family): the 16 retained members in sector 59 at 0, 0.36 and 0.72 e/s; then the sector 73 follow-up at 0.72 e/s on both
  chips, read in two ways: at the member that shares the body's starting state, and at the best of the members within 1 pixel of the body's sector 59 track, with
  p multiplied by their number, as the search does.

"Passes" means p at most 0.01 (CCD 3 and the follow-up) or a score above the retained threshold 5.0046 (CCD 4, sector 59).

## Predictions

| Id | Prediction | Counts against it |
|---|---|---|
| I0 | Control: the arm with the Sun at rest gives the retained p, near count and pass flags of every row, scores within 0.01 | any row off |
| I1 | False alarms: with no flux at most 1 of 16 bodies passes in each arm of each set | 2 or more |
| I2 | CCD 3 at 2.5 e/s: the moving Sun costs at most 2 of the 16 passes; expected sign: a loss or none | a loss of 3 or more |
| I3 | CCD 3 at 2.5 e/s: the median paired change of the joint score is at most 0.5 in size | above 0.5 |
| I4 | CCD 3: the member nearest to a moving-Sun body lies within 0.6 pixel of it for all 16 orbits, and its distance differs from the body's by at most 1 percent more than for the twin; expected sign: outward | either missed |
| I5 | The edge body with the moving Sun does not pass at 2.5 e/s, and its twin does | the body passes, or the twin does not |
| I6 | CCD 4, sector 59 at 0.72 e/s: the count of passes changes by at most 2 from 11 of 16, the median score by at most 0.5 | either missed |
| I7 | CCD 4, sector 73, read at the member of the same state: the median score of the moving-Sun bodies is below half of their twins' | half or more |
| I8 | CCD 4, sector 73, read as the search reads: the count of passes changes by at most 3 of 16 on each chip | 4 or more |

I2, I3, I5, I6 and I8 decide. If I2, I3, I6 or I8 fails, the cross-sector read is repeated with the barycentric model. A failed I0 stops the reading of the others.
I7 tests that the model error is there at all: without it, agreement of the arms would say nothing.

## Amendment before the full run

One reading was seen first: a trial with orbit 1750 and the edge body at 0.91 e/s on 2026-12-30. The control row agreed. The edge body at box distance -0.5567 found a member 0.58 pixel away, not 2.3. That
coordinate came from the approximate geometry of the propagator page (one field direction, the Earth as observer), and the real family goes on to nearer
distances there. The edge body is therefore the nearest admitted orbit of the search's own frame at the same three other coordinates, found by the
admission rule of the scorer. I5 stands as written for that body, and one row is added:

| Id | Prediction | Counts against it |
|---|---|---|
| I9 | In the search's own frame the moving-Sun edge body has its nearest member more than 1 pixel away, and its twin less than 0.6 | either missed |

Orbit 1750 at 0.91 e/s counts in no decision; the deciding rows are at 2.5 e/s.

## Second amendment, before any score of CCD 4

Recorded on 2026-12-31 UTC. The four image cubes and time arrays of CCD 4 were rebuilt and match their retained sha256. The orbit family does not: it has 1,938,436 members and the
retained one 1,938,422. The likely cause is the table of TESS positions. The retained provenance holds 673 hourly rows for sector 19, while its recorded query gives 649, so that run read a table left by an earlier
request, which is not kept. Positions are interpolated linearly between the rows, and the size of the lattice changes by up to 4e-5 of its value with the minute at which the table starts; the two families differ by
5e-6. The script of that day (`10fbe8c8f`) gives the value of the present one from the same table, so a change of the script is ruled out. No start can be singled out.

The rebuilt family is used. It covers the 3,000 test orbits as the retained one does (58.0 percent within 1 pixel, 99.7 within 2, worst 2.49). Its members carry other numbers, so the bodies are not the
same orbits, and a comparison of rows is not possible. For CCD 4, I0 now reads:

| Id | Prediction | Counts against it |
|---|---|---|
| I0, CCD 4 | The arm with the Sun at rest agrees with the retained rows as a set: passes within 2 of 16, and the median score within 0.25 in sector 59 (0.36 and 0.72 e/s) and within 0.5 in sector 73 (0.72 e/s) | either missed in any set |

I0 for CCD 3 and all other predictions stand.

I6 compares the moving arm with the resting arm of the same run, not with the retained 11, since the family is another. A member farther than 2 pixels is not kept by the scorer; I4 and I9 count such a
body as 2 pixels away. Both rules were fixed before the record of either chip was scored. Seen by then: the log lines of CCD 3 with the joint score and p of single bodies in both arms, and of CCD 4 nothing.

## Third amendment: the retained family is recovered

Recorded on 2026-12-31 UTC. The second amendment said that the first row of the lost table cannot be singled out. That is wrong: a table that starts at JD 2458815.0, kept from another run, gives the retained size of
the lattice to the last digit, and nine others tried do not. The three tables are in [rebuilt-family-inputs](rebuilt-family-inputs/).

One run on the substitute family was read before this ([record](ccd4-substitute-family.json)). Its control fails by the rule of the second amendment: at 0.72 e/s in sector 59 the medians are 5.21 and 5.59, 0.38 apart where 0.25 was
allowed, with 11 passes in both. The limit was set without the spread of a median of 16 scores, which is about 0.3. No prediction is judged on that run. **Its counts were seen in both arms:** 2 and 2 passes at 0.36 e/s and 11 and 11 at 0.72 e/s in
sector 59, no pass without flux, and in sector 73 at the same state 8 and 0 on one chip and 3 and 0 on the other; as the search reads, 0 and 0, and 1 and 0. I6 to I8 are therefore no longer blind on CCD 4.

The deciding run uses the retained family, which must first match its retained sha256. I0 for CCD 4 returns to its first form, row by row. The other predictions stand as written, with I6 read within the run; the
retained count is then the count of the resting arm.
