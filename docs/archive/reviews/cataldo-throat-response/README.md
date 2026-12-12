# Review of the throat-response record

The change adds the [throat-response record](../../../evidence/cataldo-throat-response/README.md): item E5, a radial
stiffness C/r^5 on the slope closure of the omega = 3 throat, and item E6, matched shells. A
[prediction record](../../../evidence/cataldo-throat-response/prediction.md) was committed before the script existed.
The tier is T3: the change is over 300 lines, carries hard numerics and changes a plan receipt.

The standing pair read [one brief](brief.md) on head d874ba204:

- `codex` (gpt-6.2-sol, high, read-only sandbox, connected apps, plugins and every MCP server off);
- `agy` (`gemini-4-neon-high`, sandboxed).

Both were limited to reading and hand algebra, and both runs ended with status 0. The orchestrator ran the computations
they requested on the compute workstation.

## Findings and dispositions

The 29 items of the two reports and their requests:

- 21 fixed;
- 3 fixed as wording;
- 3 boundaries;
- 2 holding with no change.

An interim Advisor read before the readers decision added four items, all fixed.

| # | Source | Finding | Disposition |
|---|---|---|---|
| 1 | codex 1, agy 1 | StiffSlope linearity and table refresh hold | holds; no change |
| 2 | codex 2, agy 2.3 | the walk checks no branch identity | survives as wording: "successive seeded solves"; axis sign changes stay 1 per row (the further read removed a clause about the exploratory spectrum, H8) |
| 3 | codex 2 | the seed advances before the acceptance gate | fixed: the walk stops at the first failed row, before reseeding |
| 4 | codex 2, agy 2.2 | `max(distance)` masks NaN; `min(reals) <= 0` and a zero divisor pass | fixed: `accepted()` requires finite values, every variant above the floor, then agreement; self-test mutants for NaN, a negative variant, a split and a large residual |
| 5 | codex 2, agy 2.2 | the normalized matching residual is discarded | fixed: `RESIDUAL_MAX = 1e-4`, the bound of the continuation script |
| 6 | agy 2.1 | `REFERENCE_VARIANT` unused | fixed: removed |
| 7 | codex 3, agy 3.3 | the axis scan misses double crossings, touching zeros, (0, 0.001), s^2 > 3 and non-integer C | survives as wording: the field is `axis_sign_changes`; claims name the integer grid; exact zeros count |
| 8 | codex 3, agy 3.1 | the slope run never evaluates W(0; C), so a null C* means an unattempted search | fixed: `w0_sign` recorded at every C, outer radius 400 |
| 9 | codex 3, agy 3.2 | W(0) is complex on the slope closure from a negative robin discriminant | confirmed on the workstation: l^2 (gamma^2 - 4 beta) = -4.03, -1.95 at C = 0, 1 (predicted -4, -1.94), sign change between C = 1.88 and 1.89 (predicted 1.8885); recorded in README, test and plan next action |
| 10 | codex 4, agy 4.1 | S1 false is stronger than the search; S4 compares the real mode with the pair prediction; "fastest mode" is unsupported | fixed: S1 scoped to the tracked branch at the integer C and requires C* above 3.277; S4 untested; the C = 10 time is an observation; "fastest" removed |
| 11 | codex 4 | S2 ignores C* and accepts a truncated prefix | fixed: S2 reads rows below C* and requires the full grid; self-test mutant for a truncated branch |
| 12 | codex 4 | the 0.005 Im edge is called the predicted box | fixed: named as a deviation from `0 < Im(s^2)` |
| 13 | agy 4.2, agy other 6 | KeyError on a split C = 10 or C = 0 row | fixed: S4 untested; `validate_e5` reads `.get("growth_time")` |
| 14 | codex 5, agy 5 | E6 algebra and closed forms hold | holds; no change |
| 15 | codex 6 | `validate_e6` accepts the shell-drop mutant; README says "refused" | fixed as wording: T1 and T2 are recorded predictions, so the self-test detects the mutant through them; README says "detected" |
| 16 | codex 7, agy 7 | README, note, index and plan receipt promote sampled statements to the interval; E6 signed comparisons | fixed in all four; E6 reads "in magnitude" |
| 17 | codex 7 | the test description overstates: M_t is not checked independently | fixed: the test checks bare, family A and family B M_t against closed forms in `math.log` |
| 18 | codex 8, agy 8 | the E6 radii loop is serial | fixed: `e6_row` maps the seven radii through `ordered_map` |
| 19 | codex 8, agy 8 | the two outer conditions solve serially inside one task | boundary: they share one solver because its tables cost several times one root; the pool maps the four radius and start variants |
| 20 | agy 8 | the four self-test `e6_record` builds are serial | boundary: each build fans out its radii through the pool, so a nested pool is avoided; self-test 16 s |
| 21 | codex other, agy other 1 | the threshold can publish after cap exhaustion | fixed: `require` on a closed 1e-7 bracket; width and steps returned. Width is not written, since the require bounds it; no self-test mutant, since the threshold needs solver runs |
| 22 | codex other | the exploratory scan restarts from the C = 0 seed and can follow a failed row | fixed: seeded from the C = 10 root; the walk stops at a failed row (C = 30 now stops it) |
| 23 | agy 6 | the self-test never checks S2 true on the good input | fixed |
| 24 | agy other 3 | StiffSlope builds the slope tables twice | boundary: avoiding it would change the pinned producer, whose sha256 a plan receipt holds; cost included in the 304 s replay |
| 25 | agy other 4 | an exact zero counts as two sign changes | fixed |
| 26 | agy other 5 | `decimal()` inherits the ambient rounding mode | fixed: `ROUND_HALF_EVEN` set in the local context |
| 27 | agy 7 | PR body unsettled | fixed with the push: the PR body restates the scoped outcomes |
| 28 | codex requests | W(0) discriminant diagnostic; pr_checks with a 10 s call budget; pinned producer digest | run: see 9; pr_checks exit 0, 8 passed; producer 5677bc2f matches |
| 29 | agy request | the finite-difference spectrum at n = 600 and 1200 per C | run, exploratory, with an isotropic calibration that finds the known C = 10 pair; README "Not done" |

Validation at 1bb59e811 on the workstation: pinned ruff and mypy clean; self-test PASS under -W error and -O;
`--out` 305 s and `--check` PASS in 304 s (response.json 8c849873...); plan tracker 150 records; links resolve;
tests/ci 231 passed; the throat tests 8 passed.

## Interim Advisor read (before the readers decision; not the last review)

| # | Finding | Disposition |
|---|---|---|
| A1 | the exploratory spectrum paragraph has no producer in the tree | fixed in 4fef9fac3: `--explore-spectrum` runs `spectrum_probe`; the README names the command |
| A2 | the calibration is reported selectively; one map scale | fixed in 4fef9fac3: both map scales; isotropic C = 4 near-real candidate reported beside the C = 10 pair |
| A3 | `--check` never ran at a committed head | fixed: `--check` PASS at 4fef9fac3 in 320 s; PR body attribution corrected |
| A4 | S1 = false rests on `neutral_c is None` | fixed in 4fef9fac3: `validate_e5` requires W(0; 3) and W(0; 6) to share a sign when no neutral C is found; self-test mutant; record bytes unchanged (8c849873...) |

## Further readers (head 2187e2257)

The owner added further readers on 2026-12-12. They read [one brief](brief-further.md), with the reconciliation
above, so a repeated finding counted only where it showed a disposition wrong.

- `grok` (grok-4.7, high): the working directory was the worktree, MCP calls were refused and subagents were off.
  A first launch with an extra directory failed ("additionalDirectories is not supported"), so the rerun read the
  repository guides alone.
- `opencode` on `opencode-go/muse-ember-1.1-free`: a read-only permission block, no MCP servers. Its shell refused
  every command after the first, so it read files only.
- `opencode` on `opencode-go/glm-5.4`: not run. The allowance gate refused it, with the monthly window at 83
  percent against a ceiling of 79.

The repairs land in 3d614a16a. Of 17 items: 12 fixed, 3 holding, 2 boundaries.

| # | Source | Finding | Disposition |
|---|---|---|---|
| H1 | grok 1, muse 1 | a non-finite or zero W(0) reads as the sign -1, so the A4 gate passes it | fixed: `start_sign()` refuses a non-finite value and returns 0 at an exact zero, which `validate_e5` refuses; self-test cases for both |
| H2 | muse 1 | `accepted()` admits a negative distance or residual | fixed: both must be non-negative; self-test mutants |
| H3 | muse 5.1 | the README says the test recomputes every E6 value; `B_t_against_bare` is unchecked | fixed: the test derives it from the family B and bare `M_t` |
| H4 | muse 5.2, other 1 | the README reports a box winding count with no producer in the script | fixed as wording: the README says the script retains no producer for it |
| H5 | muse 5.3 | "the throat grows at least that fast" goes past the record | fixed: the C = 10 e-folding time 0.7755 stands as an observation |
| H6 | grok 5.1 | "s^2 >= 1.663" is stronger than the shared string | fixed: the README quotes the strings 2.2197 to 1.663 |
| H7 | grok 5.2 | "within 4e-4 of the tracked s^2" compares with a value the record does not hold | fixed: the README quotes 1.6626 and 1.6622 beside the string 1.663 |
| H8 | grok 5.3, grok 4 | measured discriminant digits and a spectrum clause appear where the record holds neither | fixed: the README gives the formula values -4 and -1.9375 and the stored `w0_sign`; the measured digits stay in row 9; row 2 loses its spectrum clause |
| H9 | muse other 3 | the axis observation names no outer condition or throat start | fixed: robin, throat start 1e-6 |
| H10 | muse other 4 | `validate_e6` requires the controls alone | fixed: it requires every check, and the self-test refuses the shell-drop mutant through it |
| H11 | muse other 5 | the C = 0 table test compares `at_nodes` only | fixed: `at_mids` too |
| H12 | muse other 6, 7 | the spectrum probe's real and pair thresholds are unstated; the floor reads "above" where the code admits equality | fixed: both stated |
| H13 | grok 2, muse 2 | S1 = false as scoped | holds |
| H14 | grok 3, muse 3 | the E6 algebra, the shell terms and the Poisson-Visser control | holds |
| H15 | grok 4, muse 4 | the spectrum probe is exploratory everywhere and decides no verdict | holds |
| H16 | grok 6 | the slope and isotropic searches run one after the other | boundary: each step maps its variants through `ordered_map`, and a worker cannot open a pool; a lockstep walk of both closures would pool their variants together, an efficiency change with no effect on the record (`--check` 328 s) |
| H17 | grok other, muse 6 | the threshold rebuilds the shooting tables at every step; the pinned producer digest was unread | boundary: cost only, the class of row 24. Run: `git diff origin/main...HEAD` is empty for the pinned producer, and its sha256 begins 5677bc2f |

Both readers named the private workspace repository in the archived brief by the name the public `AGENTS.md`
already uses; no private text entered a tracked file.

grok read while the repairs were being written and reported against the committed head 2187e2257.

Validation of the tree committed as 3d614a16a, on the workstation: pinned ruff, ruff format and mypy clean; the 8
throat tests pass; self-test PASS under -W error and -O; `--check` PASS in 328 s, with response.json unchanged
(8c849873...); links resolve.

## Advisor (last local review, head bf6b464bd)

The Advisor read the further readers' findings and their dispositions against the source.

| # | Finding | Disposition |
|---|---|---|
| A5 | the 328 s `--check` ran on a patched tree before the last README edits, and the final verify at bf6b464bd skipped it | fixed: `--check` PASS at b0790008e in 314 s, response.json unchanged (8c849873...) |
| A6 | the further readers' dispositions | holds: H16 stands as a boundary |
| A7 | the two pull requests both edit `docs/notes/topics/flagship-derivations.md` and conflict there | fixed by order: this one merges first, and the stability verdicts branch merges `main` and reruns its checks before its hosted round |

## Hosted Codex round (head c0c165e51)

| # | Finding | Disposition |
|---|---|---|
| C1 | `test_e6_controls_and_closed_forms_hold` compared a recomputed E6 section with the retained `response.json`, a replay of the record in the unmarked suite that every workflow runs (`AGENTS.md`, record bytes) | fixed in 0c9c9f7bc: the comparison leaves the test; the closed-form tests keep checking each value, and `--check` compares the record |
| C2 | the record holds no CPU model, NumPy dispatch targets or OpenBLAS cores, so a replay cannot be routed by platform (`ci/AGENTS.md`, platform routing) | fixed in d9385bb11: `--out` writes `response.platform.json` in the fields of the gate runner's numeric stack, and a byte mismatch prints it beside the running platform; the workstation run that wrote it reproduced sha256 8c849873... in 305 s |

The platform helper `scripts/numeric_platform.py` is new and shared, so the stability verdicts record takes the same
file once this branch merges.

## Test-budget follow-up (separate pull request)

**Failure.** The hosted `tests (scripts)` lane of the stability-verdicts pull request failed on
`test_e6_mutants_fail_their_checks`: 28.80 s against a 19.0 s per-call budget (19.95 s on this record's head before
its merge). Under `pytest -n auto --dist loadgroup` the test can run on a worker that never built the module fixture,
so its three full-record mutant builds paid the sympy cold start, about 8 s on the workstation. A four-CPU comparison of
the old test and a pool-free variant (8.0 s against 8.6 s) ruled out pool start-up as the cost.

**Repair on `main` (#1259).** Another change, merged first, parametrized the three cases and runs each `flip`, `drop` or
`shell_terms` switch through `e6_record` at one witness radius, 13.0 s to 20.1 s per case on hosted runners.

**This pull request, after its merge with `main`.** The owner chose to rework it for the 3 s rule of
`ci/layout-and-gates.md` ("Behavioral suite"), and the merge keeps both contributions:

- #1259's parametrized cases carry `pytest.mark.audit`; gate core-615 runs them with every audit node no other gate
  names, and the self-test gate runs all three mutants over the full record.
- An unmarked counterpart, `test_e6_identities_fail_on_their_mutants`, checks each mutant as a pair on the smallest input
  that carries it: the Poisson-Visser density with the shell normal reversed, Cataldo conservation without the Phi'^2
  term, and the family A M_r closed form at one shell radius without the shell terms. It takes the exterior bulk budget
  in closed form, -4/(3a), and runs in 0.34 s cold; the rows test keeps checking the integral.
- The counterpart restates the check expressions of `e6_checks` and `e6_row` and calls only their building blocks
  (`curvature`, `shell`, `matter`, `measures`, `close`). A change to those check expressions, or to the switch wiring
  of `e6_parts`, reaches the audit test and the self-test gate, not the counterpart.

**The remaining slow tests.** The rework also meant to move `test_stiffslope_at_zero_is_the_slope_closure` and
`test_stiffness_enters_linearly_apart_from_beta`, and its falsifier came true. The first closure build
(the first `_lambdas` call; a measurement has yet to split its cost) takes 4.3 s cold on every xdist worker, and each shooting table costs 1.1 s to
1.2 s whatever `l_out` is, so a counterpart that keeps its real-closure check needs 4.3 s to 6.6 s. The owner directed
landing the mutant synthesis and resolving that cost as its own decomposed work.

| Reader | Finding | Disposition |
|---|---|---|
| `agy` (Neon low) | not run: quota | the owner's Neon-out ladder: `opencode` on muse-ember, then `agy` on claude-sonnet-5-5-high for the merged diff |
| muse-ember | claims 1, 2, 4 and 5 hold | holds |
| muse-ember | claim 3 fails: the self-test gate runs on demand, so moving the test to audit left the shell-terms mutant without pull-request coverage | survives; fixed: the counterpart covers it at one radius |
| Advisor | verify at the pushed head; read what runs an audit test; the pairs reach the building blocks, not the switches | fixed: verified at each head; `ci/layout-and-gates.md` names gate core-615; the switch scope is stated above |
| Advisor | the stiffslope and stiffness tests take about 5 s each on the workstation, over the 3 s rule, under the hosted budget | carried into the owner's rework decision above |
| Codex (head 516b4cd72) | the counterpart's independent symbolic cases ran in serial loops, where `AGENTS.md` routes every loop over independent items through `parallel.py` | fixed in d360ec85c: the six cases map through `ordered_map`, serial under the suite's `GOROROBA_WORKERS=1` |
| `agy` sonnet-high and muse-ember (merged diff) | claims 1 to 4 hold; muse: claim 5 holds, no other defect | holds |
| `agy` sonnet-high | the record did not say the counterpart restates the check expressions | survives; fixed: the third bullet above |
| `agy` sonnet-high | the record carried account quota detail, two timing figures, and a pre-merge paragraph the merge made stale | survives; fixed: this section is rewritten for the merged state |
| `agy` sonnet-high | the counterpart's failure message printed booleans alone | survives; fixed: it names each pair's function and argument |
| `agy` sonnet-high | mypy unchecked for the heterogeneous `IDENTITY_PAIRS` | refuted: pinned mypy runs clean on the file |
| Advisor (head a1b83c7f1) | the synthesis holds; the 4.3 s figure timed the first `_lambdas` call, not `generic_reduction` alone | fixed: the sentence names the first closure build until a measurement splits it |
| Codex (head c9d872135, second round on the owner's rework decision) | none | holds |

## Test-budget resolution (separate pull request)

The hosted `tests (scripts)` job of workflow run 49032124959, at the follow-up's final head 10bfc361c (merged as
822e47d9e), listed three unmarked throat costs near the 28.5 s failure line (1.5 times the 19.0 s per-call budget): `test_stiffness_enters_linearly_apart_from_beta` 21.73 s,
`test_stiffslope_at_zero_is_the_slope_closure` 21.25 s, and the e6 fixture setup 21.00 s. A cProfile split on four pinned workstation CPUs named two sources:

- the generic reduction (`cws.generic_reduction`, differentiation-bound) takes 3.79 s of the first closure build's
  4.3 s, and `_background_lambdas` keeps it only in process memory;
- `volume` spent 2.19 s and 1.56 s on the two tangential integrals in sympy's Meijer G route, where
  `integrate(..., meijerg=False)` returns the identical value in 0.05 s (sympy 1.14.0, x86-64).

The profile tested a prediction recorded before it ran. P1 (over 70 percent of the first closure build inside the
generic reduction) held at 89 percent; P2 (over 60 percent of the first `e6_parts` inside `sympy.integrate`) held at
92 percent; P3 (in-process caches alone) held: `functools.lru_cache` and `functools.cache`, no file cache. The 3 s rule
names the build host; the timings below are the workstation's, where the slowest unmarked throat cost, the 0.96 s e6
setup, leaves a margin of about 3.

Mechanisms:

- `volume` integrates with `meijerg=False`. `--check` reproduces `response.json` byte for byte and the self-test
  passes, so the record and its `require` set are unchanged; the e6 fixture setup drops from 4.8 s to 0.87 s to 0.96 s cold.
- `test_stiffness_enters_linearly_apart_from_beta` and `test_stiffslope_at_zero_is_the_slope_closure` carry
  `pytest.mark.audit`; gate core-615 runs them, and the self-test gate checks `couplings()` on the generic reduction.
- `test_couplings_flags_stiffness_products` runs `couplings()` on stand-in expressions in stand-in symbols.
- `test_stiffslope_adds_the_stiff_difference_to_the_slope_closure` builds `StiffSlope` on stand-in closures that are
  nonzero at C = 0 and carry their own weight. At C = 0 the stiff difference cancels, so its tables equal the slope
  closure's; at C = 2 its tables and `c0z` equal those rebuilt independently from the slope coefficients moved by the
  difference, with the slope weight. The real-closure table equality and the root within 1e-5 stay with the audit
  test.

Prediction, recorded before the branch run:

> Prediction recorded 2026-12-12T22:18:09.150Z for the throat test-budget resolution (main 822e47d9e).
>
> Exploratory evidence already seen: volume with meijerg=False gave e6 fixture setup 0.87 s (from 4.8 s) on 4 workstation CPUs and --check PASS.
>
> D1 volume meijerg=False: --check PASS at the branch head; self-test PASS; hosted tests (scripts) e6 fixture setup under 6 s (21.00 s at 10bfc361c).
>
> D2 couplings counterpart on stand-in symbols: under 0.1 s cold on 4 workstation CPUs; fails if the classifier drops the (1, 1) or (2, 0) monomial.
>
> D3 StiffSlope counterpart on stand-in closures: under 1 s cold on 4 workstation CPUs; fails on the mutants "f + a" (composition without the C = 0 subtraction) and a "stiff:0" base closure.
>
> Hosted: neither counterpart reaches the --durations listing; the slowest unmarked throat test under 6 s.
>
> Against: a counterpart over 3 s on the workstation, a mutant that passes, a --check FAIL, or a hosted throat test over 6 s.

Measured on four pinned workstation CPUs, each row at the head it names:

| Check | Result |
|---|---|
| unmarked throat file, `-n 4 --dist loadgroup`, cold, at 07d653d86 and 7a2f32613 | 8 passed in 2.44 s to 3.82 s (about 15 s before) |
| `ci/pr_checks.sh tests` on the throat file at 67fb0d3be | exit 0, 10 passed in 3.47 s |
| e6 fixture setup, at 07d653d86 and 7a2f32613 | 0.87 s to 0.96 s (4.8 s before) |
| stiffslope counterpart | 0.02 s to 0.03 s; the couplings counterpart falls below the 0.005 s listing |
| stiffslope mutants at 7a2f32613: `f + a` composition; `stiff:0` base closure; tables left unrebuilt; the stiff closure's weight; `c0z` from the slope closure | each fails the counterpart |
| couplings mutants at 67fb0d3be: the rule without i, j >= 1; the rule without i >= 2 | each fails its parametrize row |
| `-m audit` | 5 passed |
| self-test, plain and `-O` | PASS; 8 s, against 15 s on `main` |
| `--check` at 07d653d86 | PASS in 314 s |
| `ci/run_gates.py --gates core-cataldo-throat-response-self-test,core-cataldo-throat-response-check` at 7a2f32613 | PASS, 7.7 s and 315.7 s |
| the whole file in one process with no marker filter, as gate core-615 runs it | 13 passed at 7a2f32613; 15 at 67fb0d3be |

Hosted, workflow run 49036235937 at a772c1392: no throat test reaches the 25-entry duration listing of either scripts
job. On `tests (scripts)` (x64) the smallest listed entry is 7.46 s, so each throat test takes under 7.46 s (21.00 s
to 21.73 s before); the listing cannot settle the predicted 6 s bound there. On `arm (macos-26, scripts)` the smallest
listed entry is 4.80 s, inside it. The slowest x64 entry, `test_cataldo_stability_continuation` at 24.38 s, lies
outside this change.

A stored copy of the generic reduction was measured and set aside. Its `srepr` text is 342,929 bytes (4,838
gzipped), it loads in 0.14 s, and it brings the real stiffness check to 0.75 s. It would add a fixture and an
equality guard against the live reduction, and the full stiffslope test would still take about 4 s, since the slope
closure's lambdas (1.21 s) and two shooting tables (1.1 s each) remain.

| Reader | Finding | Disposition |
|---|---|---|
| `agy` (Neon) | not run (unavailable) | the owner's Neon-out ladder: `agy` on claude-sonnet-5-5-high and `opencode` on muse-ember |
| `agy` sonnet-high, muse-ember | claims 1, 2 and 4 hold; muse: claims 3 and 5 hold | holds |
| `agy` sonnet-high | claim 3: at C = 2 the counterpart read only the coefficients, so unrebuilt tables or a swapped weight passed | survives; fixed: the stiff stand-ins carry their own weight, the C = 2 tables and `c0z` are compared with an independent rebuild, and the two mutants fail |
| `agy` sonnet-high | "merged head" named a pull-request head | survives; fixed: the head and the merge commit are both named |
| `agy` sonnet-high | the hosted figures carried no source | survives; fixed: the workflow run is named; the profile figures are workstation measurements, so labeled |
| `agy` sonnet-high, muse-ember | the hosted half of the prediction has no measured row | survives; the row follows the hosted run of this branch |
| muse-ember | the 0.88 s setup read as a point value beside the 0.88 s to 0.96 s range | survives; fixed: the range |
| `agy` sonnet-high | the `seconds` estimates of the self-test (16.0) and `--check` (304.0) gates may be stale | boundary: the self-test fell to 8 s and `--check` read 314 s, within the spread of the earlier workstation runs (`--check` 341 s at 03de57a19, `--out` 305 s), so both estimates still hold as costs within reach |
| `codex` (medium, T2 reviewer) | claims 1, 2 and 4 hold | holds |
| `codex` | claim 3: a base closure switched only for C > 2 passes both counterpart cases | boundary: true, since two sample values of C cannot see a branch on C; the retained E5 sweep builds `StiffSlope` at each grid C, so `--check`, which runs on demand, catches such a change byte for byte |
| `codex` | claim 5: account state in the agy row, and the 341 s spread figure had no named run | survives; fixed: the row reads "unavailable", and both runs are named |
| `codex` | the classifier cases differ in kind and sat in one node, where `ci/layout-and-gates.md` asks for parametrize rows | survives; fixed: three rows, `linear`, `product` and `square` |
| Advisor (head 7a2f32613) | re-read the tier uncut (T2 at 123 lines); run the file unfiltered in one process; give the comment its platform; name the gates that ran; give the first prediction's outcomes | fixed: the `codex` reader ran; the rows above; the comment names sympy 1.14.0 on x86-64 |
| Advisor (head 67fb0d3be) | the `codex` claim 3 row is a boundary, not a refutation; the measured table spans three heads; two PR-body lines are stale | fixed: the row, a head per table row, and the body |
| Codex (head a772c1392) | none | holds |
