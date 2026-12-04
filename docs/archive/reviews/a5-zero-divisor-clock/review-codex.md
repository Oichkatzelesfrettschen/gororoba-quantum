## Verdict

The core algebra is sound. The result reduces to elementary commuting and Clifford-generator identities; the A5-specific content is the `cd_core` commutation pattern across the eight blocks.

The pull request has one serious self-test defect and several evidence-scope overstatements. The scientific mechanism survives, but “all predictions validated” exceeds what `validate()` establishes.

## Findings, ranked by consequence

1. **SERIOUS — proved: the far-mutation self-test can pass when the intended mutation disappears.**  
   `TABLES["far"]` flips `(2,4)` and `(4,2)` at `scripts/a5_zero_divisor_clock.py:50`. The eighth self-test checks `far_changes_nothing()` against the unrelated `plane2` mutant at lines 607–610. Emptying `TABLES["far"]` leaves the baseline true and the `plane2` comparison true. The test therefore does not establish that the far mutation was applied. Ten controls have active counterexamples; this one can pass vacuously. Assert that the far table differs from `a5` at exactly those two entries before checking operator invariance.

2. **SERIOUS — proved: `validate()` checks every Z-label, but several quantified predictions more weakly than written.**  
   The docstring at `scripts/a5_zero_divisor_clock.py:429-430` says “Every prediction Z1 to Z15.” The gaps are:

   - Z6–Z8 claim every angle and step count; lines 463–479 check one nondegenerate rational rotation, with `n = 1,2,3`.
   - Z10 says “from n = 2” and “from n = 7”; lines 494–500 inspect only `STEPS = (1,2,6,7,8,16)`. They omit `n = 3,4,5` and establish no monotonicity for later integers.
   - Z11 claims equal references for every `n,t`; lines 486–513 check `t = 1,2`, six step counts, and one angle.
   - Z12 claims exact sign reversal at every `n`; lines 514–523 check the same finite grid.
   - Z13’s unchanged probe and reference values are sampled numerically at lines 524 and 531–532 rather than checked through equality of the restricted operators.

   The commuting-exponential theorem and quaternion identity prove Z6–Z8. Exact reference-block conjugacy can prove Z11–Z13. Z10 still needs a monotonicity argument or a complete bounded threshold check. The record contradicts none of Z1–Z15.

3. **SLOPPY — proved: numerical closeness is recorded as equality.**  
   `within()` accepts any gap below `10^-60` at lines 270–271. It supplies `arm_law` and `reference_equal_for_both_operands` at lines 303 and 323. Those booleans prove 60-digit agreement, not exact equality. The exact reference claim must rest on block equivalence, not this predicate. The budget flags at lines 318–319 compare Arb enclosures directly and do not use midpoint decisions.

4. **SLOPPY — proved: the echo wording states the wrong limitation.**  
   `docs/evidence/a5-zero-divisor-clock/README.md:76-79` says the echo “cannot separate B_1 from B_2,” then records an orthogonal sign at `t = 1` and a nonorthogonal `±t^4` word at `t = 2`. The algebraic word does separate them. The actual limitation is that the `t = 2` word is not a unitary four-quarter-turn evolution, so the two cases lack a common echo protocol.

5. **SLOPPY — proved: the first-complete-run provenance is not retained.**  
   Git proves that `fd3b5107f` contains predictions alone, that the producer first appears in `8da986990`, and that the prediction file remains byte-identical. It cannot prove the execution described as “the first complete run” at `README.md:6-7` and ledger row `A5-748`. The later commit body merely asserts that history. Mark that clause documented unless a retained transcript exists.

6. **SLOPPY — proved: two index phrases collapse exact and simulated evidence classes.**  
   `docs/evidence/a5-zero-divisor-clock/README.md:5` and `docs/README.md:32` call the whole artifact an “exact record.” The same artifact contains 256-bit numerical enclosures and rounded decimal midpoints. `README.md:9-11` and `docs/notes/topics/flagship-derivations.md:148` state the correct separation. Use “exact identities with simulated values at θ = 1/4.”

7. **COSMETIC — proved: `probe_law()` omits a required premise from its mechanism comment.**  
   The identities at `scripts/a5_zero_divisor_clock.py:164-175` imply the claimed survival laws only after skewness removes odd moments. The current construction supplies that premise: `left_unit()` is a signed monomial operator, and the probe block squares are checked at lines 190–191 and 446. The result is correct, but the docstring should name skewness.

## Claim audit

1. **Computed, not rerun; structurally proved.** The XOR support proves block invariance. The retained Fraction rows give the stated commute/anticommute patterns, squares, and anticommutator. The finite `t` grid supports the record; polynomial dependence supplies the general form.

2. **Proved.** On the probe block, skewness plus  
   `G²(G²+4t²)e₄=0` with weights `1/2,1/2` gives amplitude `cos²(tθ)` and survival `cos⁴(tθ)`. Anticommutation gives `G²=-2t²I` and survival `cos²(√2tθ)`. The identity alone would be insufficient for an arbitrary non-skew matrix; the current operator construction supplies the missing premise. The `10^-60` tolerance cannot affect the twelve printed digits, but it cannot prove equality.

3. **Proved.** The smallest identity is:

   \[
   [A,B]=0\Rightarrow e^{aA/2}e^{aB}e^{aA/2}=e^{a(A+B)}.
   \]

   For \(I=A/t,\ J=B/t\), \(I^2=J^2=-1,\ IJ=-JI\),

   \[
   e^{aI/2}e^{aJ}e^{aI/2}
   =\cos^2a+\sin a\cos a\,I+\sin a\,J.
   \]

   The rational rotation is nondegenerate: `cos(a)=7/25`, `sin(a)=24/25`. One-step probe contrast is zero for either sign of `t`; the reference contrast is also zero because its two blocks agree.

4. **Computed, not rerun.** `result.json:654,724,682,772` contains the four stated values. Arb decides the budget from enclosures, not decimal midpoints. `decimal()` at lines 265–267 converts the midpoint through binary64 and does not certify distance from a decimal rounding boundary; an actual wrong digit was not established.

5. **Proved in structure; computed estimate not rerun.** Reference-block equivalence gives equality for both operands. At `t = 1`, its anticommuting-block formula makes the reference error equal the contrast error. The factor-two estimate is explicitly a hypothesis and is checked only at `n = 8`, as predicted.

6. **Computed, not rerun; operator mechanism proved.** The plane-of-`e₄` reversal exchanges the laws; the plane-of-`e₂` reversal changes only its echo block; the far entries cannot enter rows for `e₁`, `e₉`, or `e₁₀`. The two-sided reversal is the natural operator meaning of “single-plane echo mutation”: it reverses both arrows of one invariant plane and preserves skewness. Flipping one ordered table entry is another plausible table-level reading, but it produces a non-skew generator and therefore no unitary echo.

7. **Partly proved.** Commit ordering and prediction immutability hold. Every Z-label appears in `validate()`. Z6–Z8, Z10–Z13 have the quantified-coverage gaps listed above. The retained record contradicts none.

8. **Mostly bounded correctly.** `README.md:35-41,96-100`, the flagship index, and ledger row A5-748 explicitly say that `t` is supplied, the contrast reads one block relation, and no circuit or device result exists. The two “exact record” phrases are the only material evidence-class inflation. The ledger itself states the simulation method and absence of a circuit.

## Triviality and scope

The closed forms are elementary quaternion or real Clifford-algebra identities. The README states that reduction at `README.md:27-38` and `48-54`, including that any anticommuting quaternion pair gives the control law. The nontrivial finite result is which A5 blocks commute for `e₁+e₁₀`; the analytic survival and product-formula laws carry no independent A5 novelty.

## Commands and execution status

- `git status --short --branch` — clean branch at the stated head.
- `git rev-parse HEAD origin/a5-zero-divisor-clock` — both `3102ed2ef11c453f97a3447e08a0e87ed40b6201`.
- `git log --reverse origin/main..origin/a5-zero-divisor-clock` — the stated four commits in order.
- `git diff --check origin/main...origin/a5-zero-divisor-clock` — empty output.
- Compute replay — **not run**. SSH exits before connection: `Bad owner or permissions on an ssh client configuration file`.
- Local Python, tests, and builds — **not run**, as required.

The merge-blocking item is the vacuous far-mutation control. The core mathematics otherwise survives review; the quantified validation and evidence-class wording need narrowing or explicit proofs.
