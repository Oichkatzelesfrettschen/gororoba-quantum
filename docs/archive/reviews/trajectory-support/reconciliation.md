# Sector 19 trajectory and support findings

The acting review of 68b00738b precedes independent reports. T3
applies to hard numerics and over 300 changed lines. Neon high times
out without findings. The agy Sonnet high fallback reads 68b00738b.
A separate Codex reader recounts the initial six records. OpenCode Go
Beam contributor high reads d9203c1a9 on the zero-price route. Both
external reports recommend proceeding. Each reader examines public
material only. The [brief](brief.md) gives the checks.

## Acting Advisor reconciliation

| Reader | Finding | Decision and evidence |
|---|---|---|
| Acting | The first transfer misses 90% even at perfect localization. | Confirmed. Six losses from window support and two alarms leave 224/256. The revised transfer is development data. |
| Acting | Projection of the reference depends on vector length. | Confirmed. At site 9 the difference of about seven millionths of a pixel disappears at inverse tolerance 1e-10. The phase identity allows 1e-4 pixel. The main scoring limits stay fixed. |
| Acting and Sonnet 9 | Reverse blank ranks could escape the alarm budget. | Fixed in 68b00738b. A third alarm or invalid blank rank fails. The producer omits reverse values for positive flux. The recorded tables pass. |
| Independent recount | The account of spatial medians differs from the axis order. | Fixed in d9203c1a9. The code fills incomplete pixels with zero before column and row subtraction. |
| Independent recount | Missing inputs, relabeled support and dropped bins can escape count checks. | Fixed in d9203c1a9. Tests check exposure schedule, positions, branch identities, rejected sites and minimum support. The native check compares pixel digests. |
| Independent recount | Site selection can change the distance ranking. | Confirmed. The middle distance deficit disappears. Deleting each spread site in turn preserves the sign reversal between the lowest two fluxes. |
| Sonnet 1 | A matched Gaussian offers little challenge. | Fixed in d9203c1a9 for one profile perturbation. A 30% broad component increases the error tail without losing another detection. Real stellar profiles remain outside the test. |
| Sonnet 2 and 5 | The threshold and detection count can obscure misses. | Confirmed. Of 359 faint crossings, 302 sit at rank 2/42. Only 236 pass jointly. The other 123 split into 104 failing both, seven path only and twelve velocity only. Tested in be7515edf. |
| Sonnet 3 and 4 | The repeated sample is a strip. The low grid confounds site and phase. | Confirmed. Specify rows 131 to 537. Compare phases within spread sites. The position check reruns the disjointness rule across grids. Disjoint patches still share a detector. |
| Sonnet 6 | Stored peak and velocity errors lack an independent arithmetic check. | Fixed in d9203c1a9. Both mutations fail. Six native replays reconstruct each error from the recorded parameters, epoch geometry and seed. |
| Sonnet 7 and 8 | Guard counts need both original files. Time spans vary. | Confirmed. test_guard_decisions reads both phase records. The velocity limit stays in pixels per day. Each endpoint displacement uses the actual span of its support. |
| Beam | Half support needs a tie test. | Fixed in be7515edf. The test accepts 0.5, rejects its floating predecessor and refuses eleven remaining bins. |
| Beam and Sonnet | Reprojection shares coordinates and does not refit or repeat the search. Independent field calibration is absent. | Boundary. The original guarded comparator replays the earlier paths. Geometry verification uses the same projections. The 297 spatial controls provide zero independent field maxima. No survey significance follows. |

The acting Advisor accepts the local recovery comparison at be7515edf.
The pinned environment passes 97 focused tests with warnings fatal,
including the two tests that follow the Beam read. The tests compare
the six analytic derivatives with central differences. The footprint
branch changes the detector and its controls. The experiment cannot
attribute the full gain to clipping or any single fit parameter.
