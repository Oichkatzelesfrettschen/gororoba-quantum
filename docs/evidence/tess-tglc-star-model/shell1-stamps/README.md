# Shell 1 stamps of CCD 3 under V4

[blind_s19_ccd3_shell_stamps.py](../blind_s19_ccd3_shell_stamps.py) at commit 3776e1180 wrote [stamps.tsv](stamps.tsv) and
[summary.txt](summary.txt) on the workstation from the retained binned CCD 3 cube; the prediction (ST-1) is in
[PREDICTIONS-in-grid-forced-scores.md](../PREDICTIONS-in-grid-forced-scores.md#shell-1-stamps), committed before the run.

ST-1 holds: all four shell 1 rows at or above R_1 are null-like.

| Core | Column, row | Score | sigma (px) | epsf_chi2 | Centroid offset (px) |
|---|---|---|---|---|---|
| 0,1 | 185, 278 | 6.141 | 5.510 | 68.0 | 1.41 |
| 4,7 | 1081, 1945 | 6.150 | 2.325 | 12.1 | 1.17 |
| 5,0 | 1548, 86 | 6.185 | 2.022 | 3.27 | 1.00 |
| 5,0 | 1552, 85 | 6.197 | 3.468 | 6.40 | 0.79 |

Each width exceeds the null-like bound of 0.69 px by a factor of 3 or more; the two peaks above R that the shape probe
of the variant passes measured read 0.487 (core 5,7) and 0.560 (470443). With the counts of the
[floor-edge audit](../floor-edge-audit-results.md), no shell 1 peak of the V4 pass survives as a point source, so the
floor edge at 30 and 33 au hides no candidate in these tables.
