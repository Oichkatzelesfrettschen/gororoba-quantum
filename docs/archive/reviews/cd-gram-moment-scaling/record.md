# Review record: moment-scaling producer, first reader before any output

Reader: a Sonnet reviewer, read-only, on 94cf1ed74, before the producer's first --out finished. The run was stopped
unfinished; no result.json exists. Every finding below stands open until the producer is fixed and rerun.

| Finding | Severity | Planned fix |
|---|---|---|
| P1b reads the Lanczos recurrence estimate beta_m abs(y_m), not the residual abs(A v - theta v) / abs(v) the predictions define, and that estimate moves across BLAS kernels (exponent -7 to -5 on the same support at n = 16) | blocking | form the Ritz vector, apply A once, and record the true residual by its decimal exponent with a margin guard; the predictions stay unchanged |
| The greedy self-test compares a call with itself; a greedy rule replaced by "start plus the first indices" passes | serious | test the greedy rule against a brute-force maximum on a small level |
| validate never checks the greedy rows, and P3c passes on an empty list | serious | require the greedy count and recompute every derived field (cells, log2 S, brackets, s0) in validate |
| Mutants (residual 0, garbage moment summaries, s0 doubled) pass the self-test and tests | serious | one test per mutant that must fail |
| The greedy candidate loop runs serially (53 to 61 s per start at n = 8) | serious | map candidates through parallel.ordered_map |
| theta is rounded without a margin guard; rho* is read at the bracket midpoint, which the predictions do not state; P2c shares letters and letter_map between its routes | minor | add the guard; state the midpoint in the README; name the shared inputs |
| One unexplained test failure in a full run, passing alone and on rerun | minor | rerun the test file three times after the fixes and record the outcome |
