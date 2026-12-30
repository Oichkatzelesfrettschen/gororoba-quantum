# Result: point-source shape test of stage 3 peaks

The test follows [PREDICTIONS-blind-s19-shape-test.md](PREDICTIONS-blind-s19-shape-test.md), committed (ad0a18599)
before any stamp. [blind_s19_shape.py](blind_s19_shape.py) wrote [blind-s19-shape/stamps.tsv](blind-s19-shape/stamps.tsv)
and [summary.txt](blind-s19-shape/summary.txt); a second run reproduces both byte for byte (4 workers, 227 s, 2.55 GB
per worker). The fit is `scipy.optimize.least_squares` (trf), centre bounded to 1 px, sigma to 0.1 to 6 px, the best
of three starting widths.

| Group | Tracks | Median sigma (px) | Central 90 percent (px) |
|---|---|---|---|
| injections, peak score 5.5 to 9.0 | 74 | 0.538 | 0.205 to 0.692 |
| nulls, reversed per-core maxima | 64 | 0.705 | 0.274 to 1.661 |
| noiseless ePSF of the injection tiles | 74 | 0.690 | |
| candidate, raw (117, 1901) | 1 | 0.625 | |

## Verdicts

- SH-1 fails narrowly: with the null group as positives the area under the ROC curve is 0.7745, above the 0.75 bar by
  0.025, against a standard error of about 0.04. The record did not fix the orientation; the probe prints
  P(injection sigma > null sigma) = 0.2255, the same separation. The power comes from a wide null tail: 33 of 64 nulls
  (52 percent) lie above the injections' upper bound of 0.692 px, against 8 of 74 injections outside their own interval.
  The null tail therefore holds structure broader than a point source, which a white-noise peak would not show.
- SH-2 holds: the injections' median sigma lies 0.152 px below the noiseless ePSF's 0.690 px, inside 0.25 px.
- Candidate: point-like by the record's rule, since 0.625 px lies inside the injection interval. The verdict is weak
  evidence: 47 percent of nulls also lie inside that interval, so the likelihood ratio of point source to null is
  about 0.89 / 0.47 = 1.9; within 0.1 px of the candidate's sigma the ratio is 0.51 / 0.36 = 1.4.

## Open

- The injections fit narrower than the noiseless ePSF (0.538 against 0.690 px). Hypotheses: the free width and
  background bias sigma low at a score near 7, or the 30 temporal modes subtract part of a point source's wings. A fit
  of the same injections at 2 times their flux separates the first from the second.
- A shape cut at sigma above 0.69 px would reject about half the null tail at a cost of about 10 percent of point
  sources; the fresh-CCD comparison can carry it as a vetting step, with its own prediction record.
