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
| 2 | codex 2, agy 2.3 | the walk checks no branch identity | survives as wording: "successive seeded solves"; axis sign changes stay 1 per row; the exploratory FD spectrum gives one positive real eigenvalue matching every row |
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
