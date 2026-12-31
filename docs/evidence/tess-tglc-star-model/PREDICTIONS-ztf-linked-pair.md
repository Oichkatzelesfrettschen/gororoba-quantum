# Prediction for a ZTF stack along the orbits of a linked pair

Recorded 2026-12-30T18:04Z, before any null cell, body or target of this search is computed. The pair is the forward
peak (827, 446) of sector 19 camera 1 CCD 4, score 6.13, with the forward peak (714, 978) of sector 45 camera 1 CCD 3,
score 5.84. It has no catalogued body, and chance makes about one such pair ([RESULT](sector-45/RESULT.md)).

## Question

The first peak is place ccd4-029 of the [ZTF stacks](ztf-second-stage-results.md), whose search allowed every bound
orbit through the sector 19 track with 5,929 rates each. Its largest S was 6.374, under the mean of its null cells.
The second peak narrows the orbit. Is there a source on an orbit that joins the two peaks, and how faint a one would
be seen?

## Method

- **Orbits.** Every orbit that [sector_link](../../../gororoba_quantum/tess/sector_link.py) allows with a chi-square
  under 4 at 1.05 arcsec a day, the limit by which the pair was linked. The second place may lie up to 48 arcsec from
  its peak against the first. They run from 54.5 to 57.3 au. 2,138 tracks stand for them, each orbit within 1.2 arcsec
  of one, a shift aside.
- **Images.** The 120 retained cutouts of ccd4-029 on 49 nights from 1782.0 to 1877.7. Nothing is downloaded.
- **Search.** [ztf_linked_pair.py](ztf_linked_pair.py) makes the nightly maps of the earlier search and scans the
  tracks with no further rate. The score of a cell is the largest S within 24 arcsec of its middle. 99.7 percent of
  the planted bodies that the sector 19 search found lie that near.
- **Null.** 164 cells of the same field on a grid of 48 arcsec, 60 arcsec or more from the target, searched with the
  same tracks. A cell counts when it holds half of the target's weight.
- **Rule.** The target passes when its share of the null, itself counted, is at most 0.01. With 164 cells it has to
  exceed all of them. A pass makes a follow-up target and no detection; the five tests of the stack's discovery
  standard would follow.
- **Depth.** 64 bodies at each of r 21.8, 22.2 and 22.6, on orbits drawn from those that join the pair (seed 27736),
  each in a null cell of its own. A body is recovered when the largest S within 3 arcsec of it exceeds every null
  cell.

## Predictions

- **L-1, the bar.** The largest null cell lies between 5.5 and 7.0. The earlier search needed about 9.0 at this place.
- **L-2, the depth.** At least 61 of the 64 bodies of r 21.8 pass, and between 22 and 58 of those of r 22.2.
- **L-3, the target.** It does not pass.

Against the pair as a body: L-3 holds and at least 61 of 64 pass at r 21.8. 2003 UP292, with the same score on the
same CCD, has r 21.4 to 21.7 for an assumed V - r of 0.2 to 0.5. If fewer pass, the stack weakens the pair and leaves
it open. A body that varies, or one fainter than the comparison that noise lifted in both sectors, stays possible in
either case.

## Known before this record

- The target's 6.374 of the wide search. That search holds these orbits to within its own tolerance, so the target
  cannot score much above it here. If the bar of L-1 comes out above 6.4, the target fails by that alone and only L-1
  and L-2 are tests.
- The tracks and their number, from geometry; no image was read for them.
- The control, run first: 2007 XV50, which links to itself, on the maps of its own earlier stack. Along the orbits
  that join its two peaks it scores 29.94 at (-7, 2) arcsec and 46.00 au, where the wide search gave 28.55 at (-8, 2)
  and JPL has 45.94 au. The largest of its 164 null cells is 7.22 and the median 5.86, with 3,816 tracks. The range of
  L-1 was set with these in view.
