# Prediction record: forward against time-reversed maxima in the CCD searches

Written before any per-core value below is read. In the sector 59 cutout of the candidate's orbit family, the forward
score exceeds the time-reversed score at all 50 ranks of the two peak lists, by a median of 0.137
([blind-s19-candidate-cross-sector-results.md](blind-s19-candidate-cross-sector-results.md)), close to the margin of the
four sector 59 peaks above the reversed threshold. Stage 3 admits a candidate whose normalized score clears R3, the
largest reversed score over the CCD, by 0.065 ([blind-s19-ccd-stage3-results.md](blind-s19-ccd-stage3-results.md)). If
time reversal sits low against the forward pass in general, that margin lies inside the bias.

## Test

- Inputs: stage 3 of sector 19 camera 1 CCD 4,
  [peaks-forward.tsv.gz](blind-s19-ccd-stage3/peaks-forward.tsv.gz) and
  [peaks-reverse.tsv.gz](blind-s19-ccd-stage3/peaks-reverse.tsv.gz), statistic `snr`; and the V2k30 reverse and
  forward passes of CCD 3 (`search3-forward` and `search3-reverse` core files of `blind_search_ccd.py search3 --ccd 3`).
- Statistic: in each of the 64 cores, d = (largest forward `snr`) - (largest reversed `snr`). The cores are disjoint,
  and under an exchangeable null each sign is a fair coin, so the count of positive d is Binomial(64, 1/2), whose
  two-sided 95 percent band is 24 to 40.
- Diagnostic of the mechanism: the distinct trial counts and searched pixels of the forward and reversed passes over
  the sector 59 cutout, since mirrored-time tracks round into a different set of shift patterns.

## Predictions

- A-1 (CCD 4): the count of positive d lies in 24 to 40 and the median d lies within 0.1 of zero.
- A-2 (CCD 3, V2k30): the same.
- Against: a count above 40 with a median d of at least 0.1 on either CCD means the reversed maxima sit low against the
  forward ones there, so a threshold from time reversal admits noise; on CCD 4 the candidate's margin of 0.065 then
  carries no weight, and its standing rests on the shape and family tests alone.
- A count below 24 with a median d at or below -0.1 means the reversed maxima sit high, which makes the thresholds
  conservative.
