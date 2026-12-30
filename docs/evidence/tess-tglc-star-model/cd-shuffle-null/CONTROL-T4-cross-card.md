# Control: T4 scores on the two cards

Observation (a reader of the full T4 result): core rows 4-7 (RTX 4090) give mean k/4 0.750 (cd) and 0.830 (cds); rows 0-3 (RTX 4070 Ti) give 0.679 and 0.616. Row and card are confounded.
Run: search3 cds9, core 4,0, CCD 3 V4, on the RTX 4070 Ti, output to a scratch stage2; compare with the 4090 file stage2/search3-V4-cds9/core-4-0.tsv.
Prediction: the rank-1 snr agrees to within 1e-4 relative and every k_c bit for that core is unchanged; the rows' difference is then a property of the core rows, not of the cards.
Against: a rank-1 snr difference large enough to move k_c for that core, or a reordered top of the table.
Exploratory control; no tracked record changes on its result alone.

Extension (written 2026-12-22T17:00:41Z, after the cds9 core 4,0 comparison, before these runs): cd9 at core 5,2, cds37 at core 6,1 and cd83 at core 7,3, all RTX 4090 files, rerun on the RTX 4070 Ti. Prediction: every statistic value agrees to the printed four decimals and each run's rank-1 snr equals the 4090 value. Against: any printed value that differs.

## Result (exploratory)

Four RTX 4090 core-unit runs of the full T4 set, rerun on the RTX 4070 Ti with search3 from the same commit of blind_search_ccd.py into a separate output tree, compared row by row over the 600 table rows of each run:

| Run | Rank-1 snr, RTX 4090 | Rank-1 snr, RTX 4070 Ti | Rows whose statistic, rank or core differ | Other differing fields |
|---|---:|---:|---:|---|
| cds9, core 4,0 | 5.9756 | 5.9756 | 0 | 27 rows; velocity columns, largest 9.5e-20 |
| cd9, core 5,2 | 5.8340 | 5.8340 | 0 | 34 rows; velocity columns, largest 1.9e-19 |
| cds37, core 6,1 | 6.0367 | 6.0367 | 0 | 21 rows; velocity columns, largest 2.0e-19 |
| cd83, core 7,3 | 5.7140 | 5.7140 | 0 | 43 rows; velocity columns, largest 2.0e-19 |

The predictions hold: on these four runs the card leaves every printed statistic unchanged, and the differing fields are signed zeros of the velocity, printed as 0 on one card and as about 1e-19 on the other. The two halves ran from commits 2851a5cf4 (RTX 4070 Ti) and e9283a9e2 (RTX 4090), between which blind_search_ccd.py and gororoba_quantum do not change.
