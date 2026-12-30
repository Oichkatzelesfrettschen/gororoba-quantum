# Reading a second sector: a depth check before the whole CCD

Recorded 2026-12-29T17:15Z, before any image of sector 45 is read. The tool is
[second_sector_ccd.py](second_sector_ccd.py).

## Question

The linker of [sector-linking](sector-linking/RESULT.md) was tested on planted errors. A test on two real lists needs a
second CCD on which the search finds the same bodies again. Is sector 45 camera 1 CCD 3 deep enough for that?

## Why this CCD

Four catalogued bodies stand above the threshold of the sector 19 search: 84922 (2003 VS2), (2010 WD81), 19521 Chaos and
470443 (2007 XV50). By the TESS pointing model and JPL Horizons no later CCD holds all four. Three CCDs hold three:
sector 45 camera 1 CCD 3 and sector 44 camera 2 CCD 2, each with VS2, Chaos and XV50, and sector 59 camera 1 CCD 4,
with VS2, WD81 and XV50. Their images take 123, 117 and 396 GB. Sector 59 camera 1 CCD 3, which covers most of the
sector 19 field, holds none. (These places were computed apart, and no command here retains them.)

## Method

Every accepted image of the CCD is read by byte range for a band of 140 rows about a body, and averaged into three-hour
bins as `tess.ffi_field.bin_frames` does. In sector 45 the bodies move along the rows of the detector, about 90 of them,
where in sector 19 they moved along the columns. Three tiles of 140 pixels across the motion get the star model of the
search, and the V4 background, filter, clipped scores and empirical null of the search follow. A forced score is the
largest of the 3 by 3 pixels about the catalog place, summed on the catalog path.

- 24 null paths from the lattice of the search. Their seed is 17310, index 4 of
  `docs/evidence/anu_qrng/draw-2026-12-28T194132Z.json`.
- Controls: the same score on the path run backward, and at every third pixel more than 10 pixels away.

**Order.** VS2 and Chaos come first, 8.3 GB. When both stand above 7.2 the CCD is read. When neither does, the read stops.
When one does, XV50 decides, 4.1 GB more. The bands are part of the CCD, so none is read twice.

The bar of 7.2 is the threshold of the sector 19 search, 7.17 on CCD 3 and 7.27 on CCD 4. That of sector 45 is unknown
until a reversed search of the whole CCD.

## What was seen first

- The scorer on the retained images of sector 19, cut to a band of the same shape, gives 13.03, 9.71 and 8.59 for VS2,
  Chaos and XV50. The whole cores gave 12.66, 9.87 and 8.27. The backward paths give -0.57, 1.40 and 1.43.
- The bodies are 0.06 to 0.07 mag fainter in sector 45, by JPL Horizons.
- Planted bodies in sector 59 scored 0.39 of those in sector 19 under V4
  ([known-body gate](known-body-gate/RESULT.md)). No depth of sector 45 is on record here.

## Predictions

| Id | Statement | Refuted by |
|---|---|---|
| DS-1 | VS2 and Chaos both score above 7.2 | either at 7.2 or less |
| DS-2 | Each scores 0.4 to 1.1 of its 13.03 or 9.71 in sector 19 | a ratio outside that range |
| DS-3 | Every backward path scores under 4 | a backward score of 4 or more, which also voids the scores of that band |

## Limits

- The bodies are bright, V 19.7 to 21.4. The check says nothing about faint ones.
- A forced score spends one trial. A blind search has to find the same peak among all of its trials.
- The engine takes its margins for motion along columns. The search of the whole CCD needs them turned first.
