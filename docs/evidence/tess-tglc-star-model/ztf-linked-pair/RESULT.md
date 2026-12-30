# No source on the orbits that could join the linked pair

The forward peaks (827, 446) of sector 19 CCD 4 and (714, 978) of sector 45 link by an orbit without a catalogued body
([sector 45](../sector-45/RESULT.md)). 120 retained ZTF images of the first place, from 49 nights, stacked along the
orbits that could join the two show no source. A body bright enough to give the two peaks would have shown. The record
is [PREDICTIONS-ztf-linked-pair-wide.md](../PREDICTIONS-ztf-linked-pair-wide.md), committed before any of its numbers;
the tables were committed before the target was opened. The numbers are in [reading.txt](reading.txt).

| | Prediction | Result | |
|---|---|---|---|
| W-1 | the largest of 164 null cells between 6.2 and 7.3 | 6.70, median 5.25 | holds |
| W-2 | at least 58 of 64 bodies pass at r 20.6, 21.4 and 21.8 | 64, 64 and 64 | holds |
| W-2 | at least 50 of 64 pass at r 22.2 | 63 | holds |
| W-3 | the target does not pass | S 5.75, as high as 0.103 of the null | holds |
| W-4 | 2007 XV50 passes on the orbits that join its peaks | S 27.81 at 45.97 au, JPL 45.94; largest null 7.14 | holds |

## What it says

- **The pair is not one body of steady brightness at r 21.8 or brighter.** 64 of 64 such bodies pass, which puts the
  share that would be missed under 5 percent at 95 percent confidence, and 63 of 64 pass at r 22.2. 2003 UP292, with
  the same score on the same CCD, is at r 21.4 to 21.7 for an assumed V - r of 0.2 to 0.5.
- **The planted bodies are ones that could have given the peaks.** Their places and motions carry the errors of faint
  bodies planted in the two sectors, and no limit is set on their chi-square, so an orbit outside the search counts as
  lost. Bodies with g - r of 1.1 pass as often as those with 0.65: 127 against 128 of 128.
- **It leaves open** a body fainter than r 22.2 that noise lifted in both sectors, and one much fainter on the nights
  of the images than in the TESS sectors.

W-3 was no strong test, since the widest search of the place had its largest S at 6.374. The planted bodies carry the
result.

## Why there are two runs

The [first run](RESULT-narrow.md) searched only orbits under the limit of the linker, a chi-square of 4, and planted
its bodies on the same orbits. The best orbit of the pair stands at 2.14, and the true one lies above that by the
errors of the motions, beyond 4 in 39 percent of cases. An outside reader found this. The orbits go to a chi-square of
9 here, 4,435 tracks from 53.6 to 58.4 au, and the bar rises from 6.46 to 6.70.

## Limits

- The control runs on the maps of the earlier stack of 2007 XV50, made from whole quadrants and not from the cutouts
  of this place. Its null cells may hold light of the body itself, which can only raise their largest.
- The filter weighs the g images for g - r of 0.65. The redder bodies measure what that costs up to 1.1 and nothing
  beyond.
- The record counts 4,395 tracks and the search used 4,435. The count depends on the time given to each night, which
  the search weights by its images and the geometry alone does not.
