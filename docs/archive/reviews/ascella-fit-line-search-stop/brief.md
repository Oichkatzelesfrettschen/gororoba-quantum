# Review brief: fit_parameters accepts a line-search stop at a verified optimum

Read the workspace `AGENTS.md` and this repository's `AGENTS.md` first. Reviewer only: change no file and no git index
entry (no checkout, restore, add or stash), start no provider job, spawn no agent. Tests may run on one thread
(`OMP_NUM_THREADS=1`), in this worktree only.

Target: `git diff origin/main...HEAD` on `scripts/ascella_physical_models.py`,
`tests/scripts/test_ascella_physical_models.py` and `tests/platform_expectations.py` (issue 805).

Claims, each with what refutes it:

1. `stop_distance` is sqrt(g^T F^-1 g) with g the score of the multinomial log-likelihood of `log_likelihood` and F the
   expected information of `fisher`, restricted to parameters no bound holds. Refuted by a sign, factor or index error
   in the score against `log_likelihood` and `setting_probabilities`, or a bound rule that drops a parameter whose
   score points into the interval.
2. `fit_parameters` accepts a stop only when the optimizer reports status 2 and the distance is at most 0.01; a
   reported convergence is returned as before. Refuted by an input on which a fit is accepted more than one standard
   error from a better optimum, or by a retained record whose value changes.
3. Each new test fails when its guard is removed (bound exclusion, threshold, status gate). Refuted by a test that
   passes under such a removal.
4. Removing the macOS expectation entry is right once the rule lands. Refuted by a reason the planted test would still
   fail on darwin-arm64. No macOS run exists; say what a native run must show.
5. Comments and names follow the source-comment rules of `~/Projects/AGENTS.md`.

Report findings with file and line, most severe first, under 25 lines.
