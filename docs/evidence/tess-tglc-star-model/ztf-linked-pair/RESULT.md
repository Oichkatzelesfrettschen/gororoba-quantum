# No source on the orbits that could join the linked pair

The forward peaks (827, 446) of sector 19 CCD 4 and (714, 978) of sector 45 link by an orbit without a catalogued body
([sector 45](../sector-45/RESULT.md)). 120 retained ZTF images of the first place, from 49 nights, stacked along the
orbits that could join the two show no source. Planted bodies that could have given the two peaks show in 62 of 64
cases at r 21.8 and in 59 at r 22.2. The record is
[PREDICTIONS-ztf-linked-pair-wide.md](../PREDICTIONS-ztf-linked-pair-wide.md), committed before any of its numbers;
the null and the first bodies were committed before the target was opened, and the second bodies were drawn after it.
The numbers are in [reading.txt](reading.txt).

| | Prediction | Result | |
|---|---|---|---|
| W-1 | the largest of 164 null cells between 6.2 and 7.3 | 6.70, median 5.25 | holds |
| W-2, first draw | at least 58 of 64 bodies pass at r 20.6, 21.4 and 21.8, and 50 at r 22.2 | 64, 64, 64 and 63 | holds |
| W-5, second draw | the same with the scatter of the linker | 64, 64, 62 and 59 | holds |
| W-3 | the target does not pass | S 5.75, as high as 0.103 of the null | holds |
| W-4 | 2007 XV50 passes on the orbits that join its peaks | S 27.81 at 45.97 au, JPL 45.94; largest null 7.14 | holds |

## What it says

- **The pair is unlikely to be one body of steady brightness at r 21.8 or brighter.** 62 of 64 such bodies pass, so up
  to 1 in 10 could be missed, at 95 percent confidence. 59 of 64 pass at r 22.2. 2003 UP292, with the same score on
  the same CCD, is at r 21.4 to 21.7 for an assumed V - r of 0.2 to 0.5.
- **What is lost is lost by place and by color.** The bodies are drawn with the scatter of the linker in each motion
  and no limit on their chi-square: 3 of the 256 lie beyond the 9 of the search. Four stand more than 24 arcsec from
  the first peak, where the target is not looked for. Three of these are lost, both that fail at r 21.8 and one at r
  22.2, and the fourth shows inside the disc. The other four that fail at r 22.2 score 5.0 to 6.7 and are all of the
  redder kind.
- **A redder color costs little:** 27 of 32 bodies with g - r of 1.1 pass at r 22.2, against 32 of 32 with 0.65.
- **It leaves open** a body fainter than r 22.2 that noise lifted in both sectors, and one much fainter on the nights
  of the images than in the TESS sectors.

W-3 was no strong test, since the widest search of the place had its largest S at 6.374. The planted bodies carry the
result.

## Why there are two runs

The [first run](RESULT-narrow.md) searched only orbits under the limit of the linker, a chi-square of 4, and planted
its bodies on the same orbits. The best orbit of the pair stands at 2.14, and the true one lies above that by the
errors of the motions, beyond 4 in 0.23 of cases and beyond 9 in 0.01 (the 39 percent of the record was a rougher
estimate). An outside reader found this. The orbits go to a chi-square of 9 here, 4,435 tracks from 53.6 to 58.4 au,
and the bar rises from 6.46 to 6.70. The bodies were drawn twice on the same null, since the [first
draw](first-draw.tsv) had too small errors and counted 4 of 256 bodies found where the target is not looked for.

## Limits

- The control runs on the maps of the earlier stack of 2007 XV50, made from whole quadrants and not from the cutouts
  of this place. Its null cells may hold light of the body itself, which can only raise their largest.
- Planted bodies and searched tracks come from the same two-body orbits and the same view from Palomar, so an error of
  these would not show in the count. The control bounds it: 2007 XV50 is a real body on real images over the same
  season, and it scores 27.8 where the first stack, over many more orbits, had 28.6.
- The errors of place are those of planted bodies at rest, with a part of a pixel added. Of the moving bodies 0 of 137
  in sector 19 and 3 of 107 in sector 45 stand more than 24 arcsec off, against 4 of 256 here.
- The filter weighs the g images for g - r of 0.65. The redder bodies measure what that costs up to 1.1 and nothing
  beyond.
- More tracks cost some signal: 2007 XV50 falls from 29.9 to 27.8, since a kept track may lie up to 1.2 arcsec a shift
  aside from the best one. The planted bodies bear the same cost.
- The record counts 4,395 tracks and the search used 4,435. The count depends on the time given to each night, which
  the search weights by its images and the geometry alone does not.
