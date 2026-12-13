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
string passed to a constructor that sympifies it (`Tuple`, also through a nested Python tuple) would be evaluated,
so the parser takes a string only at the name position of `Symbol` and `Function` and calls only the eleven classes
srepr writes for the reduction. The copy also carries the sha256 of its values, so an edit that leaves the header in
place is refused. The audit test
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
| P3 | held: 58 passed in 217.7 s in one process with no marker filter, audit tests included; the run covered five files, the four of the prediction (54 cases) and the copy tests |
| P4a | held: the audit test fails, and 10 unmarked tests of the two files fail |
| P4b | held: the loader test fails |
| P4c | held: the union row fails, the three one-expression rows pass |
| P4d | held: all five stand-in bracket rows fail |
| P5 | held: the full pytest XML of the hosted `tests (scripts)` job of run 49144296870 on defbde455 (x64) reads all 13 reducing tests below 10 s, the slowest `test_shooting_recovers_isotropic_control` at 7.28 s, then the growth case 3-slope at 4.78 s, the phantom grid at 4.59 s and the mismatch test at 2.18 s; the macOS arm64 scripts shard reads 4.93 s at most |

The unmarked tests of the five touched files under `-n 4` pass, 38 in 7.76 s, the slowest call 2.65 s.

## Review of the pull request

codex gpt-6.2-sol (high, read-only) and agy gemini-4-neon-high read one brief on `git diff origin/main...5d43e9927`.

| Finding | Reader | Disposition |
|---|---|---|
| A string inside a Python tuple passes the top-level string check and reaches `Tuple.__new__` -> `sympify` -> `parse_expr` -> `eval` | both | Fixed: strings only at the name position of `Symbol` and `Function`, at any depth; the table holds the eleven classes the copy uses; the self-test refuses the tuple, nested-tuple and applied-function payloads, and a parser that admits strings everywhere fails it |
| The loader checks no digest of the values, so replacing `theta_residual` with zero passes `-m 'not audit'` | both | Fixed: `reduction_sha256` of the values, checked by `decode`; an unmarked row refuses an edited value; an unmarked test checks the stored time coefficient against the identity the pinned script requires. A consistent edit of values and digest is caught by the audit test in gate core-615, not by the pull-request lane |
| The bracket check passes a producer that repeats the coarse step, since every row expects one verdict for both samplings | codex | Fixed: row `edge-at-the-fine-sampling` expects (reliable, unreliable); the repeating mutant fails it |
| The docstring cites `load`, the test name `test_load_...`; an unused `tmp_path` | agy | Fixed: `decode`, `test_decode_refuses_a_stale_or_edited_copy`, parameter removed |
| P3 names four files while 58 cases span five | both | Fixed in the result row; the prediction keeps its words |
| The record has no inbound link | both | Fixed: a row in `docs/archive/reviews/README.md` |
| Timing comments carry no platform | agy | Fixed: each names the x86-64 compute workstation and CPython 3.14.7 |
| The receipts say "byte for byte" and "its own step" | both | Fixed: the receipts were removed in 52066d403 and rewritten after the merge of main, in a553ccf0a and again at the final head |
| The audit tests of the two files also read the copy | agy | Boundary: the self-test gate of the pinned script runs the live reduction, and the audit test compares the copy with it |
| `--check` has no gate entry | agy | Boundary: the audit test performs the same comparison inside gate core-615 |
| P5 should read the full pytest XML, since the 25-entry listing can omit a test | codex | Adopted for P5 |
| Determinism across platforms is shown on one host | codex | Boundary: srepr orders sums through `as_ordered_terms` and products through `as_ordered_factors`, and the values hold no floats, sets or Dummy symbols (agy's inspection); a hosted runner that writes other text fails the audit test |

After the fixes, at the copy of sha256 `0b85e30562391a80fb556cff865e714768d65f6f2805b2f4399d89f1f2f3bea3`: `--out` equal under two hash seeds, `--check` and `--self-test` (also `-O`) pass, mypy and ruff clean, 61 passed in one process with no marker filter, 41 unmarked under `-n 4` in 5.75 s (slowest call 3.14 s).

### Second pass

The pair read `git diff 5d43e9927 52066d403` and the receipts.

| Finding | Reader | Disposition |
|---|---|---|
| `Derivative(Symbol('x'), Symbol('x'))` reads `free_symbols` through `getattr` and imports `sympy.tensor.array`, so "no attribute access or import" is false as worded | codex | Refuted as an input-controlled path: the import and attribute are fixed inside SymPy and no input text selects them; the claim now reads "no input selects code". The parser was tightened anyway: `Function` takes one name and nothing else, and only `Symbol` takes keywords, from a fixed assumption set |
| `Function` copies unrecognized keywords into the class it builds and takes further bases positionally | codex, agy | Fixed by the same rule, and the name must be a string (a third read found `Function(Symbol('f', real=True))` accepted before that check); the self-test refuses `Function('f', ())`, `Function('f', real=True)`, `Function(Symbol('f', real=True))` and `Symbol('y', __class__=True)` |
| An added top-level field passes `decode` | codex, agy | Fixed: `decode` requires the four fields exactly; row `added-field`; a `decode` without the check fails it |
| The bracket comments cite 4.35 s without a platform; the determinism row misnames SymPy's ordering | codex | Fixed |
| The receipts cite a run at d2d4e3b01 that the record lacks; "rewritten at the final revision" misplaces them | agy | Fixed: the a553ccf0a receipts named the 270.1 s run of 52066d403 as a run at the merge d2d4e3b01; the receipts at the final head cite a run at that head, recorded below |
| The index row names the Advisor before the Advisor ran | agy | Boundary: the Advisor reads before the merge, and the record gains its row then |

### Free-model reads of this change's neighbors

opencode iceman-contributor-free, deepseek-v4.1-flash-free and mimo-v2.6-flash-free read the same brief as the first two free readers; nemotron-3.5-super-vl-free failed ("Failed to execute statement").

| Finding | Reader | Disposition |
|---|---|---|
| Every stand-in zero winds positively, so `abs()` on the winding passes | deepseek | Fixed: row `pole-inside` (order -1, count -1); the absolute-value mutant fails it |
| The couplings rows hold no monomial above degree 2, so `i == 2` in place of `i >= 2` passes | iceman | Fixed: row `higher-order` expects (1, 2) and (3, 0); that mutant fails it |
| `validate` of `scripts/cataldo_stability_continuation.py` bounds `max_phase_step` for `end_counts` alone; `brackets` and `wide_count_at_last_anchor` check counts only | mimo | Boundary, carried to a work row: `continuation.json` `brackets[0]` (C = 105/32) reads count 1 with steps 1.56 and 1.58 rad at 800 and 1600 points and `min_normalized_w` 2.0e-5, since its root lies about 5.6e-10 above a lower side sampled every 2.5e-6. Both steps sit below pi, so the unwrapped winding is unambiguous and the count stands; the record's guard of 1 rad does not certify it |
| `min_normalized_w` is read by no test or `validate` | deepseek | Boundary: the same work row |
| The StiffSlope counterpart reads C = 0 and 2 alone | mimo, deepseek | Boundary, as in the first reads |

After these fixes, at ec6d7349b: `--check`, `--self-test` (also `-O`), mypy and ruff pass; 64 passed in one process with no marker filter (268.8 s); 44 unmarked under `-n 4` in 5.84 s. At a553ccf0a itself: 61 passed (250.0 s) and `tests/ci` 231 passed.

### Third read

agy gemini-4-neon-medium read `git diff a553ccf0a 3df943e8f`: `Function(Symbol('f', real=True))` passed the parser (fixed in 671ed0351: the name must be a string, and a parser without that check fails the self-test); `decode` raised `TypeError` on a JSON list (fixed: it requires an object, test `test_decode_refuses_a_copy_that_is_no_object`); two record rows above were inaccurate (fixed). The three new rows and the seven receipt digests at ec6d7349b held.

On a clean checkout of the code of 671ed0351 on the workstation: `--check` matches, the self-test passes, and the five test files pass 65 of 65 in one process with no marker filter (231.8 s). After the free-model fixes, a clean checkout of df90d9f9c gives the same, in 231.0 s; the plan receipts cite that run, one per step, replacing the receipts of a553ccf0a, 3df943e8f and 36f253269.

### Free-model reads of this pull request

opencode muse-ember-1.1-free, deepseek-v4.1-flash-free and subq-savant-1.4-free read the diff against main at 36f253269 on one brief of four claims (parser, `decode`, row strength, record accuracy). The shell was denied to each, so each read files only. All three hold claims 1 and 3.

| Finding | Reader | Disposition |
|---|---|---|
| A value edited together with a recomputed `reduction_sha256` decodes | muse, deepseek, subq | Boundary, as recorded under the review of the pull request: the digest catches an accidental edit, and the audit test catches a consistent one |
| `decode` raises `TypeError` or `AttributeError` on a `reduction` that is no object of strings | muse, deepseek | Fixed: `decode` requires an object of strings; a `decode` without the check fails `test_decode_refuses_a_copy_that_is_no_object` |
| The couplings comment gives 3.8 s with no platform, against the timing-comments row above | muse, deepseek | Fixed: it names the workstation and the measured range 3.8 s to 4.35 s |
| "Digest-pinned" has no pin outside the copy | deepseek | Refuted: the plan receipts of `radial-stability` bind `scripts/cataldo_wormhole_stability.py` by sha256 |
| `decode` keeps no srepr round trip, so `Integer(True)` decodes as `Integer(1)` under a consistent digest | subq | Boundary: a consistent edit, which the audit test catches |
| `@cache` hands one mutable dict to every test of a worker | subq | Boundary: the live `generic_reduction` is `lru_cache`d with the same sharing |
| The autouse fixture also covers a future audit test of those files | subq | Boundary, as recorded above |
| Missing or added reduction keys decode | muse | Boundary: `test_stored_copy_holds_the_reduction_keys_and_its_time_coefficient` checks the keys, and the audit test the whole text |

### Hosted round

One hosted Codex round on e302f0fc5 (requested by `scripts/codex_review_request.sh 1277`): "Didn't find any major issues", `has_any_findings` false, no review thread. All ten jobs of workflow run 49149587165 passed on that head.

### Advisor

The `advisor` tool read the whole session last, after the third read. It found the plan holding superseded receipts and a receipt bound to a run on an overlay (fixed: one receipt per step from the clean run), P5 unread (read above), the work row this record names not yet written (written in the infrastructure ledger) and the pull-request body describing the first head (rewritten). It found no defect in the mechanism.

## Gate seconds of the pinned self-test

`core-cataldo-wormhole-stability-self-test` declared 35.0 s and took 592.5 s through `ci/run_gates.py`, which gives one worker to a gate that names none. With `"workers": "all"` it passes in 180.6 s through `sh ci/runner_image.sh` and `ci/run_gates.py --gates` on the compute workstation (32 slots, numeric stack AVX-512 with OpenBLAS SkylakeX), and the entry declares that value. `ci/premerge_gates.py` selects gates of at most 5 s by default, so the selection is unchanged.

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
