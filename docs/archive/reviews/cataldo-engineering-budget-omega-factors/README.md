# Review of the proper-volume and affine factors at general omega

The change extends the [engineering budget record](../../../evidence/cataldo-engineering-budget/README.md) with the
closed forms of the proper-volume factor `F(omega)` and the affine factor `A(omega)` on omega > 0 and omega < -1,
their ball quadratures at seven values of omega, the tie of `A` to the source metric and a fourth mutant, after a
[prediction record](../../../evidence/cataldo-engineering-budget/prediction-omega-factors.md) committed before the
first run. Its tier is T3: the tier script reads more than 300 changed lines and reports the test file as pinned by
sha256, a digest the plan receipt of the earlier step holds. The standing pair read [one brief](brief.md) on head
a2603acb6: `codex` (gpt-6.2-sol, high, read-only sandbox, connected apps and plugins off) and `agy`
(`gemini-4-neon-high`), both limited to reading and to hand algebra; both run scripts ended with status 0. Commits
95ffff7fb and d98649fd4 hold the repair. `agy` then read the repair alone under a [second brief](brief-fixes.md) on
head d98649fd4, again with status 0, and commits 443e5552a, 64e4f50cc and fedcb984b answer that pass.

Both reviewers confirmed by hand the two branches of `F`, Euler's integral for `A` with its conditions on both
branches, the normalization of the affine integral against the retained omega = 3 integral, the six exact values and
all 21 sample strings. No item moved a sample string; the record changed in one line, the text of its bound.

## Findings and dispositions

Thirteen ranked findings of the first round (seven from codex, six from agy), the statements both reports make under
the brief's questions, and the eight findings of the second pass map onto 31 items: 23 fixed, 6 boundaries, 1
erratum and 1 refuted.

| # | Finding | Reader | Verdict |
|---|---|---|---|
| 1 | The certificate of `F` checked a derivative and a sign and evaluated neither end, and `proper_closed` spelled the upper end separately, so a form such as `-2 sqrt(omega) acos(t/sqrt(omega + 1))` passed the certificate | codex 1, agy 2 | Fixed in 95ffff7fb: one expression, `proper_primitive`, serves the certificate and the closed form; the certificate requires the value 0 at `t = 0`; `ball` evaluates asin, asinh and log; a branch parameter `s > 0` with omega = `-(1 + s)` keeps every root real on omega < -1 |
| 2 | The boundary requirement of the affine reduction could not fail, since SymPy collapses `0 * x`, and `expand_log(force=True)` hid the branch condition; at omega = -1 the boundary term tends to 1 | agy 1 | Fixed: the reduction differentiates the expression directly, the bracket `1 + u/omega` must be positive at `u = 1` on each branch, and the README and row E4 of the note name the branches. Item 29 removes the requirement at `u = 0` |
| 3 | The exponent of `A` entered at the samples alone, so `omega/2` plus the product of `omega - s` over the samples passed; each quadrature was compared with the Euler ball and never with the other | codex 2 | Fixed: `validate_factors` requires the exponent to equal half the lapse exponent plus one half for symbolic omega, after the sample rows so that the held exponent still fails by its sample; the source quadrature lies within 1e-60 of the quadrature of `A`; a test carries codex's mutant |
| 4 | The verdict of the fourth mutant on the pooled path of `ordered_map` was argued and not run, since seven items run serially | codex 3 | Boundary, measured: with four workers and the threshold set to one item the mutant is rejected by "affine factor at omega = -2" and the seven rows equal the serial rows; the test configuration of the repository runs `ordered_map` serially, so the pooled path has no bounded test |
| 5 | Two test loops over independent items ran serially | codex 3, agy 6 | Fixed: the float recomputation and the 21 lapse comparisons map through `ordered_map` |
| 6 | The tests admitted a wrong last digit and malformed samples: a 6e-6 window, a literal fixture without omega = -3/2, 1/2 and 5 and without any product, rows keyed into a dictionary, a NaN | codex 4, agy 3 | Fixed: all 21 strings are literals compared as one ordered list, and the float path is compared at the printed digits. Item 27 holds the margin |
| 7 | No test reached the domain guard of `affine_closed`, the source-integral requirement, the refusal of `ball_decimal`, or the width of the 1e-60 window | agy 3 | Fixed: one test each; the window test separates 1e-61 from 1e-59 |
| 8 | `agrees` tested the real projection, and a non-finite end reached a conversion before the named requirement | codex 5 | Fixed: non-finite enclosures and imaginary parts as wide as the window are refused. Item 25 tightens the imaginary part |
| 9 | `validate` and `render` each ran the 21 quadratures, and the mutant test ran the full validation once per case | codex 5, agy 4 | Fixed: `validate` returns the rows and `render` reads them; the mutant test reads the module fixture. Measured on x86-64 under a load average of 32: 37 tests in 5.2 s, the slowest setup 0.86 s and the slowest call 0.47 s |
| 10 | Six sentences of the README read wider or other than their checks: the bracket on `-1 <= omega <= 0`, "held as a SymPy expression", "retained float" for values computed when called, "the four comparisons", `pi^2/8` attributed to `A(1)`, "six digits" against a four-digit table | codex 6, agy 6 | Fixed in d98649fd4 |
| 11 | A test comment claimed the exponent omega fails at omega = 1 alone | agy 5 | Fixed: the exponent omega multiplies the lapse by its base at every point |
| 12 | The prediction says "the integrand is 1" at omega = -1 beside the integrand in `t`, which is `2 t` | agy 6 | Erratum: the prediction keeps its bytes, and the README states the correction under its outcome table |
| 13 | A variable named the hypergeometric value a series at an argument beyond the radius of the series | agy 6 | Fixed: renamed |
| 14 | The sample values had three homes, and a comment narrated the code under it | codex 7 | Fixed: the outcome rows point at the sample block of the record, and the comment is gone. The result cell of row E4 keeps its statements with their evidence tags, as every row of that table does |
| 15 | The plan receipt of the earlier step lists `F` and `A` away from omega = 3 as open | codex 7, agy | Fixed: a successor receipt lands with this record |
| 16 | The product bound was a comparison of balls at five samples; `F > 2/sqrt(1 + 1/omega)` proves it at every positive omega | codex, agy | Fixed: two identities give the floor `1/2 + 1/(2 omega)`, and item 22 keeps the samples above it |
| 17 | The retained code holds the affine integral at omega = 3 alone; the cheapest stronger tie integrates the float lapse, stress and shape function | codex, agy | Fixed: the bounded tests integrate `2 e^(-phi) (rho + p_r) dr/sqrt(1 - b/r)` from the three functions of `scripts/cataldo_wormhole_bounds.py` at the seven omega and meet `A` within 4e-13, against a tolerance of 1e-8 predicted before the run |
| 18 | The counts 2 and 18 of the validation are subsets of their test files | codex | Boundary: the pull-request body gives the exact commands with their selections |
| 19 | The quadrature of `F` against its closed form is near a tautology, since the certificate derives the form from the same integrand | agy | Boundary: the quadrature is the one check of the continuity that item 24 leaves to the form |
| 20 | `ball` took the first argument of a logarithm with a base | agy, second pass 1 | Fixed in 443e5552a: the rule requires one argument, and a test passes `log(8, 2)` |
| 21 | Row E4 gave the product floor without `pi` and `(c^4/G)^3` and tagged the inequality as a value of the record | agy, second pass 2 | Fixed in 64e4f50cc: the row states the normalization, tags the five samples as record values and the statement at every omega as a deduction |
| 22 | The floor identities read no form and no sample, and the repair had dropped the sample comparison | agy, second pass 3 | Fixed: `product_floor` is the one expression of the certificate and of `factor_row`, which holds each positive sample above it; a test with the floor `1/2 + 1/omega` fails at omega = 5 |
| 23 | The squared derivative identity with a sign at one point admitted a form equal to the antiderivative below omega = 6 and to its negative beyond | agy, second pass 4 | Fixed: the certificate requires the rate times the positive root of the bracket to equal 2, and a test carries the form |
| 24 | The certificate does not establish continuity in `t`: an arctangent form with the right formal derivative jumps inside the range for 0 < omega < 1 | agy, second pass 4 | Boundary: continuity is read from the form (asin of an argument below 1, and asinh), as the docstring and the README state, and the quadratures test it at the seven omega |
| 25 | `agrees` admitted two complex enclosures whose imaginary parts lie on opposite sides of zero | agy, second pass 5 | Fixed: the hull of the two imaginary parts must be as narrow as the hull of the real parts; the function's contract is two real numbers |
| 26 | The script checks the three source identities and the reduction, and does not compose the affine integrand of the source symbolically | agy, second pass 6 | Boundary: the assembly with `dr = -r0 du/u^2` is by hand, the README says so, and item 17 tests it end to end |
| 27 | A float compared at the printed digits can fail on a correct library near a rounding boundary | agy, second pass 7 | Refuted by measurement: the nearest boundary of the 21 values lies a relative 1.6e-7 away (the product at omega = 2), and the float paths agree to 1.4e-14 and 4e-13 |
| 28 | The README's list of float comparisons omitted the constants and the retained roots, and its description of the values omitted the balls behind the samples | agy, second pass 8 | Fixed in 64e4f50cc |
| 29 | The requirement that the boundary term vanish at `u = 0` holds for every exponent | agy, second pass | Fixed: removed; the docstring names the factor `u` |
| 30 | The positivity of the bracket at `u = 1` and the bracket identity of the floor read module helpers and no form; the comparison of the two quadratures has no test of its own | agy, second pass | Boundary: the two helper checks bind the bracket function that the quadratures integrate and the branch parameter; the comparison of the quadratures states the 1e-60 of the prediction |
| 31 | The README gave the largest ratio among the differing leaves of `shooting.json` as 8; the run gives 8.23 | codex, on a later read of the run | Fixed in 64e4f50cc: "a factor of up to 8.2", also in the stability section of the wormhole evidence README |

## Structure the reports found

- The floor of the proper-volume product (item 16) is codex's observation. It replaces a sample comparison by a
  statement at every positive omega, and the smallest reason is the bound `1 + u/omega < 1 + 1/omega` of one
  integrand.
- agy bounded the lapse comparison by hand: the float inputs are exact, the base rounds once, and the worst of the 21
  points (omega = -3/2, `r = 7 r0`) moves the result by 1.67 units in the last place before the power function adds
  its own, so a faithfully rounded `pow` stays inside 2.67 of the four units allowed.
- `A(omega)` rises strictly on each branch, since the derivative in omega of `(omega/2) log(1 + u/omega)` is
  `(log(1 + z) - z/(1 + z))/2 > 0` at `z = u/omega` (agy); its limits are 2/3 as omega falls to 0, 1 as omega rises
  to -1, and `sqrt(2 pi e) erf(1/sqrt(2)) - 2 = 0.821372` at both infinities (codex, agy). Measured once on the
  Euler ball: 0.668549 at omega = 1/1000, 0.821319 at 1000, 0.821426 at -1000 and 0.997341 at -1001/1000. The record
  states none of this.
- `A` is rational at each positive even omega, where the hypergeometric sum ends, and elementary at each negative
  even omega (agy). Measured once within 1e-60 of the Euler ball: `A(4) = 17/21` and
  `A(-4) = 8 pi/(3 sqrt(3)) - 4`, both predicted before the run, and `A(6) = 988/1215`. They stand as candidates
  for the record's exact values; this change adds none.
- `F` rises strictly on each branch toward 2 at both infinities and grows as `log(4/(-omega - 1))` near -1 (agy):
  1.999334 at omega = 1000 and 2.000667 at -1000 on the closed form.

## Slope-multiplier record design

Both reports answer the brief's question on the slope-closure multiplier 0.6712, which has no retained JSON record
because the stability search holds rounding-level values. Their designs agree: a bounded replay of the omega = 3
slope and isotropic rows that writes the rounded string alone, inside a stated acceptance interval (codex:
0.67115 to 0.67125 for the slope row), with coarse string or boolean thresholds for the spreads and no raw float, so
that the record is float-free under `ci/runner_image_records.py` and replays on every CPU; agy adds a spread over
two step sizes, two outer radii and two starts as the interval's source. Commits after the reviewed head add
the record of the two omega = 3 rows by this design, the
[growth-times record](../../../evidence/cataldo-wormhole/README.md#growth-times-record); the record of the full search
stays open.
