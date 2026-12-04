# Review: gororoba-quantum PR 1167 (`2ba1e83be`)

Read-only review on branch `cataldo-stability-shooting` (`2ba1e83be`), with read-only numerical probes run on the compute workstation (`<scratch>`, `<venv>`, `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096`) and primary-source TeX checks via `curl` of `arXiv:gr-qc/9710055`, `arXiv:gr-qc/0702056`, and `arXiv:1410.0665` into `<scratch>`. Both checkouts remain clean (`git status --short` empty).

---

## Findings ranked by consequence

### 1. High — Claims 4 & 10 falsified: `mode_constraints` tests neither the eigenvalue nor `_Shooting.mode()`

- **Locations:** cataldo_wormhole_stability.py (`scripts/cataldo_wormhole_stability.py#L531-L567`), cataldo_wormhole_stability.py (`scripts/cataldo_wormhole_stability.py#L902-L908`), test_cataldo_wormhole_stability.py (`tests/scripts/test_cataldo_wormhole_stability.py#L164-L171`).
- **Evidence (`computed`):**
  1. Evaluating `mode_constraints("stiff:10", s, s)` at non-eigenvalues returns `5.03e-11` (`s = -1 + 0.5j`), `4.06e-11` (`s = 2 - 1j`), and `9.98e-11` (`s = 0.123 + 0.456j`), matching the eigenvalue value `3.91e-11` (`s = -1.657715 + 0.1766724j`).
  2. Monkey-patching `_Shooting.mode` to return constant garbage `(x = 1, xy = 3.14159)` passes every gate in `validate()` and `test_shooting_mode_satisfies_angular_equation_and_mutant_fails`: `good = 1.15e-10 < 1e-8`, `isotropic = 8.95e-11 < 1e-8`, and the `s2 + 0.01` mutant still fails at `2.74e-3 > 1e-4`.
- **Mechanism (`proved`):** Lines 553-555 compute `x2, x3, x4` algebraically from `(x0, x1)` using the reduced ODE at `s_eval`. By the contracted Bianchi identity, `theta_residual` is a linear combination of the reduced ODE and its first two derivatives, so it vanishes identically for any `(x0, x1)` and any `s2` when `s_eval == s2`, up to `_derivatives` finite-difference error (`~1e-10`). The `s2 + 0.01` mutant tests only that `theta_residual` depends on `s2`.
- **Remedy:** Differentiate the numerical `x(y)` returned by `prob.mode` directly (or validate `prob.mode` via Wronskian continuity, ODE residual of numerical `x(y)`, and `abs_x_at_l150_over_peak`).

### 2. High — Claim 9 falsified in the third digit: `3.69e76` mixes Lorentzian density averaging with the Gaussian QI bound

- **Locations:** casimir-wormhole-zpe-reconciliation.md (`docs/notes/topics/casimir-wormhole-zpe-reconciliation.md#L115-L117`), casimir-wormhole-zpe-reconciliation.md (`docs/notes/topics/casimir-wormhole-zpe-reconciliation.md#L146-L150`), PR 1167 body; `arXiv:1410.0665` eqs. (2), (129)-(130).
- **Evidence (`proved` + `computed`):**
  1. Per unit sampling weight (`int g(t)^2 dt = t_0 sqrt(pi/2)` for `g(t) = exp(-t^2/t_0^2)`, `I_1 = int g''(t)^2 dt = 3 sqrt(pi/2) / t_0^3 ≈ 3.760 / t_0^3`), the flat Gaussian bound `-3 / (16 pi^2 t_0^4)` is **proved** to be exactly twice the Lorentzian bound `-3 / (32 pi^2 tau_0^4)` at `t_0 = tau_0`.
  2. However, `3.69e76` (`3.6878e76`) divides the **Lorentzian-averaged** free-fall ratio `7.3757e76` (`-5.05e-3` shift from the `1/tau^2` Lorentzian tail) by 2, contradicting line 117 ("neither inequality is fed the other's numbers"). Integrating `cataldo_wormhole_ledger._free_fall_density_w3` against the normalized Gaussian weight `exp(-2 tau^2 / t_0^2) / (t_0 sqrt(pi/2))` at `c t_0 / r_0 = 3/700` gives a shift of `-5.79e-6` (**computed**), yielding `3.7065e76` (`3.71e76`), not `3.69e76`.

### 3. Medium — Claim 8 confirmed for boost and Fermi-frame maximum, with two omitted Kontou-Olum conditions

- **Locations:** casimir-wormhole-zpe-reconciliation.md (`docs/notes/topics/casimir-wormhole-zpe-reconciliation.md#L127-L145`); `arXiv:gr-qc/0702056`; `arXiv:1410.0665` eqs. (3), (4), (19), (21)-(22), (121)-(122), (128)-(130), Sec. VIII.
- **Evidence (`proved` + `computed`):**
  1. Equation citations and text match `arXiv:1410.0665` TeX (`eq. 130` = `finalGaussian`, Sec. VIII lines 1058-1062 state the causal-diamond requirement).
  2. Boosted throat Ricci components (`gamma = 4/3`, `v = sqrt(7)/4` from static `diag(1/6, -3/2, 1/3, 1/3) r_0^-2`) are **proved**: `R_t't' = -47/54 = -0.8704`, `R_r'r' = -137/54 = -2.5370`, `|R_t'r'| = 16 sqrt(7)/27 = 1.5679`, `R_th = 1/3`. Because the spatial block is diagonal with eigenvalues `(-137/54, 1/3, 1/3)`, every spatial rotation of the Fermi triad preserves `max |R_{ab}| = 137/54 = 2.537 r_0^-2`. Off-throat `|R_{a'b'}(r)|` decreases monotonically (`2.537` at `r=1`, `2.046` at `1.05`, `0.128` at `2.0`, `0.0029` at `5.0`, **computed**). At `c t_0 = 3/700 r_0`, `R_max t_0^2 = 4.66e-5` and `2.63 R_max t_0^2 / 3.76 = 3.26e-5` (**computed**).
- **Omitted conditions:**
  1. The `R''_max t_0^4` term in eq. (130) carries `3.42 + 197.9 (24|a| + 11|b|)` with undetermined Wald renormalization constants `a, b` (`arXiv:1410.0665` lines 240-249, 1049-1052). Line 144 estimates the higher terms as `3e-10` without stating `|a|, |b| = O(1)`.
  2. Eq. (130) uses a non-compact Gaussian outside Fewster-Smith's `C_0^infty` hypothesis (noted on line 150, while line 139 applies Sec. VIII's causal-diamond wording to it).

### 4. Low — Claims 1 & 2 confirmed (`computed` + `proved`), with minor numerical-hygiene observations

- **Claim 1 (cataldo_wormhole_stability.py (`scripts/cataldo_wormhole_stability.py#L377-L489`)):** **Computed** `stiff:10` root at `y0 = 1e-6`:
  - `robin`, `l_out = 100`: `-1.657715023 + 0.176672389j` (`res = 1.07e-9`); `l_out = 200`: `-1.657715030 + 0.176672385j` (`res = 4.68e-10`).
  - `dirichlet`, `l_out = 200`: `-1.657715047 + 0.176672415j` (`res = 1.24e-9`); `l_out = 400`: `-1.657715030 + 0.176672385j` (`res = 4.19e-10`).
  - `y0 -> 0` extrapolation from `(1e-5, 1e-6)` at `l_out = 200`: `-1.657714973 + 0.176672005j`, `Re(s) = 0.06851249` (within `5.6e-8` of `y0 = 1e-7`).
  - Minor defects: (a) `stiff10_spread` (line 612) computes max distance from `pair[0]` rather than pairwise diameter; (b) at `l_out = 800`, inward growth `~exp(0.04 * 800) ~ 1e14` degrades float64 Newton steps near `1e-13`, causing slow 50-iteration runs.
- **Claim 2 (cataldo_wormhole_stability.py (`scripts/cataldo_wormhole_stability.py#L380-L383`), L431-L433 (`scripts/cataldo_wormhole_stability.py#L431-L433`)):** **Proved** throat asymptotics `c2(0) = 2`, `c1 ~ -4/y`, `c1/c2 ~ -2/y` give indicial exponents `0, 3` and exact `a2 = (c0(0) - s^2 w(0)) / 4`. **Computed** linear `y0` bias across `1e-3..1e-6`:
  - `isotropic`: slopes `0.1763`, `0.1758`, `0.1730` (`~0.18 y0`); extrap `0.86844843`. At `y0 = 1e-7`, float64 cancellation degrades `res` to `4.92e-3` and flips the slope.
  - `stiff:10`: slopes `-0.0564 + 0.3818j`, `-0.0566 + 0.3811j`, `-0.0573 + 0.3808j` (`|slope| = 0.385`).

### 5. Confirmed claims (3, 5, 6, 7)

- **Claim 3 (`computed` + `proved`):** cataldo_wormhole_stability.py (`scripts/cataldo_wormhole_stability.py#L492-L506`). Both disks lie strictly in `Im(s^2) > 0`, away from the negative-real branch cut of `_starts` (line 438), so `W(s^2)` is analytic inside both. Sampling `pts = 500, 1500, 3000, 6000` gives constant windings `1` (`max_dphi: 0.896 -> 0.075 rad`, `min_wn = 0.375`) and `0` (`max_dphi: 1.546 -> 0.129 rad`, `min_wn = 0.887`).
- **Claim 5 (`computed` miss; cause is `hypothesis`):** cataldo_wormhole_stability.py (`scripts/cataldo_wormhole_stability.py#L605`). Confirmed scale-16 nearest distances `0.1767` (`n=401`) and `0.1306` (`n=801`), `peak_y = 6.51`, `peak_l = 44.72`, `Re(s)/sqrt(3) = 0.0396`. The non-normality + slow-tail explanation is properly labeled `hypothesis` in PR 1167's residual risk.
- **Claim 6 (`proved`):** casimir-wormhole-zpe-reconciliation.md (`docs/notes/topics/casimir-wormhole-zpe-reconciliation.md#L349-L354`). Since `c1/c2 ~ -2/y`, `w(0) = 32/9`, `c2(0) = 2`, the Sturm-Liouville integrating factor `p(y) = exp(int c1/c2 dy) ~ y^-2` gives weight `W(y) ~ (16/9) y^-2`, so `int W |X|^2 dy` diverges at `y = 0` for `X(0) != 0`. A non-real eigenvalue rules out self-adjointness in any inner product that normalizes its modes.
- **Claim 7 (`proved` + `computed`):** casimir-wormhole-zpe-reconciliation.md (`docs/notes/topics/casimir-wormhole-zpe-reconciliation.md#L118-L126`); `arXiv:gr-qc/9710055` eqs. (19)-(21), (46)-(48) verified on TeX source. Relative shift `(32 pi^2 / 3) (4/700)^4 = 1.122e-7` (`1.1e-7 k`).

---

## Overstatements of evidence class

1. **Angular constraint as a mode-reconstruction check:** casimir-wormhole-zpe-reconciliation.md (`docs/notes/topics/casimir-wormhole-zpe-reconciliation.md#L342-L343`), cataldo_wormhole_stability.py (`scripts/cataldo_wormhole_stability.py#L535`), and the PR body state that `mode_constraints` checks the reconstructed mode against the angular Einstein equation. As proved above, it checks only the symbolic reduction identity, not `prob.mode()`.
2. **Stiffness law non-variational claim:** casimir-wormhole-zpe-reconciliation.md (`docs/notes/topics/casimir-wormhole-zpe-reconciliation.md#L349`) states "which no energy functional generates" without a proof (a pressure proportional to `X` can be conservative in 1D if it is a gradient; what rules out self-adjointness here is the non-real eigenvalue, not the bare phrase "proportional to the displacement").
3. **Throat-start shift magnitude:** casimir-wormhole-zpe-reconciliation.md (`docs/notes/topics/casimir-wormhole-zpe-reconciliation.md#L348`) and the PR body quote `2e-4 at y0 = 1e-3` in the `stiff:10` paragraph; `1.8e-4` is the `isotropic` shift, whereas `stiff:10` shifts by `3.9e-4` at `y0 = 1e-3` (`computed`).
4. **Gaussian free-fall ratio:** casimir-wormhole-zpe-reconciliation.md (`docs/notes/topics/casimir-wormhole-zpe-reconciliation.md#L148`) quotes `3.69e76` as the leading Gaussian ratio while using the Lorentzian-sampled density average (`3.71e76` with Gaussian averaging).

---

## Conjectures suggested by the evidence

1. **Adding the `a4 y^4` throat-series term eliminates the `O(y0)` root bias (`hypothesis`):** Because the indicial gap is `3`, including `a4 y^4` leaves `O(y0^6)` / `O(y0^5)` truncation error and seeds the `y^3` branch at `O(y0^3)` instead of `O(y0)`, eliminating the need for two-start Richardson extrapolation and avoiding the `y0 = 1e-7` float64 floor.
   - *Falsifier:* Root shift scaling slower than `O(y0^3)` after adding `a4 y^4`.
   - *Cheapest test:* Compute `a4` symbolically at `y = 0` for `isotropic` and `stiff:10` and measure `|s^2(1e-3) - s^2(1e-4)| / |s^2(1e-4) - s^2(1e-5)|` (`~1000` vs `10`).
2. **Stiffness-induced complex-pair bifurcation curve `C -> s^2(C)` for `C > 3.277` (`hypothesis`):** The `C = 10` pair (`-1.658 +- 0.177i`), `C = 6` candidate (`-0.727 +- 0.0166i`), and `C = 4` candidate (`-0.192`) lie on one continuous overstable branch emerging from the negative real axis above `C = 3.277`.
   - *Falsifier:* Winding count `0` around `-0.73 + 0.02j` at `C = 6` or a jump/discontinuity in `Im(s^2(C))` along `C in [3.5, 10]`.
   - *Cheapest test:* Continuation of `shooting_root` from `C = 10` down to `C = 4` in steps of `Delta C = 0.5` at `l_out = 200, y0 = 1e-5` (~15 s on the workstation).
3. **Rescaling `U(y) = X(y) / y` or `V(y) = X'(y) / y^2` yields a regular Sturm-Liouville norm at the throat (`hypothesis`):** Since `W(y) ~ y^-2` and even modes have `X'(y) = O(y)` while `X(0) != 0`, changing variable to the metric perturbation `d mu = (X' - nu' X) / r'` (regular and `O(1)` at `y = 0`) or projecting out the `y^0` throat constant may yield a finite weighted norm for variational bounds (`model-independent-stability`).
   - *Falsifier:* Transformed Sturm-Liouville weight remaining non-integrable (`~ y^-alpha`, `alpha >= 1`) on the regular even branch.
   - *Cheapest test:* Compute `c1/c2` of the ODE for `d mu(y)` at `y -> 0` in SymPy (~2 s).
