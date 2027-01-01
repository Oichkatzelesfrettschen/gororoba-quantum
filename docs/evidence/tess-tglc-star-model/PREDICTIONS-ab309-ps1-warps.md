# Predictions: (2015 AB309) in Pan-STARRS exposures of 2009 to 2015

Written 2027-01-01T17:00:40Z, before any pixel at a place of the body was fetched. Seen before: the lists of exposures, and one exposure of
the same sky cells, opened for its header alone. Code: [ab309_ps1_warps.py](ab309_ps1_warps.py).

## Question

A ZTF stack of 2018 and 2019 shows a source of r 22.27 on one family of orbits of the lost body (2015 AB309)
([result](ab309-ztf-region-results.md)). Its published places cover January 2015 to February 2016 and do not separate that
family from the catalogued orbit. Carried back, the two part: they lie 83 arcsec apart in August 2010, 57 in November 2011, 30 in January
2013 and under 5 from late 2014. Exposures before 2014 therefore ask whether the ZTF source and the published body are one.

## Data

Public single exposures (warps) of the PS1 3pi survey, data release 2, filters g, r and i, no login. The orbit that ZTF scores highest meets 77
exposures on 26 nights, 57 of them before 2014 (MJD under 56,700, "early") and 20 after ("late"). None falls on a night of the published
places. Each exposure loses the median of two to four exposures of the same sky cell from other nights, at least 30 days away. 161 files in all; the fetch
stops at 8 GB.

## Statistic

S is the sum of matched-filter numerators over the root of the summed weights, over the exposures of an era, and a cell's value is the
largest S over the family: the 3,516 orbits whose ZTF tracks stay within 3 arcsec of the best one. g - r is 0.42, as the ZTF stack measured
it, and r - i 0.20, assumed. An exposure whose own map of S spreads wider than 1 loses that factor.

- **Null.** The same family moved by multiples of 30 arcsec east and north, up to 180, without the 3 by 3 block about the home cell: 160 cells.
- **Power.** 80 planted bodies at each of r 22.27, 22.8 and 23.3, one in every second control cell, each on an orbit of the family that the search then leaves out.
- **Order.** Nulls and planted bodies are written and committed with the home cell withheld; it is opened once.

## Predictions

| Id | Prediction | What counts against it |
|---|---|---|
| PW-1 (power) | at least 72 of 80 planted bodies of r 22.27 exceed the largest early control cell | fewer: the early read then decides nothing |
| PW-2 (the body, early) | the home cell reads S of 8 to 20, above every control cell, with both halves in time at 2.5 or more | at or below the largest control cell while PW-1 holds: the ZTF source is then not the published body, and the identification is withdrawn |
| PW-3 (the catalogued orbit, early) | S under 4 on its one track | a higher value |
| PW-4 (late) | the home cell exceeds every late control cell, since both orbits meet there | at or below it |
| PW-5 (brightness, early) | r 22.27 within 0.4 | outside |

A hit would not test the TESS peak of sector 19 on its own: the ZTF family was conditioned on that peak.

## Amendment, 2027-01-01T17:29:24Z

Written after the control cells of the first run and before any planted body or home cell was read. Four early exposures gave no number, since
their references hold one pixel or none at the place, and they turned every early control cell into none. An exposure without a
pixel that two references cover is now left out, as the rule of two references asks. The late control cells were seen (largest 4.974).
The counts of exposures and nights above were miscounted in the first text (56, 21 and 34) and are corrected; the plan table is unchanged.

## Further test, 2027-01-01T18:33:41Z

Written after the home cell was read (9.95 against 5.08) and after a reader asked whether one night or one blemish carries it; before any of the numbers below exists. Early
set, same exposures, stage `nights`.

| Id | Prediction | What counts against the identification |
|---|---|---|
| PW-6 | with any one night left out, the home cell stays above the largest of the 160 control cells, both read without that night | one night without which it does not |
| PW-7 | eight nights and the other eight, split by date, each read 2.5 or more on the picked orbit | a half below 2.5 |
| PW-8 | the stacked flux about the picked orbit peaks within 0.5 arcsec of it, and its width is 0.8 to 1.25 times that of the stars' Gaussian passed twice | a wider, narrower or displaced peak |

### 2027-01-01T19:06:50Z, after a second reader

| Id | Prediction | What counts against the identification |
|---|---|---|
| PW-9 | 160 mixed cells, in which each night takes the offset of another control cell, stay under the home cell, the largest at 6.5 or less | a mixed cell at or above the home cell |
