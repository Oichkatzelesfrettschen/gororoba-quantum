# Rehearsal of the sector 20 forced read on sector 19 pixels

Exploratory. These tables are the forced read of
[the sector 20 prediction record](../../PREDICTIONS-blind-s19-cam3-ccd2-cross-sector.md) run on six stand-ins cut
from the sector 19 cutout of camera 3 CCD 2, five away from the peak's rows and one on them, before any sector 20
pixel was requested.
They set the record's power prediction and test nothing about the peak.

| Directory | Stand-in |
|---|---|
| `anchor-row5`, `anchor-row85` | rows 5 to 81 and 85 to 161 of the cutout, the family's sector 19 tracks of a 7 x 3 x 3 x 2 grid (126 members) |
| `sector20-row5`, `sector20-row85` | the same windows, tess-point tracks of a 9 x 5 x 5 x 3 grid (675 members) over sector 20 laid on the sector 19 bins |
| `sector20-dense-row85` | rows 85 to 161, those tracks of a 25 x 7 x 7 x 7 grid (8,575 members) |
| `anchor-row135` | rows 135 to 211, centered on the peak's own row 173: the place the peak was selected on, read without injections of flux |

Each directory holds `standin.json` (the window and the bundle's largest spread in one bin), `injections1-0.tsv`
(16 displaced places without injection, forward rank p and reversed rank p_reverse), `injections1-0.26.tsv`,
`injections1-0.4.tsv` and `injections1-0.5.tsv` (one injected track each, recovered at p at or below 0.01),
`forced.tsv` (the family's own place, forward and reversed, with the exclusion and the count of trials),
`forced-places.tsv` (the bundle's score at every offset up to 24 px), `forced-members.txt` (members with a track
on every bin, of all members) and `forced-outcome.txt`.

## Commands

ROOT holds the sector 19 cutout `19-3-2` of `blind_s19_cross_data.py fetch` and the JPL Horizons table that its
`extent` command caches; BINNED is the binned sector 19 directory of that tool. The card commands run behind the
shared lock.

```
blind_s19_cross_standin.py anchor ROOT BINNED OUT/anchor-row5 5 --candidate=cam3-ccd2-0,7
blind_s19_cross_standin.py anchor ROOT BINNED OUT/anchor-row85 85 --candidate=cam3-ccd2-0,7
blind_s19_cross_standin.py sector ROOT BINNED OUT/sector20-row5 5 20 1842.5035 1868.8299 --candidate=cam3-ccd2-0,7
blind_s19_cross_standin.py sector ROOT BINNED OUT/sector20-row85 85 20 1842.5035 1868.8299 --candidate=cam3-ccd2-0,7
blind_s19_cross_standin.py sector ROOT BINNED OUT/sector20-dense-row85 85 20 1842.5035 1868.8299 --candidate=cam3-ccd2-0,7 --grid=25,7,7,7
blind_s19_cross_standin.py anchor ROOT BINNED OUT/anchor-row135 135 --candidate=cam3-ccd2-0,7
blind_s19_cross_search.py inject1 OUT/NAME 0 16
blind_s19_cross_search.py inject1 OUT/NAME 0.26 16
blind_s19_cross_search.py inject1 OUT/NAME 0.4 16
blind_s19_cross_search.py inject1 OUT/NAME 0.5 16
blind_s19_cross_search.py forced OUT/NAME
```

## Result

| Stand-in | Exclusion px, places, trials | p forward, reversed | Recovered of 16 at 0, 0.26, 0.40, 0.50 e/s | Uninjected places at p_reverse at or below 0.01 |
|---|---|---|---|---|
| `anchor-row5` | 9, 2,040, 113 | 0.642, 0.463 | 0, 8, 15, 16 | 0 |
| `anchor-row85` | 9, 2,040, 113 | 0.193, 0.580 | 1, 10, 16, 16 | 0 |
| `sector20-row5` | 17, 1,176, 664 | 0.867, 0.367 | 0, 5, 10, 16 | 0 |
| `sector20-row85` | 17, 1,176, 664 | 0.588, 0.810 | 0, 1, 8, 12 | 0 |
| `sector20-dense-row85` | 17, 1,176, 6,836 | 0.563, 0.858 | 0, 5, 10, 13 | 0 |
| `anchor-row135` | 9, 2,040, 113 | 0.002, 0.178 | 0, not injected | 0 |

Median score of the places in `forced-places.tsv` by Chebyshev distance from the family's place, forward and
reversed:

| Stand-in | 0 to 5 px (121 places) | 6 to 15 px (840) | 16 to 24 px (1,440) |
|---|---|---|---|
| `anchor-row5` | 1.98, 2.05 | 1.88, 1.83 | 1.96, 1.96 |
| `anchor-row85` | 2.22, 2.02 | 1.96, 1.86 | 2.00, 1.83 |
| `sector20-row5` | 2.45, 2.67 | 2.53, 2.49 | 2.53, 2.55 |
| `sector20-row85` | 2.33, 2.38 | 2.43, 2.42 | 2.47, 2.47 |
| `sector20-dense-row85` | 2.44, 2.52 | 2.53, 2.50 | 2.58, 2.57 |
| `anchor-row135` | 1.66, 1.77 | 1.73, 1.60 | 1.59, 1.68 |

The windows share their columns and the families share their pixels, so the five stand-ins away from the peak are
two regions of one CCD read with three bundles, and their rates are correlated. `anchor-row135` holds the pixels
the peak was selected on: its forward rank of 0.002 calibrates the detector and tests nothing.
