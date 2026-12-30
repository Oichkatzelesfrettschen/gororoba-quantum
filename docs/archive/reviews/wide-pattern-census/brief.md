# Review brief: sampled pattern-class census of the wide cross-sector family

Read-only review. Change no file, run no provider job, spawn no subagent. Report each finding with file:line, the
claim it breaks, and the evidence (a command and its output, or a quoted line). Paths are relative to the working
directory, a gororoba-quantum worktree at branch tess/wide-pattern-census; `git diff origin/main...HEAD` is the change.
Read AGENTS.md and ci/AGENTS.md (seed ledger) first.

Target files:
- docs/evidence/tess-tglc-star-model/blind_s19_ccd3_pattern_census.py (new; imports blind_s19_ccd3_cross_score.py)
- tests/test_tess_blind_s19_ccd3_pattern_census.py (new)
- docs/evidence/tess-tglc-star-model/PREDICTIONS-blind-s19-ccd3-wide-pattern-census.md (prediction and amendments)
- docs/evidence/tess-tglc-star-model/blind-s19-ccd3-wide-pattern-census-results.md and the three JSON outputs beside it

Claims, each with its status and falsifier:

1. Sampling. Uniform draws in the unit cube widened by half a lattice cell per axis, rounded in lattice coordinates,
   land on each lattice point of the cube with probability q = |det G| / box volume (sample_slab). Falsifier: a lattice
   point of the cube whose rounding cell leaves the widened box, or a convention mismatch with Lattice.unit (unit =
   n @ gen.T).
2. Admission parity. A sampled point survives exactly when enumerate_slab would keep it (cube, affine prefilter,
   cs.admit, tested in either later sector). Falsifier: a filter present in one path and absent in the other.
3. Estimator. class_moments and device_class_moments give unbiased Horvitz-Thompson estimates of N and sum k(k-1), so
   K_w = (pairs_hat + n_hat) / n_hat. Falsifier: a weighting that is not 1 / (pi_a pi_b) for an ordered pair of distinct
   points, or a bias from deduplication.
4. Bound. speedup_bound(K_w, k*) = (K_w + k*) / k* bounds the gain of any mix of per-pattern images (cost k* each) and
   gathers. Falsifier: a class mix whose min-cost gain exceeds it.
5. Calibration. The record's pass conditions are met by blind-s19-ccd3-wide-pattern-census-calibration.json and the
   exact pass shares no number with the sampled pass except the pattern rule, which the retained narrow census checks.
   Falsifier: a pass condition the JSON does not meet, or a check that cannot fail.
6. Verdict arithmetic. The results file's gather cost (1.5e8 s), required gain (125) and bound (8.3) follow from the
   JSON. Falsifier: a number that does not.
7. Prediction discipline. Every amendment precedes the run it governs (git log of the PREDICTIONS file against the run
   times in the results), and every seed is a QRNG draw index used once for one question. Falsifier: an amendment after
   its run, or a reused index for a different question.
8. Slab 6. The results' reading (prefilter model NaN, slab unsampled, not empty) is correct, and the verdict does not
   depend on it. Falsifier: a both-sector member population in slab 6.

Also report: a check that cannot fail, an empty or boundary input read as a result, a stated quantifier wider than what
the script decides.

Answer as a numbered list of findings, most severe first, then the claims you checked and found to hold.
