# Adversarial read: cross-sector scorer for the CCD 3 core 5,7 records (gororoba-quantum)

Read the workspace guide first: ~/Projects/gororoba-workspace/AGENTS.md, then AGENTS.md in this worktree. Change no file, start no job, cloud resource or provider call, spawn no subagent. Use only ls, cat, rg, git log, git diff, git show, and python3 for arithmetic on numbers you read.

Target: docs/evidence/tess-tglc-star-model/blind_s19_ccd3_cross_score.py and tests/test_tess_blind_s19_ccd3_cross_score.py at the head of this worktree (`git diff origin/main...HEAD -- docs/evidence/tess-tglc-star-model/blind_s19_ccd3_cross_score.py tests/test_tess_blind_s19_ccd3_cross_score.py`). The specification is the two records in the same directory, PREDICTIONS-blind-s19-ccd3-cross-sector.md (narrow) and PREDICTIONS-blind-s19-ccd3-cross-sector-wide.md (wide), each including every "Amendments" section. No score exists yet; the scorer is read before its first real-data score.

## Claims, each with its falsifier

1. The member score is sum(u) / (sqrt(kappa) sqrt(sum(w))) over covered bins of the rounded track, with the minimum coverage of the stage 3 search; a member scores in a sector only when every covered bin lies at least 64 px inside the strip. Falsifier: a code path that scores a member outside that rule, a coverage test that differs from stage 3, or a clamp that moves a track onto the data.
2. The normalization is leave one out over the 1,001 realizations (data column included) per member and per sector (loo_normalize), and J = (S59 + S73)/sqrt(2) over members tested in both sectors, with single-sector members giving the report-only statistics (joint, single). Falsifier: a column normalized with its own value, a J that admits a one-sector member, or an off-by-one between the data column and the null columns.
3. The null offsets follow the records: integer offsets from 8 to 64 px (Chebyshev for narrow, Euclidean for wide), offset pairs that carry the family in both sectors rejected, the seed only through qrng: references (no default). Falsifier: an offset outside the range, a reused or literal seed, or an exclusion that tests a different set than the records state.
4. Infeasible members (speed above twice escape) leave the family and are never clamped (radial_limit, InfeasibleSlab); the outcome classes are exclusive and the discovery rule needs p at or below 0.001 over at least 999 realizations. Falsifier: a clamp, a member counted in two classes, or a p computed with a different denominator.
5. The tests exercise these rules (an injection recovered, a noise null uniform, GPU and numpy parity) and would fail on a wrong normalization or a wrong J. Falsifier: a rule above with no test that fails when it is broken.
6. Commit 291b15871 deleted about 190 lines and 72d70143b restored them; the head holds every function the earlier head 5ab5dc6ba held, changed only by the per-chunk transfer and the infeasible-slab edits. Falsifier: a function or line of 5ab5dc6ba missing or altered beyond those edits.

Report findings most severe first, each with file:line, the evidence (the code or arithmetic) and the falsifier it meets. Write the report as your reply.
