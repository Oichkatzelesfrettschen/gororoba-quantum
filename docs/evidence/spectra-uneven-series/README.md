# Uneven time series in the layered analyzer

`gororoba_quantum/spectra/series.py` fits a trend, a smooth red spectrum and white noise to an uneven series and scans the rest for a sinusoid. [PREDICTIONS.md](PREDICTIONS.md) fixed nine
controls in `5db1fdbd4`. On ten segments of the SORCE daily solar irradiance eight hold; **U1, the agreement of two instruments, fails**, so by its own rule the adapter does not count as working yet.

Record: [controls.json](controls.json), written by [series_controls.py](series_controls.py). A first run ended before the share of a sinusoid was corrected in `08bffa0fe` and was not read.

| Id | Threshold | Found | Holds |
|---|---|---|---|
| U1 | difference of the instruments at most 10 percent of the scatter of SORCE; same highest peak | 62 percent; the peaks agree (6.68 days in both) | **no** |
| U2 | at most 3 percent false alarms | 0.4 to 2.2 percent | yes |
| U3 | at most 10 of 200 with the noise fitted anew | 2 | yes |
| U4 | at most 2 of 10 segments pass as published | 2 | yes, at the limit |
| U5 | a moved trend returns; statistic moves by at most 1 | below 0.0001 in both | yes |
| U6 | at least 9 of 10 sinusoids found | 10 | yes |
| U7 | median amplitude ratio 0.85 to 1.15 | 0.938, from 0.76 to 1.08 | yes |
| U8 | a wave of four times the span changes the statistic by at most 1 | 0.01 | yes |
| U9 | white noise alone passes at least half of the red draws | all | yes |

## Why U1 fails

Exploratory. SORCE and TSIS-1 overlap at the quiet end of the solar cycle, where the irradiance scatters by only 0.056 W/m^2 about its trend. The instruments differ by 0.034 W/m^2, or 25 parts per million of the
total. The script pairs days by mean time and finds 387; pairing by the nominal day finds 644 and gives 55 percent, and pairs taken within 0.05 day of each other give 50. The day pairing
therefore explains a small part. The threshold asked for more than these two records hold in this period.

## What the controls do not show

- **The fitted noise takes part of a signal.** The planted sinusoid has an expected statistic of 60 and reads 23 to 43, because the red spectrum is fitted after the planting and rises near it. The search loses strength, and does not
  gain false alarms.
- **Two segments pass as published**, at 6.7 and 9.0 days with 20.4 and 21.3 against 19.2 and 19.8. They are near the third and quarter of the solar rotation, where active regions leave power. No period is claimed.
- The false alarms are drawn from the fitted model. Sunspot dips are not Gaussian, and no draw contains one.
- The seeds are dated literals and not quantum draws, against the rule of this repository; they stay because the result is known.

## Replay

```sh
"$PYTHON" docs/evidence/spectra-uneven-series/series_controls.py sorce_tsi_daily.csv tsis1_tsi_daily.csv --out controls.json
```

The record holds the sha256 of both files.
