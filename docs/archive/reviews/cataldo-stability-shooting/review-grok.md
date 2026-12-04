Head `2ba1e83be`, five commits, PR 1167 open. Rerun on `the compute workstation` at that head, Python 3.14.9, `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096`, scratch `<scratch>` (367 s) plus two short follow-ups. No checkout file was written. `git diff --check origin/main...HEAD` was clean. sha256: script `83434018…ffa0ca3`, tests `7ff12989…af1724d5`, note `efbf0344…19ca29a`, matching the plan receipts at `58a02f3a9` and `7c3a3f6ab`. Papers: ar5iv HTML of gr-qc/9710055 and 1410.0665. Fewster–Smith enters through Kontou–Olum’s quotation of it.

## Claims, by consequence

**1. The pair. Measured. Falsifier unmet for the named boundaries.**

`shooting_replay` (`scripts/cataldo_wormhole_stability.py:577–593`, constants `SHOOT_Y0=(1e-5,1e-6)`, `SHOOT_L_OUT=(200,800)` at 352–353) returns the y0 → 0 limit

s² = −1.657714973 + 0.176672005 i, Re(s) = 0.068512342, 1/Re(s) = 14.596.

The note’s digits (`docs/notes/topics/casimir-wormhole-zpe-reconciliation.md:334`) are that limit. Nine robin and dirichlet roots at l_out ∈ {100, 200, 800} and both starts spread by 3.495e-6. At y0 = 1e-6, robin against dirichlet is 3e-8 at l_out = 200 and 1e-10 at l_out = 800. Robin at 200 against 800 differs by 1e-13. Normalized residuals are 1e-9 to 1e-10.

Outside the named pair the outer condition matters. At l_out = 80, where |X|/peak = 0.69, robin stays at −1.657715001 + 0.176672335 i and dirichlet moves to −1.657482876 + 0.176258135 i, a complex distance 4.7e-4. Robin at l_out = 50 still agrees to 2e-6. A growing outer root at l_out = 200, which the production code rejects, lands at −1.658094 + 0.178122 i, distance 1.5e-3, residual 3.7e-10. |X(200)|/peak = 0.030, |X(400)|/peak = 3.7e-5.

**4. The angular residual tests the reduction. Measured. The eigenvalue falsifier holds.**

`mode_constraints` at the published pair (`:531–563`) gives a residual 3.911e-11, peak at y = 6.514 (l = 44.72), and a mutant residual 2.866e-3 at s_eval = s² + 0.01. The same builder at s² = −0.4 + 0.5 i, with derivatives taken at that same value, gives 7.29e-11. An algebraic reconstruction at one y gives 2e-13 on the eigenvalue, 5e-13 off it, 6e-13 for an arbitrary (X, X'), and 6.2e-4 when the angular expression and the derivatives use values 0.01 apart. The docstring (`:534–536`) states the mechanism: the contracted Bianchi identity kills the angular residual for every local solution of the reduced equation. The 4e-11 figure is the reconstruction at one mode. The mutant checks that both sides use one s².

**8. The boost is exact. The “margin of 1e4” covers one of three smallness conditions. Proved for the components; hypothesis for the applicability sentence.**

From the Cataldo throat stress (κρ = −1/3, κp_r = −1, κp_t = 5/6, trace 1) the ledger Einstein convention gives R_tt = 1/6, R_rr = −3/2, R_θθ = 1/3, R = −1, and e^Φ(r0) = 3/4. The free-fall boost γ = 4/3, v = √7/4 produces

R_t't' = −47/54 = −0.870370, R_r'r' = −137/54 = −2.537037, R_t'r' = −16√7/27 = −1.567853,

which the note rounds to −0.870, −2.537, −1.568 (`:141–143`). The tangential component 1/3 is smaller. A spatial rotation of this triad keeps the largest absolute component at 137/54 (the rotated off-diagonal peaks at 155/108 ≈ 1.435). Kontou–Olum eq. 3 is that triad for the chosen geodesic. With c τ0/r0 = 3/700, R_max τ0² = 1233/26460000 = 4.660e-5, the note’s 4.7e-5.

Section VIII also requires R'' τ0⁴ and R''' τ0⁵ ≪ 1 on the path and on its causal diamond, with a and b free in the coefficient 197.9(24|a| + 11|b|) of eq. 130. (τ0/r0)⁴ ≈ 3e-10 is a scale estimate. The diamond, the derivatives, and I_2…I_7 are uncomputed. The note says so at `:150–152`. The sentence “the assumptions hold with a margin of about 1e4” (`:145`) is 1/4.66e-5 and applies to R_max τ0².

**6. Positive-definite self-adjointness fails. Computed from the coefficients, once claim 1 is granted.**

At y = 1e-6, for both the stiff law and the isotropic control, c2 = 2 and y c1 = −4, so the Sturm–Liouville weight behaves as y⁻². w(0) = 32/9 and w/c2 = 16/9 stay finite. The even branch has X(0) = 1, so ∫ |X|² w dy diverges. c0(0) is −4 for the stiff law and +6 for the isotropic law, so the weight is the background and the complex eigenvalue is the stiffness. A symmetric operator in a positive-definite product that normalizes the mode has a real eigenvalue. An indefinite product sits outside that statement. “No energy functional generates the law” (`:349–351`) is a stronger claim than this spectral fact.

**5. The collocation distances are measured and still moving. The cause is a hypothesis.**

Scale 16, nearest distance to the shooting limit: n = 401 gives 0.17668 (1.1 s), n = 801 gives 0.13056 (4.6 s), n = 1201 gives 0.05982 (10.7 s). The note’s 0.177, 0.131, 0.060 (`:344–345`) match. Successive ratios are 1.35 and 2.18, so no power is settled. `validate` (`:909`) gates only the n = 301, scale-4 distance, requiring it above 0.1.

The far characteristic root has real part −Re(s)/√3 = −0.039556. Measured real parts are −0.01756 at l = 80, −0.03081 at l = 200, −0.03520 at l = 400. From the peak to l = 150 the mode falls by 0.131, while exp(−0.0396 × 105) ≈ 0.016. The rate 0.04 is the far-field limit, approached, and the rate on the hump is about 0.023. Non-normality of the collocation operator plus that tail remains the PR’s stated hypothesis. The residual-risk paragraph says it has not been isolated.

**10. The root gates catch the three integrator mutants. The angular gate does not see the integrator. Partly measured.**

In-memory patches of `_Shooting`, restored after each call: an even-series divisor 2 in place of 4 moves the stiff root to −1.640039 + 0.000965 i (Re(s) = 3.8e-4) and the isotropic root to −0.629 + 0.052 i, and drops the y0 = 1e-3 gap below the 1e-4 bias test. A growing outer root moves the stiff pair by 1.5e-3, outside the test tolerance 2e-5 (`tests/scripts/test_cataldo_wormhole_stability.py:156–159`). Dropping the first-derivative coefficient moves the isotropic root to 0.366.

The angular gate (`:903–908`, tests `:164–171`) rebuilds the higher derivatives from the ODE. Bianchi then forces a residual ~1e-13 for any finite (X, X') when both sides use one s². A `mode()` that returns finite arrays would pass the five new tests and that gate. The stiff unit test uses one setting (robin, l_out = 100, y0 = 1e-6). Disk 2 lives only in `validate` (`:901`, windings `[1, 0, 0]`). pytest, full `validate()`, ruff, and mypy were not rerun here. The PR records them at head `58a02f3a9`, 241 s, 6 passed.

**3. Windings. Measured. Sampling falsifier unmet.**

Disk |s² − (−2 + 1.2 i)| < 1.15, stiff, l_out = 300: 600, 1500, and 3000 points give winding 1, with maximum phase steps 0.747, 0.299, 0.149 and minimum normalized |W| ≈ 0.375. The root sits 0.07 inside the radius. Disk |s² − (0.3 + 0.6 i)| < 0.55: 400, 800, and 2000 points give winding 0, steps 1.93, 0.967, 0.387, all below π, minimum |W| ≈ 0.887. Dirichlet on disk 1 at 600 points also gives 1. The isotropic control on disk 1 gives 0 (600 points rerun; production uses 3000, and the step at 600 is already 0.083).

**2. The isotropic start bias is linear with coefficient 0.173. Measured. The 1.7e-7 finite-difference offset was not reshot.**

Isotropic, robin, l_out = 30: s² = 0.868624681, 0.868501181, 0.868465980, 0.868450156, 0.868448599 at y0 = 1e-3, 3e-4, 1e-4, 1e-5, 1e-6. The slope against the 1e-6 root is 0.176, 0.175, 0.174. The (1e-5, 1e-6) pair gives 0.173, and the limit is 0.868448426, the note’s 0.8684484 (`:339`). The shift at y0 = 1e-3 is 1.76e-4, the note’s “2e-4 at y0 = 1e-3” (`:348`). The stiff coefficient on the same gap is −0.057 + 0.381 i. Normalized residuals grow as y0 falls: 7.8e-7, 2.8e-5, 1.6e-4, still under the 1e-3 gate. The distance from the shooting limit to the constant embedded in the test (`:125`, −1.657724 + 0.176668 i) is 9.876e-6. A fresh finite-difference spectrum, and stiff:3.2 = 0.020371, were not recomputed.

**9. The factor of two is exact under ∫ g². Proved. The ratio 3.69e76 inherits 7.38e76.**

Kontou–Olum eq. 2 is the integral bound ∫ ⟨T_tt⟩ g² ≥ −(1/(16π²)) ∫ (g'')². For g = exp(−t²/t0²), ∫ (g'')² dt = 3 √(π/2) / t0³ = 3.75994/t0³, their 3.76 in eq. 130, and ∫ g² dt = t0 √(π/2). Dividing yields 3/(16π² t0⁴). The Lorentzian weight integrates to 1, so 3/(32π² τ0⁴) is already per unit weight. Half of the ledger’s free-fall ratio 7.38e76 is 3.69e76. That ledger average was not rerun. The note (`:146–150`) states the ∫ g² convention and that the stable content is the order 1e76.

**7. The vacuum prefactor. Proved from Pfenning–Ford eqs. 19 and 47.**

Eq. 19 writes ρ̂_Ren ≥ −(mode sum) + ρ_vacuum and does not give ρ_vacuum. Eq. 47’s flat piece is −3/(32π² τ0⁴). Static sampling c τ0/r0 = 0.01 × 4/7 = 1/175. Then |ρ_vac|/B = |k| (32π²/3) (c τ0/r0)⁴ = 1.12247e-7 |k|, the note’s 1.1e-7 k (`:124`). The shift is that ratio.

## Conjectures

- The far rate reaches −Re(s)/√3. It has moved from −0.0176 at l = 80 to −0.0352 at l = 400, toward −0.03956. Falsifier: Re(r) at l = 2000 stays above −0.037. Cheapest test: one characteristic root at that l. Not run.
- The collocation distance keeps falling past 0.060. Falsifier: it stalls above 0.05 at n = 2401, scale 16. One collocation. n = 1201 took 11 s. Not run.
- Non-normality, beyond the slow tail, sets the lag. Falsifier: the ε-pseudospectrum around the shooting root falls inside the gap at these n, or a basis that resolves l ~ 400 converges. Not run.
- Agreement of robin and dirichlet once |X(l_out)|/peak ≪ 1 comes from a throat-heavy weight, the same y⁻² weight as claim 6. Dirichlet at l_out = 80, where the tail is 0.69 of the peak, already moves s² by 4.7e-4. Falsifier: a weighted integral of the Rayleigh quotient whose mass sits in the tail. Not computed.
- The odd-series seed depends on the eigenvalue. The isotropic slope is 0.17 and the stiff slope has magnitude 0.38. Falsifier: halving `SHOOT_STEP` from 0.02 to 0.01 moves either coefficient by more than the root tolerance. Not run. The same halving is the check on the isotropic residual 1.6e-4 at y0 = 1e-6.
- The unshot C = 6 pair and C = 4 candidate (`:354–356`) are grid artifacts. Falsifier: one `shooting_root` at each finite-difference guess. The note already marks them unshot.

## Evidence class ahead of the evidence

- Note `:342–343`, the PR mechanism bullet on `mode_constraints`, and the module docstring `:48` place 4e-11 beside the eigenvalue. The code at `:534–536` says the residual checks the reduction. A consistent mode at s² = −0.4 + 0.5 i gives 7.29e-11.
- Note `:145` and the PR’s “small-curvature conditions hold with a margin of about 1e4” cover R_max τ0². The same bullet (`:150–152`) leaves the compact sampling function and I_2…I_7 open, which is the accurate scope.
- Note `:341` states the decay as exp(−Re(s) l / √3). That is the characteristic limit. On the resolved hump the fall from the peak to l = 150 is 0.131. The PR residual-risk paragraph keeps the cause as an un-isolated hypothesis. The mechanism sentence “the miss is a property of that discretization” is ahead of three distances that are still moving.
- Note `:349–350` states that no energy functional generates the stiffness law. The proved content is the spectral one: a non-real eigenvalue, plus a weight that diverges on the even branch.
- The docstring `:42–49` states the eigenvalue, the winding, and the collocation conclusion in one voice. The first two are remeasured. The third is a hypothesis.
- The finite-difference offsets 1.0e-5 and 1.7e-7, stiff:3.2 = 0.020371, and the ratio 7.38e76 are carried forward from earlier runs. This review reproduced the shooting side and the paper algebra.
