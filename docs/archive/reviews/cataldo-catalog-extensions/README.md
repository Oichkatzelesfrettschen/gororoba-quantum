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
   (e + 1e-9, no relation), and a self-test mutant shows the 15-digit shift losing its size. Two record values moved in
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
   give, and quotes the static factor range as 1.16 to 1.70 with the horizon row apart at 0.32; the record carries an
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
   record. The Saharian et al. reading, the reduced extra-dimension stress and the Johnson slab coefficient were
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
    perturbed control bounds it without exhausting it (codex, agy). **Boundary**: the README calls the check a bounded
    numerical search and states what the controls show.
13. Conjecture: the s^2 ln^2(1/s) coefficient is g = 32/9, derived by codex from the second outer Born equation and by
    agy from the second inner correction. **Tested** (addendum 6): second differences of R at s = 1e-10 to 1e-22 give
    g = 3.55555555570, 1.5e-10 from 32/9, third difference -2.5e-8, R identical to 60 digits at 120 and 140 digits.
    agy's further conjecture, leading-log exponentiation (s^4 ln^3(1/s) coefficient 256/81), stays a hypothesis in the
    note.
14. The plan item read `todo` (agy). **Fixed** at landing with a receipt.

## Validation at the repaired head

On the laptop workstation with the pinned CI interpreter: `sh ci/pr_checks.sh lint`, `types` and `contracts` (83)
pass; the two test files pass (12); the five cataldo gates of the change pass; `ci/runner_image_records.py check`,
`scripts/plan_tracker.py check` and `scripts/check_markdown_links.py` pass; `shellcheck -S error` passes on the rebind
script. The intercept replay took 68.8 s inside the parallel gate lane and 16 s alone; its gate budget is 70 s.
