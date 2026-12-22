# In-grid forced scores: local review reconciliation

Target: branch tess/in-grid-forced-scores at 157b584b1. Brief: brief.md beside this file.
Readers: agy gemini-4-neon-low (exit 0); opencode nemotron-3.5-lightning-free (exit 0, no findings).

| Finding | Disposition |
|---|---|
| agy 2: time_matched_allowed drops slow-body points that fall outside the frame before the distance transform, so frame pixels within 10 px of a body just past the edge are admitted to the null | survives; fixed in the commit after 157b584b1 (the grid is padded by the radius and cropped after the transform); the new edge test fails on 157b584b1 (allowed[50, 0] reads True). The committed results were computed with the defect: the admitted null area of 0.988 to 0.998 of the frame includes such edge pixels, so FS-4's p values and the null pools need a rerun on the fixed exclusion before merge. |
| agy 2, secondary: the 3 x 3 window max lets the scoring pixel sit up to about 2.1 px nearer a slow body than the 10 px admission radius | boundary; the record's exclusion is stated at the t0 pixel, and 7.9 px stays outside the 2 px track width; recorded as a residual. |
| agy 1: no test calls core_job, score_ccd or the anchor; reverting the Horizons anchor (e2d18642e) passes every test | survives as open work: an anchor and replay test needs a small synthetic core; residual until the rerun change. |
| opencode: no findings (it counted test names as coverage) | no change; agy 1 refutes its claim 6 reading. |
| Claims 1, 2, 4, 5 | hold for both readers: record before results; verdicts follow the tables; exact and nearest scores share one anchor and scorer; ST-1 follows the stamps. |
