# Results: the camera 3 CCD 2 forward peak in TESS sector 20

The peak is not seen in sector 20. The forced read of
[the prediction record](PREDICTIONS-blind-s19-cam3-ccd2-cross-sector.md) ranks the family's place at p 0.24
forward and 0.35 time reversed among 1,312 places, both predictions of the record hold, and its fourth outcome
applies. At the 16 registered places the cutout recovers 12 of 16 injections at 0.50 e/s, 10 of 16 at 0.40 e/s
and 5 of 16 at 0.26 e/s, the flux the cutout read assigns the peak: by the record's rule the read excludes a
body of 0.50 e/s at 12 of 16 for the tracks injected and is undecided below it. An exploratory check made after
the read shows that those places understate the reach at the family's own place, where the read recovers 16 of
16 member tracks at 0.26 e/s, 8 of 16 at 0.20 e/s and 1 of 16 at 0.13 e/s.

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
- Exploratory, after the read: `inject1 DIR FLUX 16 --own` at 0.13, 0.2, 0.26 and 0.4 e/s, an option this change
  adds to the scorer; the changed scorer writes the registered table at 0.26 e/s byte for byte.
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
- Outcome: not seen. The 16 uninjected places are each read once with finite ranks; neither rank reaches 0.01.
- The registered outcome lowers the odds of a body by the ratio of the chance of "not seen" under noise, 0.99, to
  that under a body at the registered places: 11 of 16 at 0.26 e/s, 6 of 16 at 0.40 e/s and 4 of 16 at 0.50 e/s.
  The factors are 1.4, 2.6 and 4.0, with 95 percent binomial intervals of 1.1 to 2.4, 1.5 to 6.5 and 1.9 to 13.6
  for 16 injections each.

## The places are not alike

The cutout is calibrated pixels without a star model. It holds a saturated column at cutout columns 8 and 9,
rows 42 to 60 (about 109,000 e/s against a cutout median of 93 e/s), and bright stars in the rows below the
family's. The scores of [forced-places.tsv](blind-s19-cam3-ccd2/cross-sector/20-3-4/forced-places.tsv) follow
the rows of the offset:

| Offset rows | Places | Median forward | Median reversed | Registered injections recovered at 0.26, 0.40, 0.50 e/s |
|---|---|---|---|---|
| dy at or below -8 | 833 | 2.03 | 2.02 | 4, 7, 9 of the 9 places with dy at or below 0 |
| dy from -7 to 7 | 735 | 2.24 | 2.21 | |
| dy at or above 8 | 833 | 1.89 | 1.94 | 1, 3, 3 of 7 |

By Chebyshev distance from the family's place (median, 90th and 99th percentile, linear interpolation):

| Pass | 0 to 5 px (121 places) | 6 to 15 px (840) | 16 to 24 px (1,440) |
|---|---|---|---|
| forward | 2.37, 2.93, 3.22 | 2.16, 2.78, 3.22 | 1.97, 2.62, 3.12 |
| time reversed | 2.35, 2.83, 3.10 | 1.97, 2.55, 3.32 | 2.05, 2.74, 3.19 |

- The places near the family's place score 0.3 to 0.4 above the far places in both time directions. A source
  that moves with the family raises the forward pass alone, so the excess is no sign of a body. The family's
  score of 2.34 is the median of its 121 nearest places (2.37).
- The first outside reader replayed the read on the CPU and reports the same 170 bins at every pixel and every
  stacked pixel at least 3 px inside the frame, so the cutout's edges do not cause the trend; the rows with the
  saturated column and the stars do. That replay is the reader's and is not rerun here.
- The seven registered places with dy at or above 8 move the bundle onto those rows and recover 1, 3 and 3 of 7.
  The places of this cutout are therefore not exchangeable, which the record names as a hypothesis, and the
  registered counts mix a quiet band with a contaminated one.

## Reach at the family's own place (exploratory)

Chosen after the result, on the first reader's finding. Each of the 16 member tracks of the registered
injections is injected at the family's own place, on the pixels as they are, and read by the registered
statistic and rank ([injections1-own-0.26.tsv](blind-s19-cam3-ccd2/cross-sector/20-3-4/injections1-own-0.26.tsv)
and its neighbors):

| Flux (e/s) | Recovered of 16 at p at or below 0.01 | Scores |
|---|---|---|
| 0.13 | 1 | 2.56 to 3.25 |
| 0.20 | 8 | 2.80 to 3.73 |
| 0.26 | 16 | 3.17 to 4.14 |
| 0.40 | 16 | 3.90 to 5.04 |

- The counts are the reach of the read at this place given the score it already has (2.34, above 76 percent of
  the far places). They are no power: a place with a lower noise draw needs more flux, and the 16 injections
  share one set of pixels.
- Each injection follows a member's track exactly. A body between members lies within 1 px of one (median 0.24
  px), a loss these injections do not measure.
- A body of 0.26 e/s on a member track would have left the place at 3.2 to 4.1, above the 99th percentile of
  every ring; the place scores 2.34. A body of 0.13 to 0.20 e/s is not reached.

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
in sector 20. By the registered rule the read excludes a body of 0.50 e/s at 12 of 16 and decides nothing below
it; by the exploratory check a body of 0.26 e/s on a member track would have been recovered at the family's own
place. No evidence favors a body. A body fainter than about 0.2 e/s is not reached by this cutout.

Not run: an injection between members, a read with the bright pixels masked or a star model subtracted, and the
star-model pipeline on the whole sector 20 CCD, the read that would reach the fainter fluxes.
