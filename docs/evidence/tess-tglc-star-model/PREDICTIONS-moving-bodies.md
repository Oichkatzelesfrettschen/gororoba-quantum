# Prediction for bodies between pixels and on the move

Recorded 2026-12-30T21:35Z, before any body of this layout is planted. Everything in the two records it follows is
known.

## What did not hold up

An outside reader checked [PREDICTIONS-faint-motion.md](PREDICTIONS-faint-motion.md) and
[PREDICTIONS-score-surface.md](PREDICTIONS-score-surface.md) against their tables.

- **The planted bodies were easy ones.** They stood on the centers of pixels and had no motion of their own. 2003
  UP292 lies near the corner of a pixel in both sectors and moves as bodies do.
- **U-3 failed by a fault of the reading.** The surfaces reached 6 arcsec a day. One body was off by 6.001, was read
  as score 0, and gave 128 of the 144 sums above the loss of the linked pair. Its loss is not known from that surface,
  so the share is between 0.0014 and 0.0124.
- **U-2 held by an unfair comparison.** The orbit of 2003 UP292 was fitted, which lowers its loss, and the planted
  bodies were read at their true motions. At its own true motion it loses 12.6, which 0.04 of the sums reach.

## Method

[faint_motion.py](faint_motion.py) plants 512 bodies in each sector at the brightnesses, distances and rows of the
first layout. Their places are spread evenly over the pixel and their motions are eastward at 0.8 to 1.1 of the speed
of a circular orbit. The search, the matching and the linker's formula of the motion do not change. For bodies found
at 5.5 to 6.5 in sector 19 and 5.0 to 6.5 in sector 45 the score surface is kept out to 12 arcsec a day.

Every body of one sector with every one of the other makes a planted pair. Its loss is the least over the orbits of a
real pair, each shifted so that the true orbit has the true motions of the planted ones. So a planted pair has the two
free numbers that a real one has. 2003 UP292 is judged on the orbits through its own places and the linked pair on
those through its places.

## Predictions

- **M-1.** Of the bodies found at 5.5 to 6.5 in both sectors, under 0.05 are off by 2.8 arcsec a day or more in a
  component. At or over it, a miss like that of 2003 UP292 is an ordinary one and the scatter of the linker is too
  small for faint bodies.
- **M-2.** At least 0.05 of the planted pairs lose as much as 2003 UP292, 6.44. Then its two peaks are what noise
  makes of a faint body, and the linker loses it by keeping one motion a peak. Under 0.05 its miss stays unexplained.
- **M-3.** At most 0.01 of the planted pairs lose as much as the linked pair, 17.32. Then the pair is struck as one
  body by the TESS images alone.
