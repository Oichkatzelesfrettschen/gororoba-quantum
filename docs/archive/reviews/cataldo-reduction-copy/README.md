# Stored generic reduction for the Cataldo tests

## Problem

`generic_reduction()` of `scripts/cataldo_wormhole_stability.py` (digest-pinned) linearizes the Einstein equations
in SymPy and takes 4.2 s of CPU in a cold process on the compute workstation (CPython 3.14.7, SymPy 1.14.0, one BLAS
thread). With the reduction patched to raise, 13 unmarked tests fail: 12 in
`tests/scripts/test_cataldo_wormhole_stability.py` and `test_mismatch_vanishes_at_the_retained_root` in
`tests/scripts/test_cataldo_threshold_hypotheses.py`. Each cold xdist worker pays the build in whichever of them runs
first. The hosted `tests (scripts)` listings of five pull-request runs on 2026-12-13 put
`test_mismatch_vanishes_at_the_retained_root` at 14.0 s to 22.8 s and `test_search_growth_times_small_grid` cases at
13.9 s to 21.1 s, against the 28.5 s per-call failure line. On the workstation the mismatch test takes 5.3 s of CPU
cold and 0.85 s once the reduction is built. With the four tests named in the work row deselected,
`test_phantom_ill_posed_small_grid` takes the cost (5.14 s), so a fix test by test moves it.

## Mechanism

`scripts/cataldo_reduction_copy.py` writes `tests/scripts/data/cataldo_generic_reduction.json.gz`: the srepr string of
each value of the reduction, the sha256 of the pinned script and the SymPy version. An autouse fixture in the two
test files replaces `cws.generic_reduction` with the loader. The loader refuses a copy written for other script bytes
or another SymPy release, and it rebuilds each value through an allow-list parser: SymPy classes called on literal
arguments, a string only as the name of a symbol or undefined function, a keyword only as a boolean assumption. A
string passed to a constructor that sympifies it (`Tuple`) would be evaluated, so it is refused. The audit test
`test_stored_copy_is_the_live_reduction` compares the stored text with the text the live reduction writes, and the
self-test gate of the pinned script keeps exercising the live path.

Two findings of the free-model reads of the merged test-budget changes (below) join the change.

## Predictions (written before the runs)

| Id | Prediction | Counts against |
|---|---|---|
| P1 | `--out` under PYTHONHASHSEED 0 and 1 writes equal decompressed text; `--check` and `--self-test` pass | any difference or failure |
| P2 | cold, one process, workstation: the mismatch test at most 1.5 s of CPU (from 5.3 s), the three growth-time cases at most 3 s together (from 6.5 s), `test_phantom_ill_posed_small_grid` at most 1.5 s (from 5.14 s) | a larger value |
| P3 | the four touched test files pass whole in one process with no marker filter | a failure |
| P4a | multiplying `c2` by 2 in the copy fails the audit test and at least one unmarked stability test | either passes |
| P4b | a stale script digest in the copy fails the loader test | it passes |
| P4c | `found = ...` in place of `found |= ...` in `couplings` fails the union row | it passes |
| P4d | `bracket_count` recording the step of the first sampling alone fails the stand-in bracket test | it passes |
| P5 | on this pull request's hosted `tests (scripts)` job, none of the 13 tests reaches 10 s in the 25-entry listing | one does |

## Results

Run on the compute workstation (CachyOS, AMD Ryzen 9 7945HX, CPython 3.14.7 CI interpreter with every repository
pin, SymPy 1.14.0, one BLAS and OpenMP thread) at 1252f0fb0 with the generated copy, sha256
`92c63394a43b3d512488633cdc50d30eaba07173903bb3a27a24f497dff76700` (4,970 bytes; 343,089 bytes of JSON text).

| Id | Result |
|---|---|
| P1 | held: equal text under PYTHONHASHSEED 0 and 1; `--check` matches; `--self-test` passes, also under `-O` |
| P2 | held for two of three: the mismatch test 1.4 s of CPU, the three growth-time cases 2.78 s; missed for `test_phantom_ill_posed_small_grid`, 2.09 s against the predicted 1.5 s (5.14 s before) |
| P3 | held: 58 passed in 217.7 s in one process with no marker filter, audit tests included |
| P4a | held: the audit test fails, and 10 unmarked tests of the two files fail |
| P4b | held: the loader test fails |
| P4c | held: the union row fails, the three one-expression rows pass |
| P4d | held: all five stand-in bracket rows fail |
| P5 | pending the hosted run |

The unmarked tests of the five touched files under `-n 4` pass, 38 in 7.76 s, the slowest call 2.65 s.

## Free-model reads of the merged test-budget changes

Brief: claims 1 to 5 on `git diff a434d28f4^1 a434d28f4` (throat-response test budget) and
`git diff 23a955a69^1 23a955a69` (bracket test budget). The readers ran through `opencode-redteam.sh` with shell
access refused, so they read the merged tree and not the diffs.

| Reader | Claim 1 | Claim 2 | Claim 3 | Claim 4 | Claim 5 |
|---|---|---|---|---|---|
| opencode-go muse-ember-1.1-free | holds | fails narrowly (2a, 2b) | holds | holds | sentence holds; digests unread |
| opencode-go subq-savant-1.4-free | holds | fails narrowly (2b, 2c) | holds | holds | sentence holds; digests unread |

| Finding | Disposition |
|---|---|
| 2a: the StiffSlope counterpart reads C = 0 and C = 2 alone | Boundary: the throat-response record names the gap, and `--check` replays every C |
| 2b: every `couplings` row passes one expression, so a defect keeping one expression's monomials passes | Fixed: row `union-over-expressions` with three expressions |
| 2c: the bracket counterpart reads the larger step of the two samplings, so a producer that drops one sampling's step passes | Fixed: the test requires two steps, each on the guard's side |
| Claim 5 digests | Checked here: the three evidence digests of the receipt equal `git show b40987333:PATH | sha256sum` |
