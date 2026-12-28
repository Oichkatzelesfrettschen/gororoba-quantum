# Results: the camera 3 CCD 2 forward peak in TESS sector 20

The peak is not seen in sector 20, and the read cannot exclude a body at the peak's flux. The forced read of
[the prediction record](PREDICTIONS-blind-s19-cam3-ccd2-cross-sector.md) ranks the family's place at p 0.24
forward and 0.35 time reversed among 1,312 places, both predictions of the record hold, and its fourth outcome
applies. The cutout recovers 12 of 16 injections at 0.50 e/s, 10 of 16 at 0.40 e/s and 5 of 16 at 0.26 e/s, the
flux the cutout read assigns the peak: by the record's rule the read excludes a body of 0.50 e/s at 12 of 16 for
the tracks injected and is undecided below it.

## Runs

- Record: merged at `9aac686af` on 2026-12-28T04:11Z, before the request.
- Data: one TESScut request at 2026-12-28T04:12:30Z through `blind_s19_cross_data.py fetch` at that commit, with
  its download limited to one attempt: 230,676,740 bytes, 1,188 frames, 1,183 accepted, 211 bins of 3 hours of
  which 200 hold data, a cutout of 126 by 77 pixels. The service placed the corner at column 1705, one pixel from
  the requested 1706; the family's tracks cross cutout columns 33.3 to 92.5 and rows 33.2 to 42.7, which leaves at
  least 32 pixels to every edge.
- Family: `family --candidate=cam3-ccd2-0,7` saves 84 members, 68.07 to 89.51 au, each with a neighbor within 1 px
  at every bin of both sectors and each with a track on every bin of the cutout. Of 3,000 test orbits drawn from
  the family's envelope 99.97 percent lie within 1 px of a member (median 0.24 px, largest 1.05 px). The largest
  spread of the members in one bin is 3.05 columns and 8.41 rows.
- Frame check: the member at the peak's distance with zero offsets maps to 0.051 px of the peak's sector 19
  cutout pixel, and the propagator and WCS agree with an independent solve_ivp and astropy path to 4.2e-6 px
  ([check.json](blind-s19-cam3-ccd2/cross-sector/check.json)).
- Read: `inject1 DIR 0 16`, `forced DIR`, then `inject1` at 0.26, 0.4 and 0.5 e/s on the card, with
  `blind_s19_cross_search.py` at the same commit. Tables: [20-3-4/](blind-s19-cam3-ccd2/cross-sector/20-3-4/);
  [large-files.sha256](blind-s19-cam3-ccd2/cross-sector/large-files.sha256) pins the cubes, times and family
  files, which are not tracked.
- Seed: the normalization takes its 24 trial tracks by the engine's fixed seed, as the record states; the read
  takes no other random draw.

## The read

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

## What the read weighs

- The registered outcome lowers the odds of a body by the ratio of the chance of "not seen" under noise, 0.99, to
  that under a body: 11 of 16 at 0.26 e/s, 6 of 16 at 0.40 e/s and 4 of 16 at 0.50 e/s. The factors are 1.4, 2.6
  and 4.0, inside the range the record gave before the read (1.3 to 2.4 for 0.26 to 0.40 e/s).
- Exploratory, from the same tables: a rank as poor as 0.239 or poorer falls to 6 of the 16 injections at 0.26
  e/s, 4 of 16 at 0.40 and 2 of 16 at 0.50, against 0.76 for noise, which gives factors of 2.0, 3.0 and 6.1. This
  reading was chosen after the result and carries the weight of a description.
- The sector 20 cutout is the less sensitive detector. An injection of 0.50 e/s raises the median score by 2.1
  here and by 3.5 to 3.7 on the sector 19 stand-ins of the
  [rehearsal](blind-s19-cam3-ccd2/sector20-rehearsal/README.md), so the 0.26 e/s that the sector 19 cutout reads
  at the peak's own place corresponds to a score near 2.8 here, where the uninjected places have a median of 1.8
  and the family's place scores 2.34.

## Scores by distance from the family's place

Median, 90th and 99th percentile of the bundle's score over the places of
[forced-places.tsv](blind-s19-cam3-ccd2/cross-sector/20-3-4/forced-places.tsv), by Chebyshev distance:

| Pass | 0 to 5 px (121 places) | 6 to 15 px (840) | 16 to 24 px (1,440) |
|---|---|---|---|
| forward | 2.37, 2.93, 3.22 | 2.16, 2.78, 3.28 | 1.97, 2.62, 3.12 |
| time reversed | 2.35, 2.83, 3.10 | 1.97, 2.55, 3.33 | 2.05, 2.74, 3.19 |

The places within 5 px of the family's place score 0.3 to 0.4 above the places beyond 16 px in both time
directions, a trend the stand-ins did not show. A source that moves with the family raises the forward pass
alone, so the excess is no sign of a body; it shows that the places of this cutout are not exchangeable, which
the record names as a hypothesis. The family's score of 2.34 is the median of its 121 nearest places (2.37), so
the rank of 0.239 among the far places overstates the peak's standing and the registered outcome stands with
room. The cause of the excess is not identified. hypothesis: the far places stack pixels nearer the cutout's
edges, where the background fit and the bins with data differ; a ring table at fixed offsets on a wider cutout
would decide it.

## Differences from the rehearsal

- The dense family holds 84 members and the read 83 distinct shift sequences. The rehearsal's bundles shaped
  like sector 20 held 675 and 8,575 members sampled closer than 1 px, with 664 and 6,836 sequences, and the
  record expected the real family to hold more. It holds fewer: sector 20 follows sector 19 directly, and the
  family's 1 px lattice is full with 42 members and their companions. The uninjected median is 1.8 here against
  2.7 to 3.0 on those stand-ins.
- The recovery counts match the stand-ins shaped like sector 20 (5, 10, 12 here; 5, 10, 13 and 1, 8, 12 and 5,
  10, 16 there) although both the trial count and the noise differ, so the agreement is in part chance.

## State of the peak

The peak remains the forward maximum of its sector 19 CCD with a chance expectation of 0.59 for a larger one, a
score carried by the last third of the first orbit, a reversed maximum of its core 6.7 px away, and no detection
in sector 20 at a detector that reaches its flux in 5 reads of 16. No evidence favors a body. The read that can
exclude one at 0.26 e/s is the star-model pipeline on the whole sector 20 CCD, which this record does not run.
