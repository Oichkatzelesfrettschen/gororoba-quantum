# In-grid forced scores: rerun on the fixed null exclusion

The review found that time_matched_allowed dropped slow-body positions just outside the frame (fixed in c8db230af; [reconciliation](../../archive/reviews/in-grid-forced-scores/reconciliation.md)). The first run's FS-4 values were seen before this record, so the rerun draws fresh null pools from seeds qrng:docs/evidence/anu_qrng/draw-2026-12-21T200802Z.json#516 (CCD 3) and #517 (CCD 4); #512 and #513 keep their ledger rows for the first run.

Predictions (written before the rerun):
- FS-1, FS-2 and FS-3 read the data and the lattice alone, so their values reproduce to 1e-4: the 4 replays, the 27 nearest-trial scores and the 23 FS-3 rows. Against: any of those values moving by more than 1e-4, which would show the fix or the helper refactor (44460e819) changed the scoring path.
- FS-4 is tested by its recorded rule on the new pools ([PREDICTIONS-in-grid-forced-scores.md](PREDICTIONS-in-grid-forced-scores.md)); the admitted null fractions fall slightly (the fix excludes more edge pixels), and each p value moves within its resampling spread (1/sqrt(1000) on the pool of 1,000 positions).
