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
