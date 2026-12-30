# Detection efficiency of the sector 19 search by magnitude

[Prediction](PREDICTION-efficiency.md), [table](efficiency.tsv), `python efficiency.py --check`.

| Field | Found of 256 | Half recovery, TESS band | Error | Width w | Error | Deviance, 14 d.o.f. |
|---|---:|---:|---:|---:|---:|---:|
| Camera 1 CCD 3 | 158 | 21.04 | 0.02 | 0.146 | 0.020 | 18.4 |
| Camera 1 CCD 4 | 63 | 20.71 | 0.04 | 0.173 | 0.032 | 12.8 |
| Camera 3 CCD 2 | 231 | 21.31 | 0.05 | 0.123 | 0.027 | 12.4 |

The share found is 1 / (1 + exp((m - m50) / w)), at 15 by 15 pixels and the threshold that a CCD without a source
passes half the time. The magnitude is that of the injected flux, with 20.44 for 1 e/s.

- EF-1 holds: the widths are 0.12 to 0.17 magnitude. The bounds were wide, and the counts of CCD 3 known before the
  record already gave a width near 0.15.
- EF-2 is refuted: the deviance of the 16 cells stays under 29.1 on all three CCDs, so the counts agree with magnitude
  alone. With 16 injections a cell this test has little power: the largest cell residual is 3.3 of 16, and the four
  cells at 33 au on CCD 4 together hold 6.75 fewer than fitted, of 64. The counts do not show that distance has no effect.
- EF-3 holds: CCD 4 reaches half recovery 0.33 magnitude brighter than CCD 3. The recovered share of CCD 4 was known.

Limits:

- The errors are those of the counts alone. The catalogued asteroids of CCD 4 return 0.76 of their expected flux
  ([asteroid calibration](../asteroid-calibration/RESULT.md)), so a real body of a given magnitude is found less
  readily than an injected one, by up to 0.3 magnitude if that whole factor applies.
- Eight of the 64 injections at 33 au sit in column 85, where the read lacks a segment of the sector
  ([places](tables/completeness-places.tsv)). None of them is found on CCDs 3 and 4, which is part of the shortfall there.
- On camera 3 CCD 2 the half-recovery magnitude lies fainter than every injected source, and on CCD 4 0.01 magnitude
  brighter than the brightest, so both are read from the slope of the fit at or beyond the edge of the data.
- The injections move by parallax alone; bodies with their own motion are not covered.
