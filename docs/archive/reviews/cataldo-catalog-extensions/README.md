# Review of the symbolic intercept assembly and the catalog extensions (pull request 1219)

Pull request 1219 adds `scripts/cataldo_intercept_derivation.py` (the omega = 1 intercept d by SymPy matched
asymptotics, and an integer-relation check from the Taylor-Jost solver), `scripts/cataldo_catalog_extensions.py` (the
two-dimensional static vacuum at the omega = 3 throat, new scale rows and interacting dark radiation), their records
and tests, four gates, and the rows these feed in [the record README](../../../evidence/cataldo-throat-hypotheses/README.md)
and [the reconciliation note](../../../notes/topics/casimir-wormhole-zpe-reconciliation.md). The change is tier T3 (hard
numerics, a pinned note, over 300 lines). The pair ran at high on one brief of ten claims with falsifiers, at head
6278a4c78: `codex` (gpt-6.2-sol, read-only sandbox, connected apps and plugins off) as reviewer and `agy`
(`gemini-4-neon-high`) as adversarial reviewer, both limited to reading and hand arithmetic. Both left the tree
unchanged. The raw reports carry local paths and stay outside the repository; this record lists each finding. The
repairs and one new test were predicted in addendum 6 of the prediction record (commit 313a0a7b7) before any of them
ran.

## Findings and dispositions

1. The 1e-20 control of the integer-relation search was formed at mpmath's ambient 15 digits, where the shift rounds
   away, so it tested a 15-digit rounding of R; e - 8/3 was also formed at 15 digits (codex, agy). **Fixed**: both are
   formed at 60 digits, the record carries the applied shift (1.0e-20), the linear search gains a perturbed control
   (e + 1e-9, no relation), and a self-test mutant shows the shift vanishing on a 15-digit rounding of R (swamped by the rounding). Two record values moved in
   their last digits from this repair alone: e - 8/3 reads 6.14e-15 (was 6.29e-15) and one refinement change 2.05e-48
   (was 2.04e-48 from 50-digit strings); the README records the deviation from addendum 6's "no value moves".
2. The throat's-own-vacuum row overreached: the two-dimensional estimate is positive at the throat, and Hochberg, Popov
   and Sushkov's 67 l_P is a root of their local throat condition (eq. 8 at f(0) = f''(0) = 1, r''(0) = 0, xi = 1/6),
   where the redshift curvature length is l_P itself, not 8 l_P; their integrated solution has r0 near 0.02 l_P (codex,
   agy; checked against the extracted text, preprint pp. 6-7). **Fixed**: the note calls the ratio a model comparison,
   states the sign, and gives the narrower reading sqrt(f/f'') = (1440 pi)^(-1/4) sqrt(l_P r0) on that local slice; the
   record replaces the geometric mean by the root 67.26, the curvature length and the integrated throat.
3. The horizon row compared a Killing-energy flux with a static density and sat among the "static rows" (codex, agy).
   **Fixed**: the note states an equality of magnitudes in the specified model, names what the comparison does not
   give, and quotes the factor of each density row of `scale_rows` (second round: the first wording omitted 1.01 and 0.40); the record carries an
   `observable` field, and a comment states why the Unruh T_vv keeps its static value. agy's infalling-observer density
   (+63/(768 pi r_h^2)) was not checked and is not adopted.
4. The fluid reading of the dark sector used the rate crossing at recombination (2e-14), while Blinov and
   Marques-Tavares require equilibrium before the photon temperature reaches a keV, alpha_d >~ 1e-12 (eq. 2.5; codex,
   agy; checked against the extracted text). **Fixed**: the record keeps the crossing under its own name and adds the
   source threshold; the note conditions the three-flavor count on a coupling above 1e-12.
5. In the superradiant band the frames were swapped: the second law makes the dissipative body's co-rotating energy
   rise, so its inertial energy falls (agy; codex on the dissipation assumption; Brito, Cardoso and Pani eqs. 3.47 to
   3.49, checked). **Fixed** in the note and the record.
6. The periodic direction violates the null condition along every null direction with a periodic component
   (rho + sum p_i n_i^2 = 4 rho n_z^2), not only along the periodic direction (codex). **Fixed** in the note and the
   record, which now states the convention: mixed stress over rho in signature (+,-,-,-), p_perp = -rho, p_z = 3 rho. The Saharian et al. reading, the reduced extra-dimension stress and the Johnson slab coefficient were
   confirmed by both.
7. Tier 3 of the formal-proof scope bounded the remainder by K s ln^2(1/s), which certifies d and leaves e free
   (codex). **Fixed**: the README states the bound on D - (8/3) ln(1/s) - d - (8/3) s by K s^2 ln^2(1/s). Both Mathlib
   names exist at the gororoba-math Mathlib pin (codex: `Real.eulerMascheroniConstant`,
   `integral_log_sin_zero_pi_div_two`).
8. Tests and self-tests missed specific failure paths: the zeta mutant evaluated an unrelated ratio, a flipped T_uv
   passed every assertion, the real linear coefficient -pi/3 of the Born term was untested, and the unmutated assembly
   was never asserted (codex, agy). **Fixed**: the mutant runs through the gap function, a trace-anomaly check
   (trace = R/(24 pi)) and the density rebuilt from the tensor guard T_uv on the throat and on Schwarzschild, and new
   contracts cover the -pi/3 coefficient, the unmutated assembly, the zeta mutant and the flipped T_uv (twelve in all).
9. The assembly fixed a0 = 1, a1 = 0 and b0 = 0 without checking the lowest overlap equations (agy). **Fixed**: the
   x^0 s^0, x^0 s^1 and x^1 s^0 equations join the consistency checks and hold.
10. `ci/runner_image_rebind.sh` has no producer for either new record, so a runner-image change would stop at its
    final `add` (codex). **Fixed** for the whole cataldo family: the five earlier cataldo records lacked producers too,
    and seven `bind` lines now cover all of them. Other ledger records may lack producers as well; that audit is
    outside this change.
11. Evidence tags omitted [E] on scripted values; the README said "Both run" under six commands, quoted 11 s and three
    solves, and printed 50 digits of R whose last ones are roundoff (codex, agy). **Fixed**: tags added, prose synced,
    R printed to 45 digits.
12. PSLQ at 30 digits with coefficients up to 1e4 leaves a small but nonzero chance of a spurious relation, and one
    perturbed control bounds it without exhausting it (codex, agy). **Boundary** in the first round; the second round
    (R2-6) adds the 45-digit search and the union-bound estimates.
13. Conjecture: the s^2 ln^2(1/s) coefficient is g = 32/9, derived by codex from the second outer Born equation and by
    agy from the second inner correction. **Tested** (addendum 6): second differences of Q = (R - d - (8/3) s)/s^2 at s = 1e-10
    to 1e-22 gave g = 3.55555555570, 1.5e-10 from 32/9, third difference -2.5e-8; addendum 7 removes the bias (second
    round, finding R2-3) and gives g - 32/9 = 2.0e-14.
    agy's further conjecture, leading-log exponentiation (s^4 ln^3(1/s) coefficient 256/81), stays a hypothesis in the
    note.
14. The plan item read `todo` (agy). **Fixed**: the step reads done with a receipt at the second-round head (R2-12).

## Second round

The owner asked for every remaining item and named the readers: `agy` on `gemini-4-carbon-medium`, `grok`,
`opencode` on `opencode-go/glm-5.4` and on the free Muse model (`opencode/muse-ember-1.1-free`), and `vibe` (the
Mistral CLI, local), all on one brief of seven claims with falsifiers at head 43fa0ca31, limited to reading and hand
arithmetic. The first `vibe` run stopped at its $2 price limit with no report; a narrower brief completed. `agy` exited
5 (tree changed): another session added a worktree, which rewrote the shared `.git/config`; the work tree itself was
unchanged. `opencode` on GLM had no shell and read the work tree only. Every first-round finding was confirmed fixed
except the sites below. The prediction for the repairs is addendum 7 (committed before any of them ran).

- R2-1. `g - 32/9` and the g change were formed at ambient precision, and the 15-digit shift mutant passed only because
  rounding R enlarged the gap (agy, grok, Muse). **Fixed**: both form inside the high-precision block; the mutant asserts that
  the shift vanishes on the 15-digit value.
- R2-2. The 60-digit strings of R made the 120- and 140-digit runs parse identically, so the higher-digit control was
  blind (agy). **Fixed**: the solver returns 85 digits and the block runs at 90; the control now reads 9.8e-32.
- R2-3. The third difference (-2.47e-8) and g - 32/9 (1.46e-10) are the s^3 ln(1/s) term of D at s = 1e-10, not
  numerical error (agy, grok, GLM, Muse). **Fixed**: g, h and k come from the three smallest s; the remainder at 1e-10
  gives the s^3 ln(1/s) coefficient 10.72 against agy's derived 32/3. h and k print only the digits the fit carries.
- R2-4. `_tensor_checks` omitted conservation, so a T_uu error vanishing at the throat passed (agy). **Fixed**: the
  static conservation law (T_uu - T_uv)' + 2 phi' T_uv = 0 joins the checks, with a mutant that fails it alone; the
  flipped-T_uv mutant now asserts that every check fails.
- R2-5. The 256/81 test named in the note cannot be read from the record's grid: the term contributes 4e-16 against a
  2.5e-8 remainder (GLM). **Fixed**: the note names the test as one order further in the matching.
- R2-6. The perturbed control does not bound the spurious-relation chance (GLM, agy, grok). **Fixed**: the README
  gives the union-bound estimates (2e-3 at 30 digits, about 4e-14 for the eight-term 45-digit search) and notes the
  vector was predicted before the run (Muse), and a 45-digit search on R - (8/3) s with pi^2 added returns the same
  vector (GLM's and Muse's proposal). agy's blind two-point Richardson value, which assumes neither d nor e, is not
  adopted: the subtraction uses e = 8/3, which the assembly derives and the linear search confirms, and an error of
  delta in e enters the searched value as delta times 1e-35, which a 45-digit search would expose as no relation once
  delta exceeds about 1e-8. grok's 60-digit search on R itself is refuted: R - d carries the e s term, 2.67e-35, so R
  satisfies no relation past 34 digits.
- R2-7. Superradiance: the note put the negative energy on the wave in the inertial frame; Brito, Cardoso and Pani put
  the sign change in the body's rest frame (eq. 3.50; GLM). **Fixed** in the note and the record source list.
- R2-8. Stale or overstated text: README 6.3e-15, the factor range, the addendum-3-to-5 attributions, "one integration
  by parts" (two), "120-digit integer-relation check" in the flagship note, "50-digit string", "O(s L^3)", the
  dimensionally mixed HPS comment, "five gates" (agy, GLM, Muse, grok). **Fixed** at each site; the HPS comment is in
  Planck units with K^-2 = 5760 pi.
- R2-9. Eq. 2.5 is stated for non-Abelian dark radiation (grok, agy). **Fixed**: the note carries the threshold to a dark
  photon as an estimate [I] and conditions both fluid counts on it.
- R2-10. Addendum 6's deviations were under-reported: the third difference exceeded its "O(1e-9)" by 25 times, and the
  HPS entry changed by design (agy, GLM). **Fixed** in the README row.
- R2-11. The intercept replay budget left 1.2 s of margin (GLM, grok, Muse). **Fixed**: the budget follows the new
  measurement below.
- R2-12. Attaching the plan receipt checks the freshness of every step's newest receipt, and earlier steps pin older
  bytes of the note, prediction and README (agy). **Fixed**: seven earlier steps carry revalidation receipts naming the
  sections the diff touches, and `scripts/plan_tracker.py check --base origin/main` passes. The step's acceptance names
  addendum 5; its receipt states that addenda 6 and 7 extend it with review re-analysis rows predicted before their runs.
- R2-13. The integrated throat 0.02 l_P is a figure reading; eq. 8 with eq. 9's boundary data gives about 0.036 l_P
  (GLM). **Boundary**: the record quotes the source's printed value; the reading differs at the factor-of-two level
  that a figure allows.
- R2-14. Fourteen other cataldo records (stability continuation, shooting, tangential response) have no gate and no
  ledger row; 14 of the 21 under `docs/evidence/cataldo-*/` match no gate's replay or command field (GLM counted
  sixteen). **Boundary**: outside this change; carried as a work row.
- R2-15. The 30-digit basis rounding leaves a floor near 2.5e-29 against the 1e-28 tolerance, a factor of four (GLM).
  **Boundary**: both searches return the predicted vector, so the floor sits inside the tolerance; the 45-digit search
  has the same ratio.
- R2-16. The trace check compares T_uv with phi''/(48 pi) and is blind to e^(2 phi); density and trace guard
  transcription errors, not a shared error in phi' or phi'' (Muse). **Fixed in part**: conservation couples T_uu, T_uv
  and phi', and the finite-difference density and the Schwarzschild limits anchor phi; a common-mode error in the
  metric functions stays outside the tensor checks.
- R2-17. The horizon row carries the density rows' fields, and the Unruh T_vv is the static limit by construction
  (Muse). **Boundary**: the `observable` field and the comment of the first round state both; the row is a flux.
- R2-18. The Mathlib names cannot be checked from this tree (Muse). **Boundary**: codex verified both at the
  gororoba-math Mathlib pin in the first round (item 7).
- R2-19. The record omits Q at the four points (Muse, grok). **Not added**: the record holds g, h, k, the s ln(1/s)
  coefficient and the third difference, and the script recomputes Q in its 27 s replay.
- R2-20. The note gave the periodic direction's stress without its convention (Muse). **Fixed**: the note and the
  record state T^mu_nu in signature (+,-,-,-), p_perp = -rho and p_z = 3 rho.
- `vibe` confirmed the five items it checked and raised no new finding; its reading that every residual formed at
  60 digits missed R2-1.
- Conjectures carried open, each with its falsifier: h = (8/3) d + 152/135 - 32/(3 pi^2) (agy; confirmed numerically to
  1.9e-12, and Muse's independent estimate of h - (8/3) d, 0.045167, agrees with 152/135 - 32/(3 pi^2) = 0.045166;
  SymPy assembly not yet extended); grok's split of g into 40/9 from the square of the first-order amplitude and -8/9
  from the second order; leading-log exponentiation to all orders, [s^(2n-2) ln^n(1/s)] D =
  (8/3)^n/n! (agy; next test [x^0 ln^3 x] v_3 = 4/81 in the inner recurrence); the gamma and pi^-2 part of k and a
  five-atom basis for the rest (agy; test: k to 35 digits and PSLQ). They are carried as a work row.

## Hosted round

`@Codex review` at da878e2dc (one round, requested through `scripts/codex_review_request.sh`) raised one finding: the
four massless-limit sums of eq. 52 and their zeta mutants ran in a serial loop, against the repository rule that
independent CPU-bound items run through `parallel.py`. **Fixed**: `_limit_gaps` maps the four sums of the build and the four
zeta mutants of the self-test through `ordered_map`; the record bytes are unchanged and the replay passes.

## Validation at the repaired head

On the laptop workstation with the pinned CI interpreter, after the second-round repairs: `sh ci/pr_checks.sh lint` and
`types` pass; the contract tests pass (402, one skipped for a missing optional torch); the two test files pass (13);
the four gates of the change pass (`core-cataldo-intercept-derivation-self-test` 5.9 s,
`core-cataldo-intercept-derivation-replay` 26.9 s, `core-cataldo-catalog-extensions-self-test` 3.1 s,
`core-cataldo-catalog-extensions-replay` 1.8 s); the existing `core-cataldo-threshold-hypotheses-replay` also passes;
`ci/runner_image_records.py check` and `scripts/check_markdown_links.py` pass; `shellcheck -S error` passes on the
rebind script. The intercept replay reserved one worker in the first round (68.8 s in the lane, 16 s alone); at the second-round head it
read 127.1 s in the lane with one worker and 24 to 26 s alone, a rise whose cause was not isolated, and it now reserves
every worker (`workers: all`, 25 to 27 s on 32 cores, about 127 CPU seconds, budget 40 s wall).
`scripts/plan_tracker.py check --base origin/main` passes after the receipts.
