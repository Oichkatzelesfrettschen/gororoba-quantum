# Prediction for the causes of the highest reversed peaks

Recorded 2026-12-31T16:41Z, before any score, scale or bin named here is computed for a listed peak. One core of sector 45 was
run to time the pass, and none of its scales or rescaled peaks was read.

## Question

The reversed pass of the blind search holds no body, yet its highest peaks set the bar R, and most of them lie at trial
distances beyond 77.8 au. Nearness to bright stars explains a part on a crowded field and does not explain the highest
([sector 45](sector-45/RESULT.md)). Two causes are tested.

1. **The null of far trials is too narrow.** The search scales every score by one null, drawn evenly from about 15,900
   trials of which some 650 are far ones. At four cores of CCD 3 the scores of far trials spread 1.08 to 1.16 times as
   wide at 15 px. Then far noise is read as a high score.
2. **A star on the path.** The lead at (323, 169) of sector 45 holds 2.1 to 2.3 sd more signal in its bins near a star
   than a body of steady brightness would leave.

## Method

- [surface_link.py](surface_link.py) `passes` and `grid` searches CCDs 3 and 4 of sector 19 and CCD 3 of sector 45, all of camera
  1, again with the variant V4-shell of the engine, which takes the null of each distance shell from 24 tracks of that
  shell. Nothing else differs from V4. Cause 1 was seen on CCD 3 of sector 19, so **sector 45 is the test** and the
  other two are read beside it.
- The planted bodies of the `grid7` pass are searched the same way on the three CCDs, 256 or 192 each.
- The bins of each reversed peak of the 250 highest of a CCD are held against the stars of G under 10. Near means within
  5 px, the middle of the three radii read on the lead. A peak counts when 3 bins or more are near and they carry 0.02
  to 0.8 of the weight. The excess is the signal of the near bins less their share by weight, in sd. The control moves
  all stars by 40 px along the columns, the rows and both, in eight directions.
- The 20 highest reversed peaks of each CCD are then named by class: far trial whose rescaled score falls under the
  95th percentile of the core maxima; star on the path with an excess of 2 or more; within 30 px of an edge of the
  science pixels; weight under half of what the same path gathers elsewhere in the core; none of these. Each class is
  given with its share among the reversed peaks of rank 101 to 250 and, where a place alone decides it, among the places
  of a grid.

## Known

Of the 50 highest reversed peaks 23 lie beyond 70 au on sector 45, 31 on CCD 4 and 35 on CCD 3; of the three highest of
each core 87, 115 and 123 of 192. R is 7.145, 7.268 and 7.167.

## Predictions

- **RC-1.** On sector 45 the null scale of the far shell at the places of its 50 highest far reversed peaks has a median
  of at least 1.05 times the scale the search used.
- **RC-2.** Under the null by shell at most half as many of the 192 peaks (the three highest of each core) of sector 45
  lie beyond 70 au: 43 or fewer.
- **RC-3.** R of sector 45 does not fall by more than 0.15, since its first shell stands at 7.13 and a null of its own
  raises it. R of CCD 3 falls by at least 0.15, since its far shell sets it.
- **RC-4.** The null by shell finds as many planted bodies over the new R as V4 does over its own, within 10 of each CCD.
- **RC-5.** The mean star excess of the counted reversed peaks of sector 45 stands above that of the moved stars by at
  least 0.3 and by more than two standard errors.

**What follows.** Cause 1 is named when RC-1 and RC-2 hold, and is withdrawn when both fail. Cause 2 is named when RC-5
holds. A null by shell becomes no default here: that is a decision of its own, on the numbers of RC-3 and RC-4.
