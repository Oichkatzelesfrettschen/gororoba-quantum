# Prediction record: the reader at the sector 19 candidates of Rice and Laughlin 2020

Written 2026-12-27T02:27Z, before the first TESScut pixel request. The commit time of this file precedes every
`requested_utc` in `tables/provenance.tsv`.

## Inputs

- The published rows: `tables/published.tsv`, the sector 19 rows (numbers 7 to 17) of table 2 of Rice and
  Laughlin 2020 (arXiv:2010.13791v4), a poly and a PCA row per candidate. The poly row carries every verdict
  and the set statistic. A PCA row whose place or distance differs (8, 9, 10, 14) gets a score and a level.
- Pixels: one 84 x 84 px MAST TESScut tile of sector 19 per candidate, centered on the sky midpoint of the
  reflex track (no intrinsic velocity) that ends at the published place (`tables/plan.tsv`).
- Spacecraft: JPL Horizons hourly vectors of TESS. Stars: one Gaia DR3 cone per tile.
- Script: `rice_laughlin_forced.py`; offline checks: `tests/test_tess_rice_laughlin_forced.py`.

## Reader

The stage 3 reader of `blind_search_ccd.py`: the star model of the tile (`gpu_residual`), the V4 background
(`stage3_background`, 15 px box, three-day window), the matched filter of the fitted ePSF, the Huber score
images, and the score (robust stacked sum less the null mean, over the null standard deviation).

- Track family: tracks of `velocity_grid` (linear velocity inside the escape disk, plus parallax) at the two
  trial distances 30 au x 1.1^k that bracket the published distance, ending within 2 px of the published
  place (13 integer pixels at most) at BTJD 1838.92. The PCA row of candidate 9 at 202.8 au takes k = 20
  and 21 (201.8 and 222 au).
- Forced score S: the largest score over the members of the family with coverage of half the bins or more.
- Null: per pixel, 24 tracks drawn from the trial set of k = 0 to 20 by the engine's seed
  `NULL_TRACK_SEED`, pooled over 50 px. The script computes it in NumPy and records its difference from
  `empirical_null` on the card.

## Controls, reach and verdicts

- Forward controls: the same members translated by multiples of 8 px across the track of the published
  velocity, where every stacked pixel of the family stays 12 px or more inside the tile. When fewer than three
  translates pass, the rule applies to the track of the published velocity alone, and the record names which
  rule held.
- Reversed controls: the family built on the time-reversed axis (the engine's reversal), scored on the
  reversed residual at the place and at each translate.
- A control keeps the members that S took on its axis. A translate at which a member lacks coverage is
  dropped and counted.
- Level: (b + 1) / (K + 1), K the controls and b the controls at or above S.
- Published velocity: the member of the velocity grid at the published distance whose displacement from the
  first bin to the epoch is nearest (shift_x, shift_y) under either sign.
- Reach: at each surviving forward translate, one source of the published flux, 0.91 x
  10^(-0.4 (V - 21.27)) e/s, moving at the published velocity and distance, enters the binned calibrated
  cube before the star model, one source per fit. Reach is the share of these whose family score exceeds every
  uninjected control except the forward control at the same translate.
- Verdict: "cannot reach" when reach is under 0.5 (or no control exists); else "confirms" when b = 0; else
  "contradicts" when reach is 0.8 or more and S lies below the median of the controls; else "undecided".
- Set statistic: over the candidates with reach 0.5 or more, the mean mid-rank of S among its own controls,
  scaled to (0, 1), with the exact two-sided p (distance of the mean from 1/2) under independent ranks,
  uniform over 1 to K + 1.

## Injection medians and expected scores

Median search score of the 16 (15 at factor 0.65) camera 1 CCD 3 injections at 80 au, by factor of
0.91 e/s (`rice_laughlin_forced.py medians`, from
`../background-box-size/tables/injections-grid7-b15.tsv`): 0.55: 6.59; 0.65: 7.12; 0.75: 8.40;
0.85: 8.99. Least-squares line: 1.83 + 8.49 x factor. Expected S is that line at the published magnitude;
it extrapolates beyond 80 au everywhere the distance differs from 80 au, and outside factors 0.55 to 0.85 for
candidates 7, 8, 14, 16 and 17. The forced family is smaller than the blind search's, and the camera and
field differ.

| Number | Distance (au) | V | Factor | Expected S |
|---|---|---|---|---|
| 7 | 106.7 | 20.74 | 1.63 | 15.7 |
| 8 | 107.1 | 22.02 | 0.50 | 6.1 |
| 9 | 201.7 | 21.77 | 0.63 | 7.2 |
| 10 | 91.5 | 21.89 | 0.57 | 6.6 |
| 11 | 162.1 | 21.92 | 0.55 | 6.5 |
| 12 | 126.0 | 21.85 | 0.59 | 6.8 |
| 13 | 98.0 | 21.96 | 0.53 | 6.3 |
| 14 | 81.8 | 22.23 | 0.41 | 5.3 |
| 15 | 119.9 | 21.91 | 0.56 | 6.5 |
| 16 | 91.7 | 22.04 | 0.49 | 6.0 |
| 17 | 85.6 | 22.20 | 0.43 | 5.4 |

## Predictions

- P1. Of the candidates with reach 0.5 or more, at most two are "confirms". Four or more count against it.
  Basis: each was found blind at 3.0 to 7.1 sigma by a search that states reliable recovery only to V 21, none
  has a designation, and the stage 3 reader at V 21.9 and 80 au scores a median near 6.6.
- P2. The two-sided p of the set statistic exceeds 0.05. A p below 0.01 with the published places ranking
  high counts against it and says the published list holds real sources as a set.
- P3. Candidates 9 and 11 (201.7 and 162.1 au, 0.8 to 1.0 px per day) are "cannot reach": the three-day
  window of V4 removes most of a source that moves under 3 px in the window. A reach of 0.8 or more at either
  counts against it.
- P4 (control). At candidates 10, 13, 14, 16 and 17, inside 100 au, reach is 0.8 or more. A lower reach at
  three or more counts against the depth the injection table states and voids every "contradicts" verdict.

## Exploratory run before this record

The reader ran on retained binned camera 1 CCD 3 data of sector 19, at a place of no candidate, to test
the 84 px star model and time it: 26 s without injections and about 130 s with six, 2.0 GiB of card
memory, and a largest difference of 1e-7 between the NumPy and card null maps. Six injections at 90 au scored
10.9 to 13.2 at V 20.0 and 2.9 to 7.1 at V 21.9, against controls of 1.4 to 3.6. The predictions and
thresholds stand as written before that run.

## What the record cannot show

The published magnitudes come from the authors' own flux calibration, and the TESS band is not V. A tile of
84 px gives about 6 forward controls at most and about 13 controls in all, so the smallest level is about
1/14 and one candidate's level alone decides little. Translated and reversed controls are not exactly
exchangeable with the published place. A "contradicts" verdict concerns a source of the published flux on
this family of tracks in these pixels.

## Second read: straight tracks about the published shift

Written 2026-12-27T03:44Z, after the first read and before any run of the second read on a tile. The commit time of this
section precedes every `run_utc` in `tables/second/scores/`. The first read holds the distance at the published
value and the tracks to bound orbits. Rice and Laughlin stack along straight integer shifts and state a
path-length uncertainty of 13 px in x and 2 px in y for the polynomial baseline (section 4.7.2), so a source can
lie off the published distance, and candidates 11 and 12 are unread on their published motion.

### Design

- Code: `rice_laughlin_forced.py second run DATA OUT N` at the commit that adds it; tiles, cones, Horizons
  vectors, star model, V4 background and matched filter are the first read's. Run on synthetic arrays only before
  this section: planted movers, and one full pass on a synthetic tile with stubbed star model and background and
  the card null check.
- Tracks: constant rate, `rint(d (t - 1838.92) / (1838.92 - t0))` px from an integer pixel within 2 px of the
  published place, t0 the first bin, d = s (shift_x + a, shift_y + b), a in -13..13, b in -2..2. s is the sign in
  `tables/crosscheck.tsv` ("matched") and its negative ("opposite"). On the reversed axis the same formula reads
  the reversed times. The exact published track is a = b = 0.
- Translates: multiples of 8 px, up to 10 each way, across d, kept where the exact track through the pixel
  nearest the place stays 12 px or more inside the tile on both axes. A family whose exact track fails that at the
  place itself is not read.
- Members: a (track, pixel) member counts only while it stays 12 px inside the tile and has a finite score at the
  place and every translate on both time axes; one set of members serves all of them.
- Score: the largest score over the members. Controls: the translates on the forward axis, and the place and the
  translates on the reversed axis. Level (b + 1) / (K + 1), reported over all, forward and reversed controls.
- Null: per family and axis, 24 of the 135 rates drawn without replacement by
  `default_rng(SECOND_NULL_SEED = 8010)`, index 0 of
  `docs/evidence/anu_qrng/draw-2026-12-27T032429Z.json`; every place, family, axis and injected cube uses the same
  seed. The pooling box of 50 px is clipped to the tile. `null_check` compares both axes of each read family with
  stacks formed on the card and pooled by summed-area tables, bound 1e-6.
- Injections, matched family only: at each forward translate, one source on the exact published track from the
  subpixel place, at 1.0, 0.7 and 0.5 of the record's flux, one source per fit, before the star model. Reach per
  factor is the share of copies whose family score exceeds every uninjected control but the forward one at the
  same translate. The verdict takes the reach at factor 1.0, and "cannot reach" also when the exact track's own
  score exceeds those controls at no translate.
- Direct flux: at the pixel nearest the place, along the exact track on the forward axis, sum F / sum W times
  the sum of the kernel in e/s with error 1 / sqrt(sum W) times that sum, for all bins and for each orbit (split
  at the largest time gap). The same quantity on each injected copy, less the uninjected value at its translate,
  over the injected flux, is the recovered fraction.
- Set statistic: matched, over the places with reach 0.5 or more at factor 1.0; opposite, over the read places
  (no injection moves that way). Verdict words and rules are the first read's.

### Members kept, computed before the run

From the first read's place pixels, the published shifts and a time axis of 1816.1 to 1841.0 (the run records the
counts on each tile's own times, in `tables/second/members.tsv`).

| Number | members | matched kept | dropped | translates | opposite read | kept | dropped | translates |
|---|---|---|---|---|---|---|---|---|
| 7 | 1485 | 1258 | 227 | 6 | no | 0 | 1485 | 0 |
| 8 | 1485 | 1420 | 65 | 6 | no | 0 | 1485 | 0 |
| 9 | 1485 | 1485 | 0 | 6 | yes | 780 | 705 | 4 |
| 10 | 1485 | 937 | 548 | 6 | no | 0 | 1485 | 0 |
| 11 | 1485 | 904 | 581 | 6 | no | 0 | 1485 | 0 |
| 12 | 1485 | 1365 | 120 | 5 | no | 0 | 1485 | 0 |
| 13 | 1485 | 764 | 721 | 6 | no | 0 | 1485 | 0 |
| 14 | 1485 | 770 | 715 | 3 | no | 0 | 1485 | 0 |
| 15 | 1485 | 1305 | 180 | 6 | no | 0 | 1485 | 0 |
| 16 | 1485 | 1232 | 253 | 6 | no | 0 | 1485 | 0 |
| 17 | 1485 | 880 | 605 | 6 | no | 0 | 1485 | 0 |

The opposite family is readable at candidate 9 alone: each tile is centered on the midpoint of the matched
motion, so the opposite track leaves it at the other ten. Its set statistic holds one place with 9 controls,
whose smallest two-sided p is 0.2.

### Predictions

- P5 (0.8). In the matched family at most one place scores above all its controls; three or more count against.
  Cannot show: with 7 to 13 controls a place without a source stands above all of them with a chance near 1/10, so
  one such place decides nothing, and a source fainter than the noise maximum of about 1000 members stays hidden.
- P6 (0.7). The two-sided p of the matched set statistic exceeds 0.05, and the same for the opposite family; a p
  below 0.01 with places ranking high counts against. Cannot show: two or three real sources among eleven places
  move the mean rank too little to reach 0.05, and the opposite half cannot fail at one place.
- P7 (0.7). Reach at factor 1.0 is 0.8 or more at ten or more places; at factor 0.5 it is 0.8 or more at five or
  fewer. Reach of 0.8 or more at factor 0.5 at eight or more places counts against the second half. Cannot show:
  reach is measured at the translates, not at the place, on the V-band flux scale.
- P8 (0.8). Neither 11 nor 12 scores above all its controls in the matched family. Cannot show: a source off the
  family (other than straight, or beyond 13 and 2 px) is unread.
- P9 (0.7). At no place do the two orbits both give a direct flux above 3 errors on the exact published track.
  Cannot show: the error holds the pixel variance alone, the background removes part of a slow source (the
  recovered fraction states how much), and a source off the exact track is missed.
- Controls that can fail: an injected copy is recovered by the exact track at factor 1.0 at a translate, or the
  place reads "cannot reach".

## Amendment to the second read

Written 2026-12-27T03:57Z, after the second read of candidate 7 finished (matched score 2.72, printed by the run) and while
candidate 8 ran. The code, the design and the numbers of P5 to P9 stay as committed; the running outputs are kept.

- Seen beforehand: the first read's scores, controls and verdicts on these same tiles. P5 and the matched half
  of P6 are consistency lines on shared pixels; P7, P8 and P9 are the lines that can surprise.
- Opposite family: it is read at a place only where its exact track (a = b = 0) through the pixel nearest the
  place passes the 12 px rule. The estimate before the run gives candidate 9 alone, and the other places are
  unreadable on their tiles. Fewer than six places fit, so the opposite half of P6 is dropped.
- Exact published track at the place: at candidate 14 the estimate passes it through 8 of the 11 place pixels,
  the pixel nearest the place among them. Where the track through that pixel fails, the direct flux and the
  injections take the passing member with the smallest |a| + |b|, named in the table, and P9 is not evaluable
  there.

Correction, 2026-12-27T06:27Z: "while candidate 8 ran" is wrong. The score file of candidate 8 records the end of
its run at 03:56:17Z and this amendment was committed at 03:57:59Z; candidate 9 ended at 04:02:46Z after 175 s. The
amendment follows the runs of candidates 7 and 8 and precedes that of candidate 9. The text above stays as written.

## Positive control: the first read's reader at 2010 WD81

Written 2026-12-27T04:03Z, before the reader runs on this body. The reader of the first read (bound family at the two trial
distances, the same controls, injections, seed and verdict rule, epoch BTJD 1838.92) reads 2010 WD81 (V 21.271)
on an 84 px square of the retained binned sector 19 camera 1 CCD 4 field, centered on the midpoint of its motion
from BTJD 1815.6 to the epoch, with the stars of the retained Gaia cones of the blind search. The place, the
distance from TESS and the published-style shift come from the two-body propagation of the retained orbital
elements (`search-limits/sb-ident-elements-ccd4.json.gz`) against the retained TESS vectors, so no network
request enters. Predicted (0.9): the place scores above all its controls, "confirms". A place that does not is a
finding about the reader. The body was found blind by the stage 2 and stage 3 searches on this field, and the
flux scale of the record is anchored on it, so the control tests the reader's chain and not the depth at fainter V
or the choice of camera.

## Positive control at 2010 WD81 on a larger square

Written 2026-12-27T05:08Z, before the reader runs on this square. The 84 px control gave S 9.69 above its one control (4.48)
and "cannot reach": no forward translate fits a 60 px track, so that square could not test the verdict rule. The
same reader, verdict function, thresholds, seed and body are run again on a 142 px square of the same retained
binned field.

- Size: the smallest even side, centered by the same midpoint rule, at which every member of the reader's track
  family lies 12 px or more inside at the place and the family rule keeps at least six forward translates, the
  largest count at any of the eleven candidates (`known_body_control.py size`, geometry alone). At 140 px a member
  leaves at the place; at 142 px all 16718 members per axis fit and the family keeps ten translates.
- Code changed before this section, for the size alone: the reader takes the side of its square where it assumed
  84 px (translate rule and placed bins), and the stars come from the retained cones of every 140 px tile the
  square overlaps, each star once. The null keeps the first read's box of 101 px with edge replication.
- Seen beforehand: the 84 px result on this body, and the retained blind-search scores of 10.9 to 11.2 for it
  under the 15 px background.
- Predicted (0.95): "confirms", with S between 8.5 and 11.5 and reach 0.8 or more.
- Against the reader: a verdict other than "confirms", or S at or below the largest control.

## Positive control: the second read's reader at 2010 WD81

Written 2026-12-27T05:30Z, before the second read's reader runs on this body. The reader of the second read (straight tracks about
the shift, tile-bounded null, seed 8010, injections at factors 1.0, 0.7 and 0.5, and its verdict function) reads
2010 WD81 on the 142 px square of the first reader's control, with the same field, stars and vectors. No threshold
and no verdict rule changes.

- Code changed before this section: the side of the square passes through `fits_tile`, `reference_member`,
  `read_family` and `evaluate_second` (84 px by default); the verdict cells of the second tables come from one shared
  function, and the retained tables recompute byte for byte; `known_body_control.py second` runs the reader with
  sign 1, because the control's shift is the body's own motion from the first bin to the epoch; the record binds to
  `tables/control/second.tsv`.
- Seen beforehand: the first reader's result on these pixels (S 9.89 above 21 controls, "confirms"), the blind
  search's 10.9 to 11.2, and the geometry: place pixel (40.7, 71.4), shift (-60, 0); the exact straight track lies a
  median 0.81 px and at most 1.07 px from the body's path, and the member (0, -2) a median 0.35 px; the matched
  family keeps 1539 of 1755 members and fourteen translates.
- The opposite family is not read on this square: its exact track through the place pixel leaves the 12 px margin
  (204 px is the first even side on which both exact tracks fit). The criterion "matched half above opposite half"
  is therefore not evaluable here, and its absence counts neither way.
- Predicted (0.95): the matched family reads "confirms", S between 8 and 11.5, above every control; reach 1.00 at
  factor 1.0 (0.9), 0.9 or more at factor 0.7 (0.85) and 0.8 or more at factor 0.5 (0.6).
- Against the reader: a matched verdict other than "confirms", or S at or below the largest control.

## Third read: the printed shift and its mirror on squares of the whole CCD

Written 2026-12-27T12:00Z, after the geometry of the squares and before any pixel of a square is read. The commit time
of this section precedes every `run_utc` in `tables/direction/scores/`.

Table 2 prints a positive x shift at all seventeen candidates. Section 4.3.1 of the paper bounds the search at
4 to 47 px in x on one side and at -8 to 8 px in y, and the text states no sign convention for a shift. At
candidates 8 to 13, on camera 3 CCD 2, a bound orbit moves the other way (`tables/crosscheck.tsv`, sign -1). The
second read took that direction, here called mirror, at all six places. The direction as printed left the 84 px
tile at five of them, because a tile is centered on the midpoint of the mirror motion; it was read at candidate 9
alone, without an injection.

### Design

- Field: the binned sector 19 camera 3 CCD 2 field of the box-size study (194 bins), its retained Gaia cones and
  the retained TESS vectors. No request leaves the machine.
- Squares: 140 px, centered on the published place at the epoch. 140 is the smallest even side at which, at each
  of the six places, all 1485 members of both directions fit at the place and each direction keeps six or more
  translates (`published_shift_direction.py geometry`, geometry alone; `tables/direction/geometry.tsv`: 13 or 14
  translates a direction).
- Reader: `evaluate_second` of the second read, unchanged, with its seed, null, translates, injections, levels and
  verdict rule. `published_shift_direction.py run` calls it once a direction: with the printed shift (sign +1) and
  with its negative (sign -1). The matched family of a run is that run's direction and carries the injections at
  factors 1.0, 0.7 and 0.5; its opposite family is the other direction on the same square.
- Table: `tables/direction/direction.tsv`, one row a candidate and direction, under the second read's cells.

### Seen beforehand

- The second read's mirror scores on the tiles (1.85 to 2.99, none above all its controls) and the printed
  direction at candidate 9 (2.31, level 7/10); the positive control, where the same reader scores 2010 WD81 at
  7.54 above 29 controls on a 142 px square of camera 1.
- An exploratory lookup of the blind peak lists of this CCD, which hold bound-orbit tracks alone: no listed peak of
  snr 5 or more within 4 px of the midpoints of the mirror motion. The printed direction lies in no trial grid of
  the blind search, so no score along it has been seen at 8 and 10 to 13.
- Geometry: the six published places lie within 0.04 px of whole detector pixels under the frame's own WCS, inside
  the 256 px cutouts whose origins table 2 prints, so the paper's x and y are detector columns and rows.

### Predictions

- P10 (0.85). In the printed direction at most one of the six places scores above all its controls; two or more
  count against, and count for a signal along the printed shift. With 27 or 28 controls a place without a source
  stands above all of them with a chance near 1/28.
- P11 (0.85). The same in the mirror direction.
- P12 (0.75). Every one of the twelve scores lies between 1.5 and 3.6. A score of 4.5 or more in either direction
  counts toward a source at that place.
- P13 (0.7). Reach at factor 1.0 is 0.8 or more at five or six places in each direction, and at factor 0.5 it is
  0.8 or more at three or fewer.
- P14 (0.8). At each place the opposite family of one run and the matched family of the other run, which are the
  same tracks on the same square, score within 1e-6 of each other. A larger difference is a finding about the
  reader, and the table prints both.
- P15 (0.9). Neither direction outscores the other at all six places.
- Control that can fail: in every run an injected copy at factor 1.0 is recovered at a translate; a run without
  one reads "cannot reach". The census names no slow body on this CCD, so no known body can serve.

### What the read cannot show

- The paper's convention. Two directions without a detection leave open whether a printed shift is the motion of
  a source or the displacement applied to a frame.
- A source fainter than the reach, off a straight track, or farther than 13 and 2 px from the printed shift.
- Independence of the sky: the frames are those of the paper, and the mirror rows repeat the second read on
  another square, star-model fit and binning.
