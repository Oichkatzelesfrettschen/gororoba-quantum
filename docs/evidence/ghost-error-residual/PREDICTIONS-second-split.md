# Predictions for the second split

Written 2027-01-01T14:50Z, before any fit on this split.

[PREDICTIONS.md](PREDICTIONS.md) takes values 500 and 501 of `docs/evidence/anu_qrng/draw-2026-12-31T021035Z.json` for the
split and the floor. Another study of this repository took the same two values and reached main first, and a value serves
one study. The whole analysis therefore runs again with values 505 (split) and 506 (floor). The counts are the same, so
this repeats the procedure under another division of the shots and adds no hardware evidence.

Everything was fitted on the first split before this text was written. Its results, at commit c6bda4e41, are the source of
each prediction below.

| Quantity | First split | Prediction | Counts against it |
|---|---|---|---|
| Passing rungs on the fit half | 152922 and 055624: 1, 1b, 2, 3, 4; 020454: 1, 1b, 2, 3 | the same, with rung 4 of 055624 open (it passed by 0.0001) | another rung changes |
| Held TV of the combination | 0.0242, 0.0245, 0.0066 | within 0.003 of each | a larger change, or a subject run under its p95 |
| Members left out, baseline to combination | 0.0346 to 0.0258; 0.0452 to 0.0262; 0.0229 to 0.0065 | the combination wins by at least 0.006, 0.014 and 0.012 | a smaller gain |
| Rung 4 on members left out, 152922 | 0.0346 to 0.0351, fails | no gain above 0.001 | a gain above 0.001 |
| Best phase of qubit 93 on 055624 | -0.408 rad, held TV 0.0099 at -0.4 | maximum in -0.46 to -0.36; held TV at -0.4 at most 0.012 | either one outside |
| Scan of 152922 at fixed parameters | best -0.2, gain 4.2; -0.4 loses 5.3 | -0.4 stays below the best angle by 5 or more | -0.4 within 5 of the best |
