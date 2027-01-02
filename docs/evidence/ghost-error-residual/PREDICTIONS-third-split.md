# Predictions for the third split

Written before any fit on this split; the commit that adds this file gives the time.

[PREDICTIONS-second-split.md](PREDICTIONS-second-split.md) takes values 505 and 506 of
`docs/evidence/anu_qrng/draw-2026-12-31T021035Z.json`. Another study took value 505 and reached main while this one was in
review, and a value serves one study. The analysis runs again with values 900 (split) and 901 (floor), chosen far from the
next free ones so that no study beside this one takes them. The counts are the same: this is a third division of the same shots and
no hardware evidence.

Both earlier splits were read before this text was written. Their results, at commits c6bda4e41 and 0c55d7191, are the
source of each prediction. The reason for the new split is the value alone; no result of the second split prompted it, and the
results of all three are reported.

| Quantity | First, second split | Prediction | Counts against it |
|---|---|---|---|
| Passing rungs on the fit half | 152922 and 055624: 1, 1b, 2, 3, 4; 020454: 1, 1b, 2, 3; both splits | the same, with rung 4 open on both subjects (margins of 0.0001) | another rung changes |
| Held TV of the combination | 0.0242, 0.0228 (152922); 0.0245, 0.0263 (055624); 0.0066, 0.0061 (020454) | 0.0235, 0.0254, 0.0064, each within 0.003 | a larger change, or a subject run under its p95 |
| Members left out, gain of the combination | 0.0088, 0.0073; 0.0190, 0.0206; 0.0164, 0.0155 | at least 0.006, 0.014, 0.012 | a smaller gain |
| Flip on members left out, 152922 | 0.0005 and 0.0006 worse | no gain above 0.001 | a gain above 0.001 |
| CZ factors on members left out, 152922 | gain 0.0019, then none (0.0001 worse) | between 0.001 worse and 0.003 better | outside |
| Best phase of qubit 93 on 055624 | -0.408, -0.365 rad; held TV at -0.4 of 0.0099, 0.0120 | maximum in -0.46 to -0.31; held TV at -0.4 at most 0.0135 | either one outside |
| Scan of 152922 at fixed parameters | -0.4 loses 9.5 and 24.8 to the best angle | -0.4 stays below the best angle by 5 or more | -0.4 within 5 of the best |
