# ED138 historical control

The December 10, 2026 original write payloads reproduce the recorded
SHA-256 digests. The [initial forecast](PREDICTIONS-ed138-control.md)
matches `6d9425e6cab9468fb481877b5740c58b2ad226ff62c476a426733a3c05262851`.
The [sector 39 forecast](PREDICTIONS-ed138-s39.md) with Addenda A and B
matches `cb1043609460ef21256386c1654a3b868208ab7e7f45c311582c36095fff8352`.
The final sector 39 write occurs at 19:19:50 UTC. These hashes identify
forecast bytes. They do not authenticate pixel data or independently
establish acquisition times.

The [scores](pilot-scores.tsv) transcribe the retained pilot report,
tables "S12 ablation" and "Estimator". They are rounded historical
outputs. The later matched-background and paired scores use different
estimators. The historical control fails.

| Sector | Han et al. reference | Historical primary | Reverse | Held-out standard deviation |
|---|---:|---:|---:|---:|
| 12 | 9.9 | 12.15 frozen, 6.60 revised | -6.67, 17.41 | 5.92, 2.30 |
| 39 | 5.1 | 4.60 revised | -0.52 | 3.87 |
| 66 | 14.6 | Unmeasured | Unmeasured | Unmeasured |
| 93 | 20.0 | Unmeasured | Unmeasured | Unmeasured |
| 104 | 20.7 | Unmeasured | Unmeasured | Unmeasured |

The initial sector 12 P3 reversal alone rejects the pilot. Its Gaia
list stopped at 50,000 rows. The revised model counts of 346,657 and
253,974 satisfy the catalog gate. All five sector 12 variants fail P3.
Sector 39 fails F1 through held-out scatter despite passing reversal.
Addendum B supersedes the earlier decision. Both revised fields fail,
so the pipeline needs rework. The sector 39 forecast places its path 302 pixels from the NGC 6388 core,
against 1.96 pixels in sector 12. A direct core crossing alone cannot explain both
control failures. A failed calibration precludes significance claims.

Sector 39 passes F2 numerically. Its weak F3 comparison passes against
0.97 with lag correlation 0.829 but reverses against the cadence-matched
0.763. The P1/P2 ratio 4.60/5.38 falls below 1.3. The reported raw
injection recoveries 0.995 (binned P1), 0.875 (binned P2) and 0.879
(unbinned P2) meet the 0.85 to 1.05 band. The reported P2 recovery
ratio 0.995 and scatter ratio 0.954 pass Addendum B. Neither fidelity
test rescues F1. The five-sector P1 and original injection program
remain incomplete. The blind search stays closed.
