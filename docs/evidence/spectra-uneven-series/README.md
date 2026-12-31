# Uneven time series in the layered analyzer

`gororoba_quantum/spectra/series.py` fits a trend, a smooth red spectrum and white noise to an uneven series and scans the rest for a sinusoid. [PREDICTIONS.md](PREDICTIONS.md) fixed nine
controls in `5db1fdbd4`. On ten segments of the SORCE daily solar irradiance eight hold; **U1, the agreement of two instruments, fails**, so by its own rule the adapter does not count as working yet.

Record: [controls.json](controls.json), written by [series_controls.py](series_controls.py). The record is the second reading: the first paired the days of the two instruments by the whole part of the Julian time, which changes at
noon, and gave 62 percent for U1; the ten segments are equal in both. An earlier run ended before the share of a sinusoid was corrected in `08bffa0fe` and was not read.

| Id | Threshold | Found | Holds |
|---|---|---|---|
| U1 | difference of the instruments at most 10 percent of the scatter of SORCE; same highest peak | 55 percent; the peaks agree (6.68 days in both) | **no** |
| U2 | at most 3 percent false alarms | 0.4 to 2.2 percent | yes |
| U3 | at most 10 of 200 with the noise fitted anew | 2 | yes |
| U4 | at most 2 of 10 segments pass as published | 2 | yes, at the limit |
| U5 | a moved trend returns; statistic moves by at most 1 | below 0.0001 in both | yes |
| U6 | at least 9 of 10 sinusoids found | 10 | yes |
| U7 | median amplitude ratio 0.85 to 1.15 | 0.938, from 0.76 to 1.08 | yes |
| U8 | a wave of four times the span changes the statistic by at most 1 | 0.01 | yes |
| U9 | white noise alone passes at least half of the red draws | 99.6 to 100 percent | yes |

## Why U1 fails

Exploratory; figures in [overlap-follow-up.json](overlap-follow-up.json), written by [overlap_follow_up.py](overlap_follow_up.py). SORCE and TSIS-1 overlap at the quiet end of the solar cycle, where the irradiance scatters by only 0.057 W/m^2 about its trend. The instruments differ by 0.031 W/m^2, or 23 parts per million of the
total, on 644 common days. Pairs taken within 0.05 day of each other still give 50 percent, and the degree of the trend changes little (55 to 57 percent, from a mean alone to degree 3). The
difference is twice as large before May 2018 (0.054 against 0.025 W/m^2), early in the life of TSIS-1; without those 83 days it is still 47 percent of the scatter. The threshold asked for more than these two records hold in this period.

## What the controls do not show

- **The fitted noise takes part of a signal.** The planted sinusoid has an expected statistic of 60 and reads 23 to 43, because the red spectrum is fitted after the planting and rises near it; in the first segment a reader found 60 with the noise held and 31 with it fitted anew. The search loses strength, and does not
  gain false alarms.
- **Two segments pass as published**, at 6.7 and 9.0 days with 20.4 and 21.3 against 19.2 and 19.8. At 1 percent each, two or more passes in ten have a chance of
  0.4 percent under the fitted noise, so the count rule of U4 holds and the smooth spectrum still misses real power. The periods lie near a quarter and a third of the solar rotation, where active regions leave
  power (`hypothesis:`; check: add the rotation and its harmonics as a narrow component and count again). No period is claimed.
- **U5 and U8 can hardly fail**: U5 uses one linear solver twice, and U8 plants a wave that the trend alone absorbs.
- U3 and U6 compare with the threshold of the unplanted segment. A reader drew it anew for the three closest cases of U6, and all stay found.
- **U2, U3 and U9 draw from the fitted model**, so they check the algebra and the refit and not whether the model describes the Sun. Sunspot dips are not Gaussian, and no draw contains one.
- The red spectrum is a finite set of waves on twice the span with periods of 4 days and more; faster variation counts as white.
- The first record used seeds written as dates. A replication on a retained quantum draw ([record](controls-replication.json), announced in `06850d230`) repeats every verdict: false alarms at most 1.8 percent, 2 of 200 with the noise fitted anew, 1 pass as
  published, 10 of 10 found, median amplitude ratio 1.03. The segment that starts at Julian day 2457043 passes in both.

## Replay

```sh
"$PYTHON" docs/evidence/spectra-uneven-series/series_controls.py sorce_tsi_daily.csv tsis1_tsi_daily.csv --out controls.json
```

The record holds the sha256 of both files.
