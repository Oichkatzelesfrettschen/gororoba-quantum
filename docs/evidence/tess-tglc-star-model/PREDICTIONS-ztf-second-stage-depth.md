# Predictions: the reach of one ZTF season at the admitted TESS places

Written 2026-12-28T17:31Z, before any frame table of these places is read. The design is
[DESIGN-ztf-second-stage.md](DESIGN-ztf-second-stage.md); the places are the forward lists that
[ztf_second_stage_checks.py](ztf_second_stage_checks.py) wrote under a rule committed before the count: 70 on CCD 3
and 49 on CCD 4 at a shell score of 6.0 or more.

## What is known

- The two stacked places reach a joined 5 sigma limit of r 22.68 and 22.77 by the predictor, and the control field
  22.89.
- One probe of the archive: a cutout of a difference image is served, and its pixels equal those of the whole
  quadrant.
- The orbit family of the first two places of CCD 3 strays up to 285 and 47 arcsec from the reference path over the
  100 days. The byte prediction below was written after those two values.

## Method

- One frame-table query a place, over the box that holds its reference path in the 100 days about T0. The reference
  orbit is the refit at the place's own trial distance.
- An image counts when its quadrant holds the path at its own time. The joined limit in r takes g - r = 0.65.
- **In reach:** the joined limit, moved to a bar of S 9.96, is r 21.8 or fainter. 9.96 is the highest bar of the
  design's two places; r 21.8 is V 22.0, the faint end of the search's grid (0.50 e/s), at V - r = 0.2.

## Predictions

- **D-1 (control).** The CCD 3 body, first on the list of CCD 3, gives the 52 r and 47 g images of its tracked frame
  table. Against: any other count.
- **D-2 (reach).** At least 95 of the 119 places are in reach. Against: fewer. The design closes the line below 60.
- **D-3 (bytes).** Cutouts of one size for a whole place, as the stack's code cuts them, cost at least the 1.1 GB of
  its compressed quadrants at the median place. Against: a lower median.

A place in reach is not a detection, and the predictor certifies no depth: the design lists what it leaves out.

## Revision of 2026-12-28T18:10Z

Written after one outside read of the text above and before any limit, reach or image count is computed from a new
frame table. Three of the 119 tables had arrived; their sizes and row counts were seen. The text above stays as it
was; where the two differ, this section holds.

What the read found, checked on tracked tables:

- **The predictor fails on one night's crowd.** The two orbits stacked at (1629, 1859) on CCD 4, the first place of
  that list, have 166 of 264 images in one night. The predictor gives r 23.86 where the injections give 22.76 and
  22.79. One night and filter now weighs as six images at most: 166 / 5.45^2 = 5.6 by the spread that stack
  measured. The capped limits are 22.68, 22.77, 22.81 and 22.81 against 22.71, 22.79, 22.76 and 22.79. The cap comes
  from the spread, not from the recovery, and rests on one such night.
- **Most places lie near the Galactic plane,** where the survey spends such nights, so the cap can matter often.
- **The bar.** Those two stacks have a null sd of 0.53 and 0.55. For a pool in which each cell is left out of its own
  mean and sd, 80 cells and a Gumbel law, the bar is about 6.1 sd over the mean: 9.3, 9.8, 10.2 and 10.4 on the four
  stacks. The bar of the reach rule moves from 9.96 to 10.2.
- **The distance range.** A family that ends at 60 au cuts the distances that a place at 42 to 60 au allows. Such a
  place now takes 0.65 to 1.45 times its trial distance. This changes the cutout size and not the path.

Predictions:

- **D-1 (controls), replaced.** The first place of CCD 3 gives 98 images, 52 r and 46 g, and the first of CCD 4
  gives 264, 221 r and 43 g: the images of their tracked tables that hold the path at the place's own trial
  distance. The 99 of the first text belong to a path at 39 au. Against: any other set of images.
- **D-2 (reach), kept at 95 of 119** under the capped limit and the bar of 10.2. The design closes the line below 60.
- **D-3 (bytes), withdrawn.** It set forward cutouts against quadrants of both senses, and the sizes that decide it
  were computed after it. On the first sizes it would have failed.

## Second revision, 2026-12-28T18:52Z

Written after a second outside read. Sixteen tables had arrived; their sizes and row counts were seen, and no limit,
reach or image count had been computed from one.

- **The bar is 10.4,** the highest of the four stacks. 10.2 was the third of them, and the text gave no reason to stop
  there. The 6.1 sd behind these bars comes from a simulation that is not retained; the second reader's own gave 5.9
  to 6.1. The bar only has to stand at or above what a real place needs, and it is the same for every place, though the
  bar of a real stack follows its own cells.
- **The cap holds for a whole night,** both filters together, since the stack divides the map of a night by one spread.
  The capped limits of the last two stacks become 22.80.
- **D-1 is a control on the archive's answer and not a prediction:** its counts follow from tracked tables. It fails if
  the new queries miss an image or return one the old tables lack.
- **D-2 stays at 95 of 119,** now at the bar of 10.4, and is the one prediction left. Images that the path crosses near
  an edge count in full, here and on the four stacks the predictor was held against. The count at 10.2 is reported
  beside it.

## Note of 2026-12-28T20:51Z

No number changes. 55 of the 119 tables had arrived, and still no limit, reach or image count had been computed from
one.

- The reason given for a cap on a whole night was too wide. The stack divides a night by its spread only for the two
  fields named in its `MEASURED` list, the two at (1629, 1859). A stack of the new places needs the same rule; the cap
  assumes it has it.
- D-1 compares sets of images, and stage `depth` prints the images that either table holds alone.
- 95 of 119 is a judgment: the four stacks reach r 22.68 to 22.80 where 22.60 is needed, a margin of 0.08 to 0.20 mag,
  and a place loses 0.08 mag with 14 percent of its images. A fifth of the places may lie on fewer.

## Note of 2026-12-28T20:58Z

No number changes, and still nothing has been computed from a new table. Stage `depth` was rehearsed on the first
place of each CCD with the tracked frame tables of their earlier stacks.

- Both places read in reach there, so two of the 119 were known. D-2 rests on the other 117, and its bar stays 95 of
  119.
- The four bars, mean + 6.1 sd of each stack's offset cells, are now lines of `checks.txt`: 9.26, 9.81, 10.21, 10.40.
- `depth` prints the count under each rule this record has held: the bar 10.4 and 10.2 with the cap, and 9.96 without.
  It exits 1 when the images of a control differ.

## Cutouts sized by date, 2026-12-29T01:01Z

Written before the run. The prices in gigabytes take a cutout sized by the date of its image, and the stack's code reads one
size. Stage `dated` of [ztf_second_stage_tail.py](ztf_second_stage_tail.py) stacks the first grid of the CCD 3 body again from
the retained images and lets each image's map see no more pixels than such a cutout holds. No image is requested.

- **C-1.** Over the 80 null cells the new S differs from the tracked one by an sd of at most 0.20, by at most 0.6 in any cell
  and by at most 0.06 in the mean, and the body reads 12.0 to 12.8 (tracked: 12.29). The limits are those of T-1b: a smaller
  crop moves the 32 px noise blocks, and nothing else should change. Against: any limit passed. The prices by date would
  then lose their support, and a request takes the size of one cutout for the whole place, about twice as many bytes.

## Outcome, 2026-12-28T23:58Z

D-1 holds: both controls give the images of their tracked tables. D-2 holds: 99 of 119 places are in reach at the bar of
10.4 with the cap, 101 at 10.2 and 108 under the first rule. The images behind the counts are in `held-ccd3.tsv.gz` and `held-ccd4.tsv.gz`. [The results](ztf-second-stage-results.md) hold the rest.

C-1 holds, read at 2026-12-29T01:19Z: over the 80 null cells the difference has mean -0.011, sd 0.152 and largest 0.356, and
the body reads 12.48. The maps reached 334 to 643 arcsec from the path, where the stack reads 645 throughout.
