# Prediction record: local null structure around the stage 3 sector 19 candidate

Written before the count. The candidate is the stage 3 forward peak of core 0,7 at raw column 117, row 1901, 33 au,
snr 7.078 ([blind-s19-ccd-stage3/admission.tsv](blind-s19-ccd-stage3/admission.tsv)). A static structure (a star-model
residual, an edge or corner glow, a column defect) raises the score of every trial through it, in the time-reversed
cube as in the forward one, while a moving body raises one forward track. The test asks whether the candidate's
neighbourhood holds more reversed-cube peaks than the rest of its core.

## Inputs

- [blind-s19-ccd-stage3/peaks-reverse.tsv.gz](blind-s19-ccd-stage3/peaks-reverse.tsv.gz) and
  [peaks-forward.tsv.gz](blind-s19-ccd-stage3/peaks-forward.tsv.gz), committed with the stage 3 results: up to 200
  peaks per core and statistic, statistic `snr`, positions in raw detector column and row.
- Core 0,7 spans raw columns 45 to 300 and rows 1793 to 2048. The disk of radius 64 px around (117, 1901) lies inside
  it; its area is pi 64^2 = 12,868 px^2 of the core's 65,536.

## Statistic

k = the number of reversed `snr` peaks of core 0,7 at or above 5.0 within 64 px of (117, 1901). With N such peaks in
the whole core, the expected count under a uniform density is lambda = N 12,868 / 65,536, and p = P(K >= k) for K
Poisson with mean lambda. The same count on the forward peaks, excluding the candidate itself, is reported beside it.

## Predictions

- VC-1: p >= 0.05 for the reversed peaks: no static structure around the candidate.
- Falsifier: p < 0.01 for the reversed peaks, which marks the neighbourhood as a null source; the candidate is then
  reported as a likely systematic, and its cross-sector test still runs, since a static structure does not move with
  the orbit family.
- Between 0.01 and 0.05 the result is reported as inconclusive.
- The forward count is descriptive: a forward excess with no reversed excess carries no verdict, since a real body
  and a cluster of noise peaks both raise forward peaks.
