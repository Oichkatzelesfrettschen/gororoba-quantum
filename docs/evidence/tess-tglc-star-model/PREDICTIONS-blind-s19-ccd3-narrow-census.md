# Narrow cross-sector family: distinct-pattern census predictions

Both predictions below are copied verbatim from the scratch records written before each run (file times
2026-12-22T21:24:22Z and 2026-12-22T21:53:39Z); they land in the repository after the results. PREDICTION.md is the
exact-track census (blind_s19_ccd3_narrow_census_exact.py), PREDICTION-2.md its shift-normalized successor
(blind_s19_ccd3_narrow_census_shift.py).

## Narrow family distinct-pattern census: prediction (written 2026-12-22T21:24:22.375Z, before the run)

Inputs: the narrow family of blind_s19_ccd3_cross_score.py (79,629,356 members, one slab), its two strips 59-1-4 and 73-1-3, tracks from Sky.torch_track and the rounded flat gather index of Scorer.base. No image or score is read.

Measured: per strip, the number of distinct rounded gather patterns (members, bins) over all members, and the number of distinct joint (59, 73) pattern pairs. Two independent 64-bit polynomial hashes per pattern; a count is reported only when both hashes give the same count.

Prediction: the distinct fraction per strip lies between 0.02 and 0.30 (core 0,7 precedent: 212,656 distinct trials of 1,938,422 members, 0.11); the joint fraction exceeds each per-strip fraction. Against: a per-strip fraction above 0.5 means a pattern-stack scorer saves less than a factor 2 and is not worth building for this family; a fraction below 0.01 means the lattice oversamples the rounded tracks by more than 100.

Label: exploratory measurement of a cost; it tests no detection claim.

## Narrow family census, shift-normalized: prediction (written 2026-12-22T21:53:39.020Z, before the run)

Successor to PREDICTION.md and RESULT.md, which stay as written. RESULT.md counted exact rounded tracks (absolute pixel indices). The core 0,7 precedent (212,656 distinct trials of 1,938,422 members, RESULT-cand-fam2 search) counted trials deduplicated over dilated midpoints, a translation-type count, so RESULT.md compared unlike quantities and its verdict narrows to exact-track deduplication.

Measured: per strip, distinct shift-normalized patterns: the per-bin rounded offset (x_b - x_a, y_b - y_a) from the rounded pixel at the member's first covered bin a, with a sentinel at uncovered bins; the joint (59, 73) count; the class-size distribution; and the members in classes of at least 90 (the size at which one per-pattern correlation image, about 90,000 strip pixels x 189 bins, costs less than gathering that class at 1,001 offsets).

Prediction: each per-strip normalized distinct fraction stays above 0.5. Mechanism (inference): the narrow space has position_half 0 (dims 4), so no lattice axis is a pure translation; every neighbor differs in rate or distance, which changes the track shape. Against: a fraction below 0.5 on either strip, which would mean the lattice repeats shapes under translation and a per-pattern correlation scorer could pay.

Label: exploratory measurement of a cost; it tests no detection claim.
