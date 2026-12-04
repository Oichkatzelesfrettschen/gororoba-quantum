# Red-Team Report: gororoba-quantum PR 1152

All Python/SymPy/NumPy checks ran on the compute workstation against detached `origin/cataldo-general-omega-stability` (`143198fdf`) in `a scratch directory`. No repository files were modified.

## Findings Ranked by Consequence

### 1. [FALSIFIED, computed] Claim 7: Commit `6b8f781b7` drops PR-lane coverage of all positive-$\omega$ search paths and `radial_signal_speed_sq_samples`
- **Location**: `tests/scripts/test_cataldo_wormhole_stability.py:24-56`
- **Evidence**: Running PR-lane pytest (`pytest -q -m "not audit"`) passes in 24.08 s (`8 passed, 2 deselected`). While `test_bronnikov_verdicts_small_grid` kills the `mutant_well=0` mutant and `test_phantom_ill_posed_small_grid` kills a well-posed phantom mutant (`check_part4.py`), moving `test_ghost_scalar_equivalence_and_phantom_ill_posedness` to `@pytest.mark.audit` leaves two fatal blind spots:
  - A mutant raising `RuntimeError` in `_background_lambdas` for `omega="1"`, `omega="3"`, `closure="isotropic"`, and `closure="bronnikov:*"` **passes every PR-lane test** (`check_part4.py`, Mutant 3).
  - A mutant flipping the sign of `radial_signal_speed_sq_samples` (`+1.5` instead of `-1.5`) **passes every PR-lane test** (`check_part4.py`, Mutant 4).
  - Neither the PR lane, `@pytest.mark.audit`, nor `validate()` (`scripts/cataldo_wormhole_stability.py:432-450`) asserts the $\omega = 3$ growth times (`0.6712`, `1.0731`), and `background_check()` has no pytest test.
  - Small-grid `(150, 300)` `("1", "slope")` runs in `3.17 s` (`tau = 0.845986`, within `1e-4` of `0.84605`) and `("3", "isotropic")` in `3.52 s` (`tau = 1.073072`), so restoring them fits the PR time budget.

### 2. [DEFECT, computed] Claim 2 mutant: Bronnikov `mutant_well = 6.0` opens a singular-throat essential-spectrum band, not a discrete smooth mode
- **Location**: `scripts/cataldo_wormhole_stability.py:317-348`, `docs/notes/topics/casimir-wormhole-zpe-reconciliation.md:238-240`
- **Evidence**:
  - **Transcription confirmed (`computed`)**: Transforming `generic_reduction()` for `("1", "bronnikov:1/2:2")` from $(y, X)$ to $(x, \eta = X/r)$ matches `_bronnikov_eq9` to `1.11e-16` (`check_part1.py`). All three `(a, n)` cases return `growing=False` on `(150, 300)` (`max_re_s2` in `[-1.9e-5, -5e-6]`).
  - **Mutant defect (`computed`)**: Because $h(x) = a x^n / r^n$ vanishes at $x = 0$, $x = 0$ is a singular point where the operator degenerates to multiplication by $c_0(0) = -U(0) + \text{well} = -1 + \text{well}$. Setting `mutant_well = 6.0` pushes the singular throat band above zero (`check_part2.py`: 5 positive eigenvalues at $N=150$, `[4.9902, 4.4045, 3.4744, 2.185, 0.6849]`; 6 at $N=300$, `[4.9953, 4.5306, 3.8168, 2.8028, 1.5511, 0.2039]`). The reported "$s^2 = 5.0$" converges only at $O(1/N)$ (`4.990176 -> 4.995308 -> 4.997717` for $N=150, 300, 600$) with eigenvector peaked at the first grid point $x_0 = O(1/N)$, and passes `_converged(..., tol=2e-3)` on `(150, 300)` only because `|4.9953 - 4.9902|/4.9953 = 1.02e-3 < 2e-3`. Lowering $U$ away from the singular throat (e.g. `-well * x^2 / r^6`) would test a genuine discrete mode instead of the singular endpoint.

### 3. [CODE DEFECT, computed] `_growing()` and `_search_item()` mishandle complex modes with $\operatorname{Re}(s^2) \le 0$
- **Location**: `scripts/cataldo_wormhole_stability.py:289-290`, `scripts/cataldo_wormhole_stability.py:377-379`
- **Evidence**: `_growing()` retains any eigenvalue with `abs(v.imag) > 1e-6` even when `v.real <= 0` (observed directly in `check_part3.py` at $\omega=3, p_x=4/r^5$: `-0.1914 + 0.0016j`). Line 377 then evaluates `abs(a[0][0] - b[0][0]) / a[0][0] < 2e-3` (always `True` when `a[0][0] < 0`, or `ZeroDivisionError` when `a[0][0] == 0`) and line 379 evaluates `np.sqrt(a[0][0])`, producing `NaN`. Does not trigger on the current 9 runs because their top modes are purely real positive or absent, but breaks any future search that encounters an overstable mode.

### 4. [PROSE DEFECT, proved] Sign contradiction in N3a prose for Regime III ($0 < \omega < 1$)
- **Location**: `docs/notes/topics/casimir-wormhole-zpe-reconciliation.md:163`
- **Evidence**: Line 163 states `"In 0 < omega < 1 both M and the ratio are negative"`. In $0 < \omega < 1$, both $M < 0$ and $I_V < 0$, so the signed ratio $I_V / (M c^2) = -(1 + \omega)/(\omega - 1) = (1 + \omega)/(1 - \omega)$ is **positive** (as shown immediately below on `docs/notes/topics/casimir-wormhole-zpe-reconciliation.md:172`: `+3` at $\omega = 1/2$, and checked in `scripts/cataldo_wormhole_ledger.py:485`). Only the un-negated fraction $(1+\omega)/(\omega-1)$ is negative.

### 5. [MINOR GAP, computed] Claim 1 weakened-$W$ mutant is absent from pytest
- **Location**: `scripts/cataldo_wormhole_stability.py:456-459`, `tests/scripts/test_cataldo_wormhole_stability.py:12-21`
- **Evidence**: `ggs_control_exact()` (`W = -3/(1+x^2)^2`, `proved` via SUSY partner $A A^\dagger$ of $V$) and `_control_item` (`tau/r0` in `[0.8460425, 0.8460452]` on the 4 grids vs `0.846`, `computed`) both verify. However, the weakened-$W$ mutant (`W = -1/(1+x^2)^2`) runs only in `run_self_test()`, not in pytest.

## Claim-by-Claim Verdict Table

| Claim | Status | Class | Basis |
|---|---|---|---|
| 1. GGS ghost-scalar control | Confirmed (minor test gap) | `proved` / `computed` | `ggs_control_exact()`, `check_part1.py`: `tau/r0 = 0.846045` on `(1200, 2.0)` vs `0.846` |
| 2. Bronnikov 2013 stable control | Split: eq. 9 exact; mutant is singular-throat band | `computed` | `check_part1.py` (`1.11e-16` match to `generic_reduction`); `check_part2.py` (band of 5–6 modes, $O(1/N)$ to $5.0$) |
| 3. Declared response consistency | Confirmed | `proved` | `check_part2.py`: SymPy `div_y == 0` with `n_prime`; Bianchi implies $G^\theta{}_\theta = \kappa \delta p_t$; even-mode throat regularity exact |
| 4. Bounded search verdicts | Confirmed (`_growing` bug latent) | `computed` | `check_part3.py`: `(3, slope) 0.671203`, `(3, iso) 1.073070`, `(1, slope) 0.846042`, `(1, iso) 0.980864`, `(-3/2)` ratio `4.008 / 4.010` |
| 5. Ledger identities & lateral bound | Equations confirmed; prose sign error on line 163 | `proved` / `computed` | `check_part2.py`: SymPy $R_{\hat{\theta}\hat{t}\hat{\theta}\hat{t}}$, $R_{\hat{\theta}\hat{r}\hat{\theta}\hat{r}}$ exact; argmax at $r_0$ for $r_s/r_0 \in [1.05, \infty]$; `r0_min = 97509.223 km` |
| 6. Archive verdicts & Lifshitz bound | Confirmed | `computed` | `check_part2.py`: fixed-length ratio `1.38652`, gap `45.569` orders; exclusions stated at `docs/notes/topics/chatgpt-archive-verified-results.md:142` |
| 7. Time-budget commit `6b8f781b7` | **Falsified** | `computed` | `check_part4.py`: Mutants 3 & 4 survive all PR-lane tests |

## Answers to Brief Questions

1. **Weakest claim and deciding computation**:
   - **Claim 7** is the weakest (falsified by `check_part4.py` Mutants 3 and 4: raising `RuntimeError` for `omega in ("1", "3")` or `closure != "slope"` passes all PR-lane tests).
   - Among the physics/numerical claims, **Claim 2's mutant** is weakest: the single computation inspecting eigenvalues and eigenvectors of `_bronnikov_eq9(0.5, 2, 6.0)` at $N \in \{150, 300, 600\}$ (`check_part1.py`, `check_part2.py`) shows $s^2 \to 5.0$ is the $O(1/N)$ edge of a singular-throat essential-spectrum band caused by $h(0) = 0$, not an isolated smooth eigenmode.

2. **Does a matching static geometry with a different matter model explain why one metric shows three dynamics (Claim 4 vs Claims 1–2)?**
   - **Yes (`proved` / `computed`)**. The static metric fixes only the background stress $(\rho_0, p_{r0}, p_{t0})$ via $G^a{}_b = \kappa T^a{}_b$, leaving the linearized constitutive response $(\delta p_r, \delta p_t) = (\alpha \delta\rho + p_x X, \beta_t \delta\rho + q_x X)$ undetermined. In `generic_reduction()` (`check_part3.py`), $\alpha$ alone fixes the principal symbol (radial signal speed squared $c_r^2 = \alpha$), and $(\alpha, p_x)$ fix the throat potential coefficient:
     $$A_0(0) = e^{2\nu(0)} \left[1 + \frac{\alpha(\omega - 1)}{\omega} - \frac{p_x(0)}{2}\right], \qquad e^{2\nu(0)} = \left(\frac{\omega}{\omega+1}\right)^{\omega-1}.$$
   - On the Ellis metric ($\omega = 1$), the ghost scalar ($\alpha=1, \beta_t=-1, p_x=0$), isotropic barotropic fluid ($\alpha=\beta_t=1, p_x=0$), and Bronnikov dust+EM ($\alpha=h(x)$ with $h(0)=0$, $p_x = 4(1+h)/r^5 \implies A_0(0)=-1$) share the same static background yet generate three distinct operators and spectra.

3. **Conjecture on stability across declared closures**:
   - **Conjecture (`hypothesis`, backed by exact symbol + `check_part2.py`/`check_part3.py` scans)**: For Cataldo's $\omega > 0$ branch in the comoving even-mode gauge, **no purely barotropic radial closure ($\alpha = \omega > 0, p_x = 0$) can be stabilized by any tangential response $\beta_t$**. Because $A_0(0) = e^{2\nu(0)}\omega > 0$ is independent of $\beta_t$, the top growing mode satisfies $s^2 > e^{2\nu(0)}$ across all tested $\beta_t \in [-5, 100]$, approaching $e^{2\nu(0)}$ from above as $\beta_t \to +\infty$ (`1.000025` vs `1` at $\omega=1$; `0.57504` vs `9/16 = 0.5625` at $\omega=3$). Stabilizing a well-posed ($\alpha > 0$) even mode requires a **non-barotropic radial stiffness** $p_x(0) > 0$; $A_0(0) \le 0$, i.e. $p_x(0) \ge 2(1 + \alpha(\omega-1)/\omega)$ ($2$ at $\omega=1$, $6$ at $\omega=3$ for $\alpha=\omega$), is sufficient (kinetic energy lowers the actual onset: stabilization occurs by $p_x = 4/r^5$ at both $\omega = 1$ and $\omega = 3$ in `check_part3.py`).
   - **Falsifier**: Either a closure with $\alpha = \omega > 0, p_x = 0$ and some $\beta_t(r)$ that eliminates all growing even modes on converged grids, or a growing even mode when $A_0(y) \le 0$ everywhere with $\alpha > 0$.
   - **Cheapest test**: Run `_spectrum` on `(150, 300)` at $\omega = 3, \alpha = 3, p_x = 0$ with radial-dependent $\beta_t(y) = c_0 + c_1/r^2$ over $c_0, c_1 \in \{-10, 0, 10, 100\}$ and check whether $\max \operatorname{Re} s^2$ ever drops below $9/16$ (< 5 s on the compute workstation).

4. **Summary of defects (`file:line`)**:
   - `tests/scripts/test_cataldo_wormhole_stability.py:24-56`: PR lane omits `omega=1` slope, `omega=3`, `isotropic`, `bronnikov`-comoving, `background_check`, and `radial_signal_speed_sq_samples` checks.
   - `scripts/cataldo_wormhole_stability.py:333` & `docs/notes/topics/casimir-wormhole-zpe-reconciliation.md:239`: Bronnikov mutant shifts $U(0)$ at the $h(0)=0$ singularity, creating a non-convergent band topped by $O(1/N)$ endpoint $s^2 = 5.0$ rather than a smooth discrete mode.
   - `scripts/cataldo_wormhole_stability.py:289-290`, `scripts/cataldo_wormhole_stability.py:377-379`: `_growing()` admits `v.real <= 0` with `abs(v.imag) > 1e-6`, causing wrong sign/zero division and `NaN` `sqrt` in `_search_item()`.
   - `docs/notes/topics/casimir-wormhole-zpe-reconciliation.md:163`: Prose says `"both M and the ratio are negative"` in $0 < \omega < 1$, contradicting the signed ratio $+3 > 0$ in line 172.
