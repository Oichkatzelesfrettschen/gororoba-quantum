# Adversarial review brief: fused scorer timing units (gororoba-quantum PR 1393)

Read first: the workspace AGENTS.md, then AGENTS.md.

You are a reader. Change no file, start no provider job or cloud resource, run no GPU work, spawn no subagents. Read with
ls, cat, rg, git log, git diff, git show. The diff under review: `git -C the worktree diff origin/main...HEAD`.

## Target

- docs/evidence/tess-tglc-star-model/blind_s19_ccd3_wide_fused_unit.py (timing-unit script)
- docs/evidence/tess-tglc-star-model/wide-fused-unit/{gather,project,geometry}.cu (CUDA kernels)
- docs/evidence/tess-tglc-star-model/blind-s19-ccd3-wide-fused-scorer.md (results record)
- docs/evidence/tess-tglc-star-model/PREDICTIONS-blind-s19-ccd3-wide-fused-scorer.md (predictions and outcomes)
- docs/evidence/tess-tglc-star-model/blind-s19-ccd3-wide-pattern-census-results.md (correction section and edited lines)
- docs/evidence/tess-tglc-star-model/blind-s19-ccd3-wide-fused-*.json (retained outputs)
- The scorer these kernels mirror: docs/evidence/tess-tglc-star-model/blind_s19_ccd3_cross_score.py (TorchTracker, admit,
  enumerate_slab, sector_scores, loo_normalize).

## Claims, each with its support and falsifier

1. geometry.cu computes the same pixel positions as TorchTracker.tracks (universal-variable Kepler at nodes, Stumpff
   series of 8 terms, 6 Newton steps, cubic Lagrange interpolation, TESS offset, gnomonic projection by dot products,
   SIP inverse fixed-point). Support: geometry.json, zero rounding changes, largest difference 7.6e-12 px. Falsifier: a
   term, sign, index layout or convergence check in geometry.cu that differs from TorchTracker for inputs the units did
   not sample (e.g. hyperbolic orbits, z sign, the bad-flag thresholds 4.0 and 1e-9, NaN propagation in the atomicMax
   reduction of non-negative doubles reinterpreted as int64).
2. gather.cu reproduces sector_scores: su * (1/sqrt(kappa)) * rsqrt(sw), NaN unless cnt >= min_cover and sw > 0.
   Support: dense.json and narrow.json. Falsifier: an index or masking path that differs (pad index, uncovered bins).
3. The census cost unit 1.7086e-6 s was the merged scorer at 11 columns, and the merged scorer at 1,001 columns costs
   2.21e-7 to 2.29e-7 s. Support: merged.json, the record's Result section. Falsifier: a code path in merged_cmd that
   times something other than the merged scorer, or a units error in ns per member-realization.
4. The corrected census figures (2.03e7 s, 117 days, needed 16.8 times, pattern-stack at least 102 ns and 52 days,
   7.5 times over the line, no K_w reaches the line) follow from the census counts and merged.json. Falsifier: an
   arithmetic error or a bound applied to the wrong term.
5. The projection (1.15e12 exact tests from census prefilter ratios; 3.46e6 s serial, about 22 days on two GPUs at
   rate 1.83; 1.59e6 s device-only, about 10 days) follows from the e2e-geometry JSONs and the census JSON
   (blind-s19-ccd3-wide-pattern-census-wide.json). Falsifier: a wrong count, a unit mismatch, or a claim stated
   with more confidence than its evidence class.
6. Each prediction section precedes its run in git history or carries an explicit note that it was entered after the
   run. Falsifier: a prediction whose band was edited after its outcome.
7. Records hold no local absolute path, host name, secret or private fact. Report category and location only.

## Report

A Markdown list of findings, each with file:line, the defect, a concrete failure scenario, and severity (blocking,
should-fix, nit). End with the claims you could not check and why.
