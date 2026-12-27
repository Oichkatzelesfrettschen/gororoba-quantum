# Forced reads at the sector 19 candidates of Rice and Laughlin 2020

Neither read separates the eleven published places from their controls. The set statistic is 0.480 (two-sided p
0.82) for bound tracks at the published distance and 0.466 (p 0.70) for straight tracks about the published
shift. Injected copies of the published flux at translated positions score above the uninjected controls: 51 of
53 in the first read, and 60 of 62 at full flux, 55 at 0.7 and 41 at 0.5 in the second. The first read calls no
place "confirms", five "contradicts" (11 to 15) and six "undecided"; the second calls none "confirms", five
"contradicts" (8, 9, 11, 12, 15) and six "undecided". Each "contradicts" concerns a source of the published flux
on the tracks of that read, and the first read's verdicts at 11 to 14 carry the limits stated below. A positive
control at 2010 WD81 (V 21.27) reads "confirms" under both readers on a 142 px square (the second read's matched
family only); the first reader's 84 px form could not reach a verdict. A third read on 140 px squares of the
whole CCD takes the shift as printed and its negative at candidates 8 to 13: the twelve scores are 1.75 to 3.06
where a copy of the published flux scores 5.8 to 7.7, so the frames carry a source along neither direction. Its
rule words are one "confirms" (candidate 8 as printed, 2.981 against a largest control of 2.957, level 1/30),
six "contradicts" and five "undecided"; one such word among twelve runs has a chance of about one in three
without a source, and the flux on that exact track is +0.006 +- 0.032 e/s.

One secondary read of the first pass stands out: the PCA place of candidate 10 scores 4.13, above all 13 of its
controls (level 1/14). Of the four PCA rows that differ from their poly rows, two have 13 controls (9 and 10),
8 has 11 and 14 has one, so the chance of a level of 1/14 among them is 27/196. It carries no verdict.

The published x shifts are all positive, and the paper states its blind search ranges as positive too (4 to 47 px
in sector 18, 5 to 56 px in sector 19). The physical track of a distant body on these frames runs toward -x at
nine places and toward +x at 14 and 17 (camera 3 CCD 3 and camera 4 CCD 3); candidate 7, on camera 2 CCD 3, runs
toward -x, so the CCD number alone does not give the sign. Unless the authors reoriented their frames, their
stacks ran against the parallax motion on one of the two subsets. The first read takes the physical direction at
every place. The opposite direction fits these tiles at candidate 9 alone.

The record is [PREDICTION.md](PREDICTION.md); `python rice_laughlin_forced.py table tables --check`
recomputes the tables below from `tables/scores/`. The rows of `tables/published.tsv` are the sector 19
rows of table 2 of Rice and Laughlin 2020, arXiv:2010.13791v4. The sections up to "Run" describe the first read.

## Verdicts

S is the forced score, K the number of controls, b the controls at or above S.

| Number | au | V | S | control median / max | forward / reversed median | b / K | level | reach | injected median | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 7 | 106.7 | 20.74 | 3.24 | 3.22 / 4.30 | 2.791 / 3.272 | 4 / 9 | 1/2 | 1.00 | 13.70 | undecided |
| 8 | 107.1 | 22.02 | 1.84 | 1.69 / 2.46 | 2.149 / 1.649 | 3 / 9 | 2/5 | 0.75 | 5.67 | undecided |
| 9 | 201.7 | 21.77 | 2.22 | 1.90 / 4.01 | 1.990 / 1.899 | 4 / 13 | 5/14 | 1.00 | 7.24 | undecided |
| 10 | 91.5 | 21.89 | 3.19 | 3.15 / 4.05 | 3.064 / 3.276 | 4 / 11 | 5/12 | 1.00 | 7.39 | undecided |
| 11 | 162.1 | 21.92 | 2.02 | 2.34 / 3.11 | 2.415 / 2.343 | 10 / 13 | 11/14 | 1.00 | 6.47 | contradicts |
| 12 | 126.0 | 21.85 | 1.85 | 2.44 / 4.58 | 2.186 / 2.678 | 12 / 13 | 13/14 | 0.83 | 7.25 | contradicts |
| 13 | 98.0 | 21.96 | 2.69 | 2.78 / 3.23 | 2.147 / 2.828 | 6 / 11 | 7/12 | 1.00 | 6.73 | contradicts |
| 14 | 81.8 | 22.23 | 3.28 | 3.61 / 4.05 | 3.645 / 3.613 | 3 / 5 | 2/3 | 1.00 | 5.56 | contradicts |
| 15 | 119.9 | 21.91 | 2.27 | 2.72 / 3.34 | 2.818 / 2.643 | 9 / 11 | 5/6 | 1.00 | 7.50 | contradicts |
| 16 | 91.7 | 22.04 | 3.11 | 2.81 / 3.97 | 2.671 / 2.933 | 4 / 11 | 5/12 | 1.00 | 7.00 | undecided |
| 17 | 85.6 | 22.20 | 3.13 | 2.74 / 3.88 | 2.548 / 2.941 | 3 / 11 | 1/3 | 1.00 | 6.28 | undecided |

The PCA rows whose place or distance differ: 8 scores 1.28 (level 11/12), 9 scores 0.67 (level 1), 10
scores 4.13 (level 1/14, above all its controls), 14 scores 3.27 (level 1/2: one control, the reversed one at
the place, which it exceeds). No PCA row carries a verdict or a reach.

Four "contradicts" verdicts are weaker than the word:

- At 11 and 12 the published shifts lie 4.7 and 3.6 px outside the bound family and are unread here; the
  injections run on the nearest bound velocity.
- At 13 the place exceeds 4 of its 5 forward controls, and the verdict rests on the reversed ones.
- At 14 the verdict has five controls under the fallback rule, and more than half of the family at the place
  passes within 12 px of the tile edge (a review reading, not recomputed here).

The set statistic under other choices (`tables/sensitivity.tsv`):

| Places and controls | places | mean mid-rank | two-sided p |
|---|---|---|---|
| all eleven | 11 | 0.480 | 0.82 |
| without 10 | 10 | 0.465 | 0.71 |
| without 11 | 10 | 0.503 | 0.98 |
| forward controls only | 11 | 0.514 | 0.87 |
| reversed controls only | 11 | 0.453 | 0.59 |
| the six places of the family translate rule | 6 | 0.407 | 0.44 |

## Predictions

| | Prediction | Measured | Outcome |
|---|---|---|---|
| P1 | at most two "confirms"; four or more count against | none | held |
| P2 | two-sided p above 0.05 | p = 0.82, mean mid-rank 0.480 | held |
| P3 | candidates 9 and 11 "cannot reach"; reach 0.8 at either counts against | reach 1.00 at both | failed |
| P4 | reach 0.8 or more at 10, 13, 14, 16, 17 | 1.00 at all five, under the fallback translate rule | held under the fallback |

P3 fails: the three-day window of V4 leaves a source of 0.8 to 1.0 px per day detectable at the published
flux, with injected medians 7.2 (candidate 9) and 6.5 (candidate 11) against control maxima 4.0 and 3.1.

## Translate rule

The 12 px rule on every stacked pixel of the whole family leaves 0 forward translates at candidates 10, 14,
16 and 17 and 2 at 13, which are the five candidates of P4. The record, written before the first pixel
request, applies the rule to the track of the published velocity alone where fewer than three translates
pass (`tables/crosscheck.tsv`, `translate_rule`). Under the family rule alone, 10, 14, 16 and 17 have
no forward control and no reach, so P4 is not evaluable and the "contradicts" at 14 does not exist. The
family rule holds at the other six with 4 to 6 translates.

## Reading the verdicts

- "contradicts" asks for S below the median of the controls, which a place without a source meets about
  half the time. The injected scores carry the depth: at candidate 7 the four copies score 13.0 to 13.9
  and the published place 3.24. The rule calls 7 "undecided" because S exceeds the control median by less than 0.03.
- The reading rests on the stated epoch of the published places (JD 2458838.92) and on their distances. A
  place that holds at another time puts the source outside the 2 px family. No alternative epoch was read.
  The next discriminating check is a predicted read at the authors' own frame times or astrometry.
- The family holds bound velocities. At candidates 11 and 12 the nearest bound velocity misses the
  published shift by 4.7 and 3.6 px (other poly rows: under 0.7 px), so their published motion lies
  outside the family at the published distance, or the published shift follows another convention.
- The sign of the published shift against the physical track is -1 at nine candidates and +1 at 14 and 17.
- Candidate 14 has two forward translates and five controls even under the fallback: its smallest level is
  1/6.
- The null pools a box of 101 by 101 px over an 84 px tile and replicates the edge pixels into it. Its 24 tracks
  are drawn from a pool in which 94 percent of the velocity lattice points lie below 77 au. `null_check`
  compares the forward axis alone.
- Reach is measured at the translates, not at the published place, and depth varies inside a tile: the
  copy at offset (0, -16) of candidate 8 scores 2.09 and that at (-2, 24) of candidate 12 scores 4.05.
- In `tables/crosscheck.tsv`, `track_dx` and `track_dy` run from the first bin to the last, and
  `misfit_px` compares the published shift with the displacement from the first bin to the epoch.
- The tiles of candidates 10 and 11 overlap (corners 1099, 1202 and 1125, 1207), so their ranks are not
  independent; the set statistic assumes independence.
- The translates step by 8 px and the matched filter spans 11 px, so the wings of a source at the place enter
  its nearest controls. That raises a control and works against "confirms" alone.
- The injections share the reader's world coordinate system and do not test the mapping of a place to
  pixels. All eleven places fall within 260 px beyond the published `cutout_origin` in both axes.
- The published magnitudes come from the authors' calibration, and the TESS band is not V. A verdict
  concerns a source of that flux, not a different one.

## Run

The null draws its tracks with the engine's seed `NULL_TRACK_SEED`.

Each candidate took 51 to 125 s on an RTX 4070 Ti, with at most 2.01 GiB of card memory reserved. The NumPy
null maps differ from `empirical_null` on the card by at most 1.3e-7, with equal masks. No control was
dropped for coverage, no tile holds a pixel off the science area, and the published places had coverage in
every member.

## Second read: straight tracks about the published shift

The design and predictions are the section "Second read" of [PREDICTION.md](PREDICTION.md) and its amendment.
Tables are in `tables/second/`; `rice_laughlin_forced.py second table tables` writes them and
`table tables --check` recomputes them. S is the largest score of the matched family, K the number of controls,
reach the share of injected copies above the controls at flux factors 1.0, 0.7 and 0.5.

| Number | members kept | S | control median / max | forward / reversed median | level | forward / reversed level | reach 1.0 / 0.7 / 0.5 | verdict |
|---|---|---|---|---|---|---|---|---|
| 7 | 1258 | 2.71 | 2.57 / 3.94 | 2.95 / 2.40 | 1/2 | 5/7 / 3/8 | 1.00 / 1.00 / 1.00 | undecided |
| 8 | 1420 | 2.19 | 2.52 / 3.01 | 2.18 / 2.77 | 4/7 | 3/7 / 3/4 | 0.83 / 0.50 / 0.50 | contradicts |
| 9 | 1485 | 2.35 | 2.84 / 3.78 | 2.69 / 2.90 | 5/7 | 6/7 / 5/8 | 1.00 / 1.00 / 0.83 | contradicts |
| 10 | 937 | 2.99 | 2.48 / 3.64 | 2.22 / 2.61 | 2/7 | 2/7 / 3/8 | 1.00 / 1.00 / 0.67 | undecided |
| 11 | 904 | 1.85 | 2.29 / 3.11 | 2.11 / 2.35 | 11/14 | 5/7 / 7/8 | 1.00 / 1.00 / 0.83 | contradicts |
| 12 | 1365 | 2.31 | 2.31 / 3.47 | 1.89 / 2.54 | 7/12 | 1/3 / 6/7 | 1.00 / 1.00 / 0.60 | contradicts |
| 13 | 764 | 2.29 | 2.06 / 2.88 | 1.64 / 2.51 | 3/7 | 2/7 / 5/8 | 1.00 / 1.00 / 0.67 | undecided |
| 14 | 680 | 1.09 | 2.51 / 2.96 | 2.71 / 2.18 | 1 | 1 / 1 | 0.67 / 0.67 / 0.67 | undecided |
| 15 | 1305 | 2.50 | 2.72 / 3.46 | 2.58 / 2.72 | 5/7 | 4/7 / 7/8 | 1.00 / 1.00 / 0.83 | contradicts |
| 16 | 1232 | 2.56 | 2.40 / 4.74 | 2.42 / 2.40 | 3/7 | 3/7 / 1/2 | 1.00 / 0.67 / 0.17 | undecided |
| 17 | 790 | 2.74 | 2.41 / 3.31 | 2.31 / 2.41 | 2/7 | 3/7 / 1/4 | 1.00 / 0.83 / 0.50 | undecided |

The opposite family is read at candidate 9 alone (780 of 1485 members, 4 translates): S 2.31, level 7/10. It has
no injection, so its rule word is "cannot reach". The other ten places are unreadable in that direction on these
tiles.

| | Prediction | Measured | Outcome |
|---|---|---|---|
| P5 | at most one matched place above all its controls | none; the lowest level is 2/7 | held |
| P6 | matched set p above 0.05 (opposite half dropped by the amendment) | p 0.70, mean mid-rank 0.466 | held |
| P7 | reach 0.8 or more at ten or more places at factor 1.0, at five or fewer at 0.5 | ten places; four places | held, by one copy |
| P8 | neither 11 nor 12 above all its controls | levels 11/14 and 7/12 | held |
| P9 | at no place both orbits above 3 errors on the exact track | none of the ten evaluable places | held |

P5 and P6 are consistency lines: the first read's scores on the same tiles were known when they were fixed. P8
holds with probability 0.85 at places without a source (13/14 times 11/12), and P9 could hardly fail once single
orbits read several formal errors below zero. P7 is the one line of the five that these tiles could have failed,
and it holds by one copy. The amendment was committed at 03:57:59Z, after the runs of candidates 7 and 8 had ended
(03:50:27Z and 03:56:17Z) and before that of candidate 9 began.

The reach at three flux factors is the bound these reads give: the smallest factor read with a reach of 0.8 or
more is 0.5 at four places (7, 9, 11, 15), 0.7 at four (10, 12, 13, 17) and 1.0 at two (8, 16); candidate 14
reaches 0.67 at each factor.

P7 holds by one copy. The tenth place is candidate 8 at reach 5/6, and its copy at offset (0, -24) scores 3.020
against a largest control of 3.010. On the exact track's own score the reach at 8 and at 14 is 0.67, and nine
places reach 0.8.

Candidate 14 is a special case. Its exact published track leaves the tile from the pixel nearest the place, so
the family takes translates, direct flux and injections from the exact rate through the next pixel (4 of the 11
place pixels pass), and P9 is not evaluable there. The estimate in the prediction passed the nearest pixel; the
tile's own times do not. The code gained that fallback after all eleven had run, and a second change
moved the injected copy of candidate 14 to the same pixel. Candidate 14 was run three times: the first did not
read it, the second injected from the subpixel place, and the retained record is the third. S is the same in the
second and third runs. Both changes act only where the exact track through the pixel nearest the place fails, so
the other ten records, from the code before them, are unchanged by construction; they were not rerun.

### Direct flux

The matched-filter flux of the exact published track, all bins, lies between -0.28 and +0.08 e/s at the eleven
places, with formal errors of 0.02 to 0.03 e/s (`tables/second/flux.tsv`). Single orbits run from -0.51 e/s (14) to +0.22
e/s (10). Negative values many errors from zero show that the
formal error, which holds the pixel variance alone, understates the scatter of a track sum, so no upper limit is
drawn from it. An injected copy returns 0.33 to 0.82 of its flux through the star model and background
(`recovered_fraction`).

The null of each family pools inside the tile, its card recomputation differs by at most 9.7e-8 on both axes, and
the injected copies that fall short of a control are listed in `tables/second/injections.tsv`.

## Positive control: 2010 WD81

The first read's reader on an 84 px square of the retained binned camera 1 CCD 4 field, at the place, distance
and shift that the retained orbital elements give (1.28 px from the census place at its epoch), scores 9.69. The
one control, the reversed read at the place, scores 4.48. The body moves 60 px between the first bin and the
epoch, no forward translate keeps that track inside the tile, so there is no injected copy, and the rule returns
"cannot reach" (`tables/control/verdicts.tsv`). The prediction was "confirms": it fails on the rule's reach
condition while the place stands above the control. The geometry fixes that outcome before any pixel is read: a
60 px track and two 12 px margins exceed the 84 px square. The finding is a limit of the reader, which gives no
translate, and so no verdict, for a track of this length; the control as designed could not test the verdict
rule. The published shifts run from 19 to 47 px. The script of this 84 px control entered the repository with the
report, 33 minutes after its run; its prediction precedes the run, and the code as run is not on record before it.
The scripts of the two 142 px controls are part of their prediction commits and did not change before their
results.

The same reader on a 142 px square of the same field reads "confirms": S 9.89 above all 21 controls (largest
4.15), with all 10 injected copies above the controls (6.7 to 10.3, reach 1.00). 142 px is the smallest even side,
under the same midpoint centering, at which the whole track family fits at the place and at least six forward
translates pass; it keeps ten. An odd side of 141 px passes the same two rules. The reader and the control take the side of the square for this run, and the stars
come from the retained cones of the four 140 px tiles the square overlaps. The prediction, committed before the
run, was "confirms" with S between 8.5 and 11.5 and reach 0.8 or more: it holds. The 84 px record stays as run.

The second read's reader, with its own prediction, reads the matched family on the same square as "confirms":
S 7.54 above all 29 controls (largest 3.86), over 1539 of 1755 members and fourteen translates
(`tables/control/second.tsv`). Its reach is 1.00 at factors 1.0 and 0.7 and 0.57 at 0.5. The copies at factor 1.0
score 5.6 to 9.6. The prediction held on the verdict and on the reach at 1.0 and 0.7, and missed on two numbers:
S lies under the predicted 8 to 11.5, and the reach at 0.5 lies under the predicted 0.8. The opposite family is
not read on this square, because its exact track leaves the 12 px margin (204 px is the first even side that holds
both exact tracks), so the comparison of the matched half with the opposite half is not evaluated.

Shown to confirm a real body: the first read's reader and the second read's matched family, through their chains
and verdict rules, on a 142 px square. Not shown: the second read's opposite family (read at candidate 9 alone),
and either reader on the 84 px squares of the candidates against a real body. The eleven verdicts stay as they
stand: five "contradicts" and six "undecided" in each read. The control shows that neither rule is unable to
return "confirms" on a real body; it does not turn an "undecided" into a statement about the place, and it does
not measure the reach in the candidates' fields, which their own injections do. Limits of the control: the body is
brighter than ten of the eleven candidates (0.91 e/s against 0.38 to 0.57, with candidate 7 at 1.48), at half its
flux the second reader recovers 8 of 14 copies, it lies on camera 1 and the candidates lie on cameras 2 to 4, and
the flux scale of the injections is anchored on it.
`known_body_control.py` produces the record.

The second read ran on an RTX 4070 Ti, 114 to 286 s per candidate, with at most 1.49 GiB of card memory
reserved. `tables/place-check.tsv` gives each published place's pixel from the tile's world coordinate system
relative to the published `cutout_origin`: every one lies within 0.10 px of an integer pixel.

## Third read: the printed shift and its mirror at candidates 8 to 13

Record: the section "Third read" of [PREDICTION.md](PREDICTION.md), committed at 12:02:55Z; the twelve runs started
between 12:03Z and 14:43Z (`run_utc` of each score file). Squares of 140 px of the binned camera 3 CCD 2 field,
centered on each published place; the reader of the second read, unchanged, once with the shift as table 2 prints
it and once with its negative. Table: [direction.tsv](tables/direction/direction.tsv), which
`published_shift_direction.py table tables --check` recomputes after checking the twelve score files against the
geometry, the plan, the flux scale, the sign and the card's null. Each run took 608 to 731 s on the RTX 4070 Ti.

| Number | Printed: S, level, word | Mirror: S, level, word | Reach at 1.0, 0.7, 0.5: printed; mirror | Injected median S at 1.0 and 0.5 | Flux on the exact track, e/s: printed, mirror; published |
|---|---|---|---|---|---|
| 8 | 2.98, 1/30, confirms | 2.54, 11/30, undecided | 1.00, 0.86, 0.79; 0.93, 0.64, 0.36 | 5.8 to 6.2; 3.5 to 3.7 | +0.01, +0.10; 0.46 |
| 9 | 1.75, 27/28, contradicts | 2.04, 13/15, contradicts | 1.00, 0.85, 0.62; 1.00, 0.79, 0.21 | 6.7 to 6.8; 3.9 to 4.0 | -0.01, -0.14; 0.57 |
| 10 | 2.75, 3/14, undecided | 3.06, 2/7, undecided | 1.00, 1.00, 0.54; 1.00, 1.00, 0.85 | 7.5 to 7.7; 4.4 to 4.6 | +0.09, -0.23; 0.51 |
| 11 | 2.96, 3/28, undecided | 1.97, 27/28, contradicts | 0.92, 0.85, 0.31; 1.00, 0.85, 0.62 | 6.5 to 7.3; 3.4 to 4.4 | -0.19, -0.05; 0.50 |
| 12 | 2.53, 15/28, undecided | 2.54, 17/28, contradicts | 0.77, 0.77, 0.23; 0.92, 0.69, 0.54 | 6.9 to 7.0; 4.0 to 4.2 | -0.16, +0.09; 0.53 |
| 13 | 2.01, 19/28, contradicts | 2.35, 15/28, contradicts | 1.00, 0.92, 0.38; 1.00, 0.77, 0.69 | 5.8 to 6.2; 3.3 to 3.6 | -0.10, -0.04; 0.48 |

| | Prediction | Measured | Outcome |
|---|---|---|---|
| control | every run recovers an injected copy at factor 1.0 | reach 0.77 to 1.00 in the twelve runs | holds |
| P10 | printed: at most one place above all its controls | one, candidate 8 | holds |
| P11 | mirror: at most one | none | holds |
| P12 | every score between 1.5 and 3.6 | 1.75 to 3.06 | holds |
| P13 | reach at 1.0 of 0.8 or more at five or six places a direction, at 0.5 at three or fewer | five and six; none and one | holds |
| P14 | the opposite family of one run equals the matched family of the other to 1e-6 | equal to the last digit at all twelve | holds; a control of the implementation, since both runs execute one deterministic reader (review record) |
| P15 | neither direction outscores the other at all six places | printed larger at 8 and 11, mirror at 9, 10, 12 and 13 | holds |

- **The data carry neither direction.** The twelve scores lie between 1.75 and 3.06. A copy of the published flux
  injected on the same square scores 5.8 to 7.7 at the median and one of half that flux 3.3 to 4.6; the flux on
  the exact track is within -0.23 to +0.10 e/s where the published magnitudes give 0.46 to 0.57. No place holds a
  source of the published flux moving by the printed shift or by its negative.
- **The one rule word "confirms" is what the level predicts.** At candidate 8 the printed direction scores 2.981
  against a largest control of 2.957, which the frozen rule calls "confirms" at level 1/30. Twelve runs at that
  level return one such word or more without a source with a chance of about one in three, and P10 allowed for
  one. The member that scores it lies 13 px from the printed shift, at the edge of the family; the flux on the
  exact printed track is +0.006 with a formal error of 0.032 e/s, and a copy of the published flux scores 5.81
  there. It is recorded as the rule gives it and is no detection.
- **The mirror rows repeat the second read on other squares**: 2.54, 2.04, 3.06, 1.97, 2.54 and 2.35 here against
  2.19, 2.35, 2.99, 1.85, 2.31 and 2.29 on the 84 px tiles, with another star-model fit, binning and translate set.
- **The paper's convention stays open.** The published places lie within 0.04 px of whole detector pixels, so its
  x and y are detector columns and rows; its text states no sign for a shift; and the frames show a source along
  neither sign. Whether a printed shift is the motion of a source or the displacement applied to a frame is not
  settled by these frames.

Limits of the third read. It reads the rows of the polynomial baseline; the paper's rows of the PCA baseline give
other places and shifts at candidates 8 to 10 and are not read. The background removes a median over a window of
3 days, which takes a part of the light of a slow source (0.8 to 1.0 px a day at candidates 9 and 11); the
injected copies pass through the same background, so the reach includes that loss. A square of even side holds
one pixel more below and to the left of the place, and the two directions differ by one translate at candidate 9.
The check binds each score file to its square, plan, flux scale, sign and null; a score itself recomputes only
from the frames on a card, and the commit holds its bytes. The frames are those of the paper.

## Provenance

- MAST TESScut, sector 19: eleven 84 x 84 px tiles, 163,137,858 or 163,137,860 bytes each, 1,794,516,456
  bytes in all, fetched 2026-12-27T02:26:49Z to 02:29:01Z. Bytes, sha256, query and times:
  `tables/provenance.tsv`. The first request follows the prediction commit (02:26:39Z). The time printed
  inside the prediction record reads one minute later than its own commit; the commit time governs.
- ESA Gaia archive, `gaiadr3.gaia_source`, one cone of radius 0.67 deg per tile:
  `tables/cones.tsv` (copied from the query receipts; `--check` does not recompute it). The service answered some requests with HTTP 503, and the cones were requested
  again.
- JPL Horizons, TESS (-95) heliocentric ICRF vectors, hourly over BTJD 1815 to 1842: 84,898 bytes, sha256
  `9f78be211951e6ce30a568b83ab4db5d820f06eb43115b5ad36c1f0e79ece064`, fetched 2026-12-27T02:26:16Z.
