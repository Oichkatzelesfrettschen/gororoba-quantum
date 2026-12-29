# Results: the camera 3 CCD 2 forward peak in TESS sector 20

The peak is not seen in sector 20. The forced read of
[the prediction record](PREDICTIONS-blind-s19-cam3-ccd2-cross-sector.md) ranks the family's place at p 0.24
forward and 0.35 time reversed among 1,312 places, both predictions of the record hold, and its fourth outcome
applies. At the 16 registered places the cutout recovers 12 of 16 injections at 0.50 e/s, 10 of 16 at 0.40 e/s
and 5 of 16 at 0.26 e/s, the flux the cutout read assigns the peak: by the record's rule the read excludes a
body of 0.50 e/s at 12 of 16 for the tracks injected and is undecided below it. Two exploratory controls at the
family's own place, made after the read, exclude no flux read and leave that statement as it is.

**Corrected by a later run:** on [48 orbits drawn from the family](blind-s19-cross-gaps-results.md) the same places recover
31 at 0.50 e/s, under the rule's three in four, 39 at 0.60 and 45 at 0.70. The limit by the rule is 0.60 e/s, near its edge for
16 places, and the 12 of 16 below are a small sample.

## Runs

- Record: merged at `9aac686af` on 2026-12-28T04:10Z, before the request.
- Data: one TESScut request at 2026-12-28T04:12:30Z by the run's log, which is not tracked;
  [provenance.json](blind-s19-cam3-ccd2/cross-sector/20-3-4/provenance.json) records one request and its 15.6
  seconds. A wrapper called `fetch_cmd` of `blind_s19_cross_data.py` at that commit with its download bound to
  one attempt, where the tool's default is four. The archive holds 230,676,740 bytes, 1,188 frames, 1,183
  accepted, 211 bins of 3 hours of which 200 hold data, a cutout of 126 by 77 pixels. The service placed the
  corner at column 1705, one pixel from the requested 1706.
- Family: `family --candidate=cam3-ccd2-0,7` saves 84 members, each with a neighbor within 1 px at every sector
  20 bin, the rule the tool checks, and each with a track on every bin of the cutout. Of 3,000 test orbits drawn
  from the family's envelope 99.97 percent lie within 1 px of a member (median 0.24 px, largest 1.05 px). From
  the family file, which is pinned and not tracked: the members span 68.07 to 89.51 au, their tracks cross
  cutout columns 33.3 to 92.5 and rows 33.2 to 42.7, at least 32 pixels from every edge, and their largest
  spread in one bin is 3.05 columns and 8.41 rows.
- Frame check: the member at the peak's distance with zero offsets maps to 0.051 px of the peak's sector 19
  cutout pixel, and the propagator and WCS agree with an independent solve_ivp and astropy path to 4.2e-6 px
  ([check.json](blind-s19-cam3-ccd2/cross-sector/check.json)).
- Read: `inject1 DIR 0 16`, `forced DIR`, then `inject1` at 0.26, 0.4 and 0.5 e/s on the card, with
  `blind_s19_cross_search.py` at the same commit. Tables: [20-3-4/](blind-s19-cam3-ccd2/cross-sector/20-3-4/);
  [large-files.sha256](blind-s19-cam3-ccd2/cross-sector/large-files.sha256) pins the cubes, times and family
  files.
- Exploratory, after the read: `inject1 DIR FLUX 16 --own` at 0.13, 0.2, 0.26 and 0.4 e/s and
  `subtract DIR FLUX 16` at 0, 0.13, 0.2, 0.26, 0.4 and 0.5 e/s, both added to the scorer by this change. The
  changed scorer writes `forced.tsv`, `forced-places.tsv` and the registered table at 0.26 e/s byte for byte.
- Seed: the normalization takes its 24 trial tracks by the engine's fixed seed, as the record states; the read
  takes no other random draw.

## The registered read

| Pass | Score | Rank p | Places | Exclusion | Trials |
|---|---|---|---|---|---|
| forward | 2.3437 | 0.239 | 1,312 | 16 px | 83 |
| time reversed | 2.2225 | 0.353 | 1,312 | 16 px | 83 |

| Flux (e/s) | Recovered of 16 at p at or below 0.01 | Median score | Reversed, of 16 |
|---|---|---|---|
| 0 | 0 | 1.82 | 1 |
| 0.26 | 5 | 2.76 | |
| 0.40 | 10 | 3.43 | |
| 0.50 | 12 | 3.94 | |

- Z-1 holds: 12 of 16 at 0.50 e/s (the bound is 12), 10 of 16 at 0.40 e/s (the bound is 6), and 0 forward and 1
  reversed of the 16 uninjected places at p at or below 0.01 (the bound is 2).
- Z-2 holds: p is 0.239. Noise meets this prediction 99 times in 100, so it carries little weight alone.
- Outcome: not seen. The 16 uninjected places are each read once with finite ranks, and neither rank of the
  family's place (0.239 forward, 0.353 reversed) reaches 0.01.
- The registered outcome lowers the odds of a body by the ratio of the chance of "not seen" under noise, 0.99, to
  that under a body at the registered places: 11 of 16 at 0.26 e/s, 6 of 16 at 0.40 e/s and 4 of 16 at 0.50 e/s
  (39, 25 and 17 of 48 on the orbits of the later run).
  The factors are 1.4, 2.6 and 4.0, with 95 percent binomial intervals of 1.1 to 2.4, 1.5 to 6.5 and 1.9 to 13.6
  for 16 injections each. The intervals treat the 16 injections as independent draws; they share one cube and
  one normalization, seven lie on the contaminated rows of the next section, and none lies at the family's place,
  so the intervals describe the registered places and are no interval on the odds at the family's place.

## The places are not alike

The cutout is calibrated pixels without a star model. By each pixel's median over the bins of the pinned cube,
63 pixels of a saturated column exceed 100,000 e/s (cutout columns 7 to 10, rows 37 to 64, median 107,700 e/s)
against a median pixel of 93 e/s, and 169 of the 232 pixels above 1,000 e/s lie in rows 44 and up, below the
family's rows 33 to 43. The scores of
[forced-places.tsv](blind-s19-cam3-ccd2/cross-sector/20-3-4/forced-places.tsv) follow the rows of the offset:

| Offset rows | Places | Median forward | Median reversed | Registered injections recovered at 0.26, 0.40, 0.50 e/s |
|---|---|---|---|---|
| dy at or below -8 | 833 | 2.03 | 2.02 | 3, 5, 7 of 7 |
| dy from -7 to 7 | 735 | 2.24 | 2.21 | 1, 2, 2 of 2 |
| dy at or above 8 | 833 | 1.89 | 1.94 | 1, 3, 3 of 7 |

By Chebyshev distance from the family's place (median, 90th and 99th percentile, linear interpolation):

| Pass | 0 to 5 px (121 places) | 6 to 15 px (840) | 16 to 24 px (1,440) |
|---|---|---|---|
| forward | 2.37, 2.93, 3.22 | 2.16, 2.78, 3.22 | 1.97, 2.62, 3.12 |
| time reversed | 2.35, 2.83, 3.10 | 1.97, 2.55, 3.32 | 2.05, 2.74, 3.19 |

- The places near the family's place score 0.3 to 0.4 above the far places in both time directions. A source
  that moves with the family raises the forward pass alone, so the excess is no sign of a body. The family's
  score of 2.34 lies 0.02 below the median of its 121 nearest places (2.37).
- The first outside reader replayed the read on the CPU and reports the same 170 bins at every pixel and every
  stacked pixel at least 3 px inside the frame, so the cutout's edges do not cause the trend; the rows with the
  saturated column and the stars do. That replay is the reader's and is not rerun here.
- A registered place is ranked among 1,576 or 1,776 places, which include the high scores near the family's
  place; the family's place is ranked among 1,312 far places. A score above 3.12 ranks at or below 0.01 at the
  family's place, above 3.28 at the registered places (16, 16) and (-16, 8), above 3.10 at (16, 0).
- The seven registered places with dy at or above 8 move the bundle onto those rows and recover 1, 3 and 3 of 7.
  The places of this cutout are therefore not exchangeable, which the record names as a hypothesis, and the
  registered counts mix a quiet band with a contaminated one.

## The family's own place (exploratory)

Both controls were chosen after the result, on the readers' findings, and read the 16 member tracks of the
registered injections at the family's own place.

**Added flux.** `inject1 --own` adds a body along each track to the pixels as they are and reads the registered
statistic and rank ([injections1-own-0.26.tsv](blind-s19-cam3-ccd2/cross-sector/20-3-4/injections1-own-0.26.tsv)
and its neighbors; the reversed rank is not computed for an injection):

| Flux added (e/s) | Recovered of 16 at p at or below 0.01 | Scores |
|---|---|---|
| 0.13 | 1 | 2.56 to 3.25 |
| 0.20 | 8 | 2.80 to 3.73 |
| 0.26 | 16 | 3.17 to 4.14 |
| 0.40 | 16 | 3.90 to 5.04 |

- The table is the response of the place to flux added on top of what it holds. It is no exclusion: were a body
  of 0.26 e/s present, the score of 2.34 would already include it, and the injection would read a body of 0.52
  e/s. It shows that the place responds to a member track, where seven of the registered places are damped.

**Subtracted flux.** `subtract` removes a body of the given flux along one track; were that body present, the
pixels left are noise alone. The track's score there is ranked from below among the same track's scores at the
1,312 places beyond the exclusion; a low rank says how far the noise would have had to fall for the body to
leave the score observed ([subtracted-own-0.5.tsv](blind-s19-cam3-ccd2/cross-sector/20-3-4/subtracted-own-0.5.tsv)
and its neighbors). The midpoint pixel is the track's own pixel:

| Flux subtracted (e/s) | Median midpoint score | Median rank from below | Tracks of 16 at or below 0.01 | At or below 0.05 |
|---|---|---|---|---|
| 0 | 1.09 | 0.84 | 0 | 0 |
| 0.13 | 0.22 | 0.53 | 0 | 0 |
| 0.20 | -0.25 | 0.35 | 0 | 0 |
| 0.26 | -0.64 | 0.22 | 0 | 0 |
| 0.40 | -1.53 | 0.05 | 0 | 8 |
| 0.50 | -2.22 | 0.02 | 6 | 13 |

- By the criteria stamped before the runs
  ([subtracted-own-predictions.txt](blind-s19-cam3-ccd2/cross-sector/20-3-4/subtracted-own-predictions.txt)) the
  control is inconclusive at 0.50 e/s and excludes no flux. The first record read the forced score, the largest
  of 3 by 3 pixels (columns `forced` and `p_low_forced`), counted fewer than 8 of 16 tracks below the 1 percent
  rank at 0.50 e/s as no exclusion, and found 0 at every flux (smallest rank 0.055). The second required 8 or
  more of 16 midpoint scores below the 1 percent rank for an exclusion and found 6.
- One clause of each record failed: the first predicted at least 8 at 0.50 e/s, the second at most 4. The
  second also predicted the cause of the first failure and that clause held: after a subtraction the 3 by 3
  maximum moves to a corner pixel, so the forced score falls by 0.95 at 0.40 e/s where the midpoint falls by
  2.62.
- The midpoint statistic was chosen after the first run and read on the same pixels, so its counts are a
  description and no test; a test of it needs fresh pixels. The 5 percent column is in neither record. At 0.26
  e/s and below no track falls under the 1 percent rank by either statistic.
- As observed (flux 0), every track's midpoint score ranks in the upper part of its far places, 0.61 to 0.99
  from below. Two neighboring tracks, members 17 and 22, rank at 0.992 and 0.989, upper tails of 0.009 and
  0.011. They are 2 of the 16 tracks read, of 84 in the family, on a statistic chosen after the result; the
  registered statistic takes the largest score over all 84 members, ranks it among places, and gives 0.239.
  hypothesis: the high ranks are the excess of the ring table, which appears in both time directions; the
  midpoint statistic has no time-reversed run to test that.
- inferred: the far places include the contaminated rows, whose scores are lower, so the ranks from below are
  too large and the control errs toward not excluding.
- Each track is a member's exact track and the body a Gaussian of the search's width. A body between members
  lies within 1 px of one (median 0.24 px); neither control measures that loss. [A later run](blind-s19-cross-gaps-results.md)
  does and finds none.

## Differences from the rehearsal

- The dense family holds 84 members and the read 83 distinct shift sequences. The rehearsal's bundles shaped
  like sector 20 held 675 and 8,575 members sampled closer than 1 px, with 664 and 6,836 sequences, and the
  record expected the real family to hold more. It holds fewer: sector 20 follows sector 19 directly, and the
  family's 1 px lattice is full with 42 members and their companions. The uninjected median is 1.8 here against
  2.7 to 3.0 on those stand-ins.
- An injection of 0.50 e/s raises the median score by 2.1 here, by 3.6 to 3.7 on the two stand-ins with the
  family's sector 19 tracks and by 2.2 to 2.7 on the three shaped like sector 20.
- The recovery counts match the stand-ins shaped like sector 20 (5, 10, 12 here; 5, 10, 13 and 1, 8, 12 and 5,
  10, 16 there) although the trial count, the noise and the star field differ, so the agreement is in part
  chance.

## State of the peak

The peak remains the forward maximum of its sector 19 CCD with a chance expectation of 0.59 for a larger one, a
score carried by the last third of the first orbit, a reversed maximum of its core 6.7 px away, and no detection
in sector 20. By the registered rule and the larger sample the read excludes a body of 0.60 e/s, for the orbits and places
injected, and decides nothing below it. The exploratory controls at the family's own place exclude no flux read: the subtraction is inconclusive at
0.50 e/s by its stamped criteria and does not exclude 0.26 e/s, the flux the sector 19 cutout assigns the peak.
No registered statistic favors a body, and this cutout does not decide whether one of 0.26 e/s is there.

A read with the bright pixels masked [has run since](blind-s19-cam3-ccd2-sector20-masked-results.md). Not run: a read of
this cutout with a star model subtracted, and the star-model pipeline on the whole sector 20 CCD, which the
prediction record names as the read expected to test 0.26 e/s.
