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

## Resolution, 2026-12-25

The producer fixes landed in bd36263e2, each confirmed by a separate read-only reader: the true residual, the guarded
rounding of theta and of the P1b flag, the batched greedy step with a brute-force self-test at n = 4, and a validate that
requires one greedy row per drawn start and recomputes s0, the J brackets, J / k and the rate. The test file adds one
test per mutant that must fail: a 3-step Lanczos run fails the residual threshold; moment_summary is compared with an
independent Fraction normalization, x and log2 S at n = 4; validate accepts a consistent minimal record and rejects a
doubled s0 and a record without greedy rows. The test file ran three times after the fixes: 9 passed, 9 passed, 9 passed
(3.3 to 4.0 s); the earlier unexplained failure did not recur.

Still open: validate recomputes the rate of each moment cell but not log2_samples_micro (the test above covers the
formula, the record's own validate does not); validate counts the greedy rows but does not compare their starts with the
drawn starts. Both need a producer change, held while the --out run of bd36263e2 (task bc0se3kqs) runs.

Update: the --out run of bd36263e2 stopped on its own theta guard (a margin of 0.05 milli-grid units, far wider than the
measured cross-kernel spread near 6e-7 there). The next commit narrows the margin to 1e-3 and closes both open items:
validate recomputes log2 S of every moment cell and requires each greedy row to grow from its drawn start.

Update: the --out run of 5ed9403bc stopped on the residual guard: on one support the true residual after 120 steps lies
between 5e-7 and 2e-6, at the P1b threshold. The next commit records a residual class per support (below 5e-7, near,
above 2e-6) in place of the guard, and P1b holds only when every support is below; a near support counts against P1b.

## T3 first reader: agy, gemini-4-neon-high, on 39d40e37b

The run exited 5 on another session's branch-tracking write to the shared git configuration; the worktree was unchanged.

| Finding | Disposition | Commit |
|---|---|---|
| Fatal: the residual class flips across BLAS kernels because the fourfold top eigenvalue makes the top Ritz pair degenerate and `eigh` returns an arbitrary vector of it; the least-residual vector of the pair has residual 1e-13 to 3e-13 on every kernel | Fixed: `lanczos_top` takes the combination with the smallest last component inside the top cluster (eigenvalues within 1e-9 theta); a test at n = 12 requires a residual below 1e-10; the rerun checks the bytes under two OpenBLAS core types | 34f488f92 |
| P1b reads r <= 5e-7 where the predictions say 1e-6, and the README overstated what the near class decides | Fixed: the README states the guard band and the narrowing | 5fcccaae6 and the next commit |
| Five README bounds rounded inward past values in result.json | Fixed: every bound rounds outward in the rewritten README | 5fcccaae6 and the next commit |
| Wrong producers pass: a hard-coded solver_item, the recurrence residual, a wrong scale and rho, a reversed tie rule; validate admits missing degrees, a truncated greedy row, a doubled x and false brackets | Fixed: validate requires the degree key sets, scale = (sum abs c)^2, the recomputed rho*(s0) / s0, x from the exact floor, the levels-record brackets, the residual class domain and 2n distinct unit terms per greedy row; tests call solver_item, law C and the exact smallest-index tie rule | 34f488f92 |
| Row 6 disclosures (midpoint, shared inputs of P2c) missing from the README | Fixed: both stated in the rewritten README | 5fcccaae6 and the next commit |
| x*(n) called linear in n, while c rises with m | Fixed: the README gives c per size and drops "linear" | 5fcccaae6 and the next commit |
| Stale docstring, no inbound link, law fallback | Fixed: docstring, an inbound link from the levels README, `coefficient` refuses an unknown law | 34f488f92 |

## T3 second reader: opencode-go/deepseek-v4.1-flash, on ede6a17a9

| Finding | Disposition | Commit |
|---|---|---|
| H1: the n = 10 solver_item test took 26 s under load, past the 10 s x 1.5 per-test budget | Fixed: the test runs at n = 8 | 5fcccaae6 and the next commit |
| H2: validate trusts stored exact floors and other computed fields | Fixed in part: a test recomputes every moment row's exact floor from its support out of the committed record; the remaining fields are decided only by the computation and guarded by --check, as the moment-levels producer documents | 5fcccaae6 and the next commit |
| H3: the greedy rule is checked only at n = 4 | Fixed: a test replays both recorded greedy rows at n = 7 by brute force and matches them | 5fcccaae6 and the next commit |
| M1: the brief's P1b wording is stale | Refuted: the README on this head reports P1b as holding and states the narrowing | - |
| M2: only theta carries a coded guard; the residual class rests on the byte reproductions | Fixed: the README says so | 5fcccaae6 and the next commit |
| M3: "no measured cell in the polynomial regime" does not follow with an unbounded O(ln n) slack | Fixed: the README states the measured bound, more than 2^155 samples on every cell | 5fcccaae6 and the next commit |
| M4: the record lacks the current test run; the batched greedy step is serial in one process; the tie test reuses the producer tolerance; P3c is vacuous at the verdict level on an empty list | Fixed: the test run below; the batched step is one vectorized eigvalsh call per step, not a Python loop over items (Boundary); the tolerance is the one the producer applies to float ties (Boundary); validate refuses a record without greedy rows before the verdicts are read (Refuted at the record level) | 5fcccaae6 and the next commit |

Test file on this head: 27 passed in 8.9 s, slowest test 2.9 s.

## Last reviewer: the Advisor, on 5fcccaae6

It signed the agy fixes and opencode H1, M1 (refuted), M2, M3 and the M4 boundaries; H2 stands as a boundary (the remaining
fields rest on --check), and H3 is closed at n = 7 only (the n = 8 greedy rows rest on --check). It asked for the disclosure
of the solver change after the first output (now in the README), a statement 2 limited to the measured cells above the
frontier x = n (now in the README), and a cluster test that can fail: the n = 12 case had no degenerate pair (gap 0.36) and the
old vector choice passed it, so the test now runs at n = 14, where the pair is degenerate (gap 3.5e-11) and the old choice
gives a residual near 1.2e-10 against a 1e-12 threshold. The record-reading tests became inline fixtures, since historical
replays live in ci/gates.json.

## Hosted round: Codex, on 1046c17

| Finding | Disposition | Commit |
|---|---|---|
| P1: below x*(n) only the floor contribution is bounded; the full sample count also carries the unmeasured ratio | Fixed: the README bounds the floor contribution alone and states that no bound on S below the frontier follows | "numerical brackets and the floor-only bound" |
| P1: the n = 16 to 20 brackets are numerical, not exact, and the second solver's residual certifies proximity to an eigenvalue, not maximality | Fixed in the README (evidence class, statement 1, consequence); Boundary for the producer docstring, whose exact lambda brackets are its own characteristic-polynomial brackets of parts 2 and 3: an edit there would change the hashed producer and the record without changing a field | "numerical brackets and the floor-only bound" |
