# Detection efficiency of the sector 19 search by magnitude

[Prediction](PREDICTION-efficiency.md), [table](efficiency.tsv), `python efficiency.py --check`.

| Field | Found of 256 | Half recovery, TESS band | Half recovery, V | Error | Width w | Error | Deviance, 14 d.o.f. |
|---|---:|---:|---:|---:|---:|---:|---:|
| Camera 1 CCD 3 | 158 | 21.04 | 21.76 | 0.02 | 0.146 | 0.020 | 18.4 |
| Camera 1 CCD 4 | 63 | 20.71 | 21.44 | 0.04 | 0.173 | 0.032 | 12.8 |
| Camera 3 CCD 2 | 231 | 21.31 | 22.04 | 0.05 | 0.123 | 0.027 | 12.4 |

The share found is 1 / (1 + exp((m - m50) / w)), at 15 by 15 pixels and the threshold that a CCD without a source
passes half the time. The band magnitude takes 20.44 for 1 e/s; the V scale takes 21.271 for 0.91 e/s, the brightness of 2010 WD81,
and holds for its color. The errors are those of the counts alone, without the error of either zero point.

- EF-1 holds: the widths are 0.12 to 0.17 magnitude.
- EF-2 is refuted: the deviance of the 16 cells stays under 29.1 on all three CCDs, so the counts agree with magnitude
  alone. With 16 injections a cell this test sees only large departures: the biggest is 6.7 fewer found than fitted, of 64,
  at 33 au on CCD 4.
- EF-3 holds: CCD 4 reaches half recovery 0.33 magnitude brighter than CCD 3.

On camera 3 CCD 2 the half-recovery magnitude lies fainter than every injected source, so it is read from the slope of
the fit beyond the data. The injections move by parallax alone; bodies with their own motion are not covered.
