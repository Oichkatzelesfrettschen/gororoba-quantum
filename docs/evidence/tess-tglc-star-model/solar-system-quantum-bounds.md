# First-principles quantum hardware bounds, classical operator factorizations, and TESS-Gaia architecture audit

Pre-registered prediction record: [PREDICTIONS-solar-system-quantum-bounds.md](PREDICTIONS-solar-system-quantum-bounds.md).
Producer and validator: [solar_system_quantum_bounds.py](../../../scripts/solar_system_quantum_bounds.py).
Retained deterministic output: [solar-system-quantum-bounds.json](solar-system-quantum-bounds.json).
Shared primitives and factorized operators: [primitives.py](../../../gororoba_quantum/tess/primitives.py) and
[operator_factorization.py](../../../gororoba_quantum/tess/operator_factorization.py).
Focused test suite: [test_tess_primitives_and_factorization.py](../../../tests/test_tess_primitives_and_factorization.py).

## Verdict on the universal negative claim ($C_0$)

Universal claim tested ($C_0$): every quantum algorithm executing on current quantum hardware runs slower in wall-clock
time than classical hardware on archival solar-system object searches across TESS full-frame cubes, Gaia astrometric
transit catalogs, and multi-epoch orbit-linking datasets, across every solar-system body class.

$C_0$ survives every falsification attempt across all $9 \times 6 \times 5 = 270$ `(device, algorithm, regime)` cells
([solar-system-quantum-bounds.json](solar-system-quantum-bounds.json)). Across the entire matrix, the tightest physical
upper bound on quantum-to-classical wall-clock speedup reads:

$$\mathcal{S}_{\max} = \max_{d, a, r} \frac{T_{\text{classical}}(a, r)}{T_{\text{quantum}}(d, a, r)} = 1.6786 \times 10^{-4} < 1, \qquad \mathcal{S}_{\min} = 9.5498 \times 10^{-32}.$$

Current quantum processors therefore operate at least $5,957\times$ slower than an RTX 4090 Laptop GPU even under
optimistic physical lower bounds that omit transpiler routing expansion, classical host-to-control-electronics waveform
compilation, and mid-run recalibration pauses.

Decomposing the archival search operator into its constituent algebraic terms simultaneously exposes four concrete
classical advances that survive numerical falsification:

1. **Observer-coupled perspective bound and 5-sheet radial-rate demodulation**: derives the bilinear coupling
   $(\mathbf{v}_\perp v_{\oplus,\parallel} + \mathbf{v}_{\oplus,\perp} v_\parallel) / \Delta_0^2$ between Earth's orbital
   velocity and an unknown target radial velocity, refuting the hypothesis in [cd-bridge-results.md](cd-bridge-results.md)
   that rigid zero-velocity parallax demodulation holds below $0.10\text{ px}$ down to $15\text{ au}$ (actual RK4
   supremum $0.4246\text{ px}$ at $15\text{ au}$ opposition, dropping below $0.10\text{ px}$ at $\Delta_0 \ge 25\text{ au}$),
   and restores $< 0.10\text{ px}$ Chebyshev linearity down to $r_0 = 12\text{ au}$ ($\Delta_0 = 11\text{ au}$,
   $0.0907\text{ px}$ opposition and $0.0185\text{ px}$ quadrature) using five discrete radial-rate sheets.
2. **Exact shift-normalized dyadic interval-DAG (`DyadicTrackTree`)**: evaluates all $M$ rounded shift-and-stack tracks
   in bottom-up 4-tuple merge order `(left_id, right_id, step_dx, step_dy)`, matching
   [blind_search.py](../../../gororoba_quantum/tess/blind_search.py) `shift_sum` bit-for-bit on `int64` cubes ($0$
   discrepancy) and within $5.68 \times 10^{-14}$ on `float64` cubes while reducing 2D image additions by $9.20\times$ at
   $30\text{ au}$ (`82,195` vs `756,189`) and $9.48\times$ at $15\text{ au}$ (`619,730` vs `5,873,553`).
3. **Bresenham subpixel staircase saturation law and multi-segment partial-sum factorization**: proves that mid-sector
   nearest-integer rounding $\lfloor \xi(\tau_t) \rceil$ generates $O(L)$ subpixel staircase phases per discrete slope on
   an interval of length $L$, capping raw bottom-up dyadic addition compression near $9.2\times\text{--}9.5\times$
   independent of $M$, while multi-segment partial-sum factorization over cross-sector orbit families with full-sector
   multiplicity $K_w \ge 25$ achieves $> 3\times\text{--}18\times$ gather reduction.
4. **Profiled 6-parameter linear inverse-distance plus solar-gravity trajectory solver (`fit_heliocentric_linear_track`)**:
   combines exact $4 \times 4$ pivoted-QR generalized least squares over tangent-plane states
   $(\xi_0, \eta_0, \omega_\alpha, \omega_\delta)$ with fifth-order heliocentric Lagrange $(f, g)$ gravitational series
   over $(\pi_\Delta, \gamma_r)$, recovering main-belt ($2.5\text{ au}$, $0.00143\text{ px}$ residual vs $50.06\text{ px}$
   straight-track error), Centaur ($12\text{ au}$, $1.36 \times 10^{-8}\text{ px}$), Kuiper-belt ($40\text{ au}$,
   $1.20 \times 10^{-11}\text{ px}$), and unbound hyperbolic interstellar ($e > 1$, $25\text{ au}$,
   $8.71 \times 10^{-11}\text{ px}$) trajectories with relative inverse-distance error below $3 \times 10^{-5}$.

---

## 1. First-principles six-coefficient decomposition

Every quantum algorithm mapping an archival astronomical dataset of $N_{\text{data}}$ classical records onto a
hypothesis space of size $M$ obeys a lower bound on wall-clock execution time governed by six physical and algorithmic
coefficients:

$$T_{\text{quantum}} \ge T_{\text{job}} + N_{\text{shots}}(M, \gamma_{\text{coh}}, G_{\text{step}}, \delta_{\text{read}}, \kappa_{\text{cond}}) \cdot \left(t_{\text{floor}} + D_{\text{2q}} \tau_{\text{2q}}\right).$$

1. **Input-loading gate slope ($\alpha_{\text{load}}$)**: archival TESS calibrated pixels and Gaia focal-plane transit
   records reside in classical memory. Hardware quantum random-access memory (coherent superposition lookup in
   $O(\operatorname{polylog} L)$ physical gate depth) is absent from every retained quantum processor. Optimal
   QRAM-free unary-iteration quantum read-only memory (QROM) lookup over an $L_{\text{table}}$-entry classical table
   requires $G_{\text{QROM}} \ge 2(L_{\text{table}} - 1)$ two-qubit entangling gates per oracle call
   ($\alpha_{\text{load}} = 2$ CZ gates per addressable record).
2. **Hardware step-time ratio ($\beta_{\text{clock}} = T_{\text{shot}} / T_{\text{cl,trial}}$)**: per-shot repetition and
   active-reset floors span $7.62\ \mu\text{s}$ on IQM Resonance, $21.34\text{--}21.88\ \mu\text{s}$ on IBM Heron r2,
   $27.4\text{--}56.8\ \mu\text{s}$ per two-photon coincidence window on Quandela, and $530\ \mu\text{s}$ on Tuna-17.
   Classical GPU evaluation requires $1.7086 \times 10^{-6}\text{ s}$ per 6D two-sector orbit member
   ([blind-s19-ccd3-wide-pattern-census-results.md](blind-s19-ccd3-wide-pattern-census-results.md)) and
   $2.4 \times 10^{-11}\text{ s}$ per pixel-track shift evaluation ([detection-budget.md](detection-budget.md)).
3. **Per-gate decoherence rate ($\gamma_{\text{coh}} = -\ln(1 - \epsilon_{\text{2q}})$)**: after $k$ coherent amplitude-
   amplification iterations of $G_{\text{iter}}$ routed two-qubit gates each, marked-state signal excess above the
   $1/M$ maximally mixed background satisfies
   $\Delta P(k) \le e^{-k \gamma_{\text{coh}} G_{\text{iter}}} \sin^2((2k + 1)\arcsin(M^{-1/2}))$. Maximizing
   $\Delta P(k)$ caps coherent iterations at $k_\star \approx (\gamma_{\text{coh}} G_{\text{iter}})^{-1}$. When
   $k_\star \ll \frac{\pi}{4}\sqrt{M}$, the quadratic Grover speedup collapses to linear sampling with inflated constant
   factor:
   $$N_{\text{shots}} \ge \frac{\delta_{\text{read}}}{\Delta P(k_\star) + M^{-1}} \approx \frac{e^2 (\gamma_{\text{coh}} G_{\text{iter}})^2 \delta_{\text{read}}}{4} M.$$
   On IQM Garnet ([garnet_grover_depth_sedenion_walsh_analysis.json](../../../results/iqm/garnet_grover_depth_sedenion_walsh_analysis.json)),
   measured 3-qubit Grover retention decays as $\lambda_1 = 0.830646$, $\lambda_2 = 0.729867$, $\lambda_3 = 0.519077$
   at $14, 28, 42$ CZ gates, exhibiting negative second-difference curvature $f_{\text{raw}} = -0.122238$ faster than
   memoryless geometric depolarization due to coherent phase over-rotation and spectator crosstalk.
4. **Readout variance multiplier ($\delta_{\text{read}} = (1 - 2 e_{\text{ro}})^{-2}$)**: terminal assignment error
   $e_{\text{ro}}$ attenuates binary contrast by $(1 - 2 e_{\text{ro}})$, multiplying required shot counts by
   $\delta_{\text{read}}$ on gate-model devices and by $\eta_{\text{trans}}^{-2}$ for two-photon postselection on linear-
   optical meshes.
5. **Linear-system spectral condition factor ($\kappa_{\text{cond}} = \sigma_{\max}(A) / \sigma_{\min}(A)$)**: TGLC's
   $m \times 532$ ePSF plus background design matrix exhibits $\sigma_{\min}/\sigma_{\max} = 2.159 \times 10^{-5}$
   ($\kappa_{\text{cond}} = 4.6318 \times 10^4$, [README.md](README.md)). Quantum singular-value transformation (QSVT)
   and HHL linear solvers incur $\Omega(\kappa_{\text{cond}})$ coherent block-encoding depth per shot plus
   $\Omega(n_{\text{cols}} / \epsilon^2)$ tomographic shots to extract all $532$ classical ePSF grid weights needed by
   downstream pixel subtraction, whereas classical `DGELSY` solves each frame in $12\text{ ms}$.
6. **Post-detection data-processing indicator ($\eta_{\text{DPI}} = 0$)**: pre-detection quantum interferometry
   (Tsang 2011; Gottesman, Jennewein, and Croke 2012) achieves super-resolution only when stellar photons interfere
   coherently prior to projective focal-plane collapse. Archival TESS FITS images and Gaia transit centroids store
   classical post-measurement photoelectron counts. By the quantum data-processing inequality for quantum Fisher
   information, re-encoding classical floating-point intensities into thermo-optic Mach-Zehnder interferometer phases on
   `qpu:belenos` or `qpu:ascella` recovers zero pre-detection phase information ($\eta_{\text{DPI}} = 0$; see also the
   four-input nuller throughput bounds in [cd-astro-nulling/README.md](../cd-astro-nulling/README.md)).

### Calibrated parameters of the nine retained quantum processors

Every value below is extracted deterministically from [targets-v2.json](../heron_platform/targets-v2.json),
[hardware.json](../iqm/hardware.json), [catalogue.json](../quandela/catalogue.json),
[box_kite_tuna_17_pre_t0_analysis.json](../../../results/quantum_inspire/box_kite_tuna_17_pre_t0_analysis.json), and
[garnet_grover_depth_sedenion_walsh_analysis.json](../../../results/iqm/garnet_grover_depth_sedenion_walsh_analysis.json)
(routing and approval rules in [machine-routing.md](../../notes/machine-routing.md)):

| Device | Substrate | Usable qubits / modes | $\tau_{\text{2q}}$ | $\epsilon_{\text{2q}}$ | $\gamma_{\text{coh}}$ | $e_{\text{ro}}$ | $\delta_{\text{read}}$ | Shot floor $t_{\text{floor}}$ | $k_\star$ ($128$ CZ) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `ibm_fez` | Heavy-hex transmon | 155 q | 68.0 ns | 0.00245 | 0.00245 | 0.0101 | 1.042 | 21.34 us | 4 |
| `ibm_kingston` | Heavy-hex transmon | 153 q | 68.0 ns | 0.00190 | 0.00190 | 0.0095 | 1.039 | 21.38 us | 5 |
| `ibm_marrakesh` | Heavy-hex transmon | 147 q | 68.0 ns | 0.00277 | 0.00277 | 0.0154 | 1.064 | 21.88 us | 4 |
| `emerald` | Square-grid transmon | 54 q | 40.0 ns | 0.00278 | 0.00278 | 0.0121 | 1.050 | 7.62 us | 4 |
| `garnet` | Square-grid transmon | 20 q | 40.0 ns | 0.00593 | 0.00594 | 0.0196 | 1.083 | 7.62 us | 2 |
| `sirius` | Star-resonator transmon | 16 q | 312.0 ns | 0.08731 | 0.09135 | 0.0180 | 1.076 | 7.62 us | 1 |
| `tuna_17` | Ninja-star transmon | 17 q | 60.0 ns | 0.03464 | 0.03526 | 0.0340 | 1.151 | 530.00 us | 1 |
| `qpu:belenos` | Photonic MZI mesh | 12 p / 24 m | 56.80 us | 0.17500 | 0.19237 | 0.9403 | 280.577 | 56.80 us | 0 |
| `qpu:ascella` | Photonic MZI mesh | 6 p / 12 m | 27.43 us | 0.12720 | 0.13605 | 0.9477 | 365.592 | 27.43 us | 0 |

### Analytical fault-tolerant crossover thresholds

Setting $\mathcal{S} = T_{\text{classical}} / T_{\text{quantum}} = 1$ yields the exact hardware capabilities required
before any quantum processor can reach wall-clock parity with a single RTX 4090 GPU:

- **Cross-sector wide Keplerian orbit search (`R3`, $M = 8.8585 \times 10^{10}$ two-sector members,
  $T_{\text{cl}} = 1.5136 \times 10^5\text{ s}$ per realization, $G_{\text{iter}} = 512$ logical two-qubit gates)**:
  - Ideal Grover iteration count: $k_{\text{ideal}} = \frac{\pi}{4}\sqrt{M} = 2.3376 \times 10^5$.
  - Required coherent logical two-qubit gate depth: $D_{\text{2q}}^\star = k_{\text{ideal}} G_{\text{iter}} = 1.1969 \times 10^8$.
  - Required logical two-qubit gate error rate: $\epsilon_{\text{2q}}^\star \le 1 / D_{\text{2q}}^\star = 8.355 \times 10^{-9}$
    ($2.27 \times 10^5\times$ lower than `ibm_kingston`'s physical CZ median).
  - Required logical two-qubit gate duration (assuming coherent QRAM or implicit analytic ephemeris without pixel lookup):
    $\tau_{\text{2q,logical}}^\star \le 1.265\text{ ms}$ across at least $160$ error-corrected logical qubits.
- **Single-sector CCD shift-and-stack (`R1`, $190 \times 2048^2$ float32 pixels, $T_{\text{cl}} = 64.0\text{ s}$)**:
  - Coherent QRAM addressing bandwidth required to query the pixel cube $k_{\text{ideal}} = 1.015 \times 10^5$ times
    inside $64.0\text{ s}$: $B_{\text{QRAM}}^\star = 8.089 \times 10^{13}\text{ bits/s}$ ($80.9\text{ Tbit/s}$ coherent
    superposition read bandwidth).

---

## 2. Walkthrough of interconnected repository components

### Four-layer package architecture in `gororoba_quantum/tess/`

[gororoba_quantum/tess/__init__.py](../../../gororoba_quantum/tess/__init__.py) organizes the 19 modules of
`gororoba_quantum/tess/` into four layers:

```
Layer 1: Shared Primitives (primitives.py)
  SCIENCE_COLUMNS/ROWS, SATURATION_LIMIT_E_S, BLEED_DILATION_ROWS, MAD_TO_SIGMA,
  on_science_pixels, validate_gaia_identifiers, sha256_is_odd, sample_epsf_patch,
  temporal_exclusion_slice
        |
        +---> Layer 2: Vendored TGLC Star Model & Frame Binning
        |       epsf.py, ffi.py, utills.py, zone_Check.py (TGLC 0.8.1 ePSF solver)
        |       field_reader.py (4x 84-px TESScut mosaic), ffi_field.py (whole-CCD 3-hr binning)
        |
        +---> Layer 3: Astrometric Registration, Injection & Forced Track Photometry
        |       gaia_calibration.py, recovery.py, remote_template.py
        |       path_photometry.py, calibration.py, paired.py
        |       dyadic_calibration.py (self_exclusion_band, Walsh-Hadamard 2^n null)
        |       gls_photometry.py (2x2 Gauss-Markov GLS, Huber M-estimator, multisector IVW)
        |
        +---> Layer 4: Blind Moving-Object Search & Factorized Classical Operators
                blind_search.py (clean_cube, matched_filter, Huber score_images, shift_sum)
                operator_factorization.py (coupled_perspective_bound_px, 5-sheet radial demod,
                                           DyadicTrackTree, segmented_partial_sum_gain,
                                           fit_heliocentric_linear_track)
```

### Evidence pipeline in `docs/evidence/tess-tglc-star-model/`

- **Star subtraction and photometry validation**: [README.md](README.md) certifies bit-for-bit numerical equivalence of
  the Python 3.14 TGLC port against stock TGLC 0.8.1 (`5.0e-12` relative difference).
  [detector-falsification.md](detector-falsification.md) and [gls-walsh-results.md](gls-walsh-results.md) measure the
  2D self-exclusion band $r \le 2R / (t_{\max} - t_{\min})$ across known solar-system tracks (`TNO-2`, `2015 BP519`,
  `ED138`), motivating the widened $t_{\max} = 5.0\text{ d}$ temporal background window and pixel-level GLS weights.
- **Single-sector and cross-sector blind search**: [detection-budget.md](detection-budget.md) establishes the
  $1.3 \times 10^{11}\text{ float/s}$ memory-traffic bound for single-sector 3-hour shift-and-stack;
  [search-limits-inventory.md](search-limits-inventory.md) and [grid-cost.tsv](search-limits/grid-cost.tsv) catalog
  26 scope limits (`L01`--`L26`) across all solar-system populations;
  [blind_s19_ccd3_cross_score.py](blind_s19_ccd3_cross_score.py),
  [blind-s19-ccd3-narrow-census-results.md](blind-s19-ccd3-narrow-census-results.md), and
  [blind-s19-ccd3-wide-pattern-census-results.md](blind-s19-ccd3-wide-pattern-census-results.md) implement and size two-
  sector (59 and 73) 6D Keplerian family linking ($7.96 \times 10^7$ narrow members; $8.86 \times 10^{10}$ wide both-
  sector members, hitting an 876-GPU-day per-member gather wall for 1,000 null realizations).

---

## 3. Ultra-detailed re-scope: pinpointed deficiencies and resolutions

| ID | Component and location | Pinpointed deficiency, conflict, or gap | Resolution status |
|---|---|---|---|
| D-01 | `paired.py`, `field_reader.py`, `ffi_field.py`, `dyadic_calibration.py`, `path_photometry.py`, `calibration.py`, `gaia_calibration.py`, `gls_photometry.py`, `blind_search.py` | Nine modules duplicated detector bounds `(45, 2092)` and `(1, 2048)`, saturation `80000.0`, bleed dilation `7`/`15`, `MAD_TO_SIGMA = 1.4826`, Gaia ASCII identifier validation, `sha256_is_odd`, `11 + 2 * (...)` ePSF `map_coordinates` evaluation, and temporal exclusion-tube slicing | **Resolved**: consolidated into [primitives.py](../../../gororoba_quantum/tess/primitives.py) with all nine modules delegating to it and re-exporting public symbols |
| D-02 | [calibration.py](../../../gororoba_quantum/tess/calibration.py) filesystem permissions | Tracked file carried restrictive mode `0600` instead of standard repository `0644`, and `calibration.background` returns `(NaN_patch, NaN_noise)` on empty window sides whereas `matched_patch` and `gls_matched_patch` return `None` | **Resolved**: normalized mode to `0644` and preserved both return contracts explicitly via `temporal_exclusion_slice` + regression test |
| D-03 | [blind_s19_ccd3_cross_score.py](blind_s19_ccd3_cross_score.py) lines 949, 1037, 1150, 1622 | Three `mypy` static type errors on `main` (`info["members"]` typed as `object`, `Scorer.uw` switching between `np.ndarray` and `torch.Tensor`, and `np.savez` unpacked dictionary value typing) | **Resolved**: annotated `slabs`, `census`, `Scorer.uw`, and `payload` cleanly; `mypy` passes across all 22 checked files |
| D-04 | [cd-bridge-results.md](cd-bridge-results.md) line 55 and [blind_search.py](../../../gororoba_quantum/tess/blind_search.py) `L01` (`30 au` floor) | Unmeasured hypothesis claimed `< 0.10 px` linearity down to `15 au` under rigid parallax demodulation, omitting the bilinear observer-target radial-parallax coupling | **Resolved**: falsified below `26 au`, derived exact `coupled_perspective_bound_px`, and restored `< 0.10 px` down to `12 au` via 5-sheet radial demodulation in [operator_factorization.py](../../../gororoba_quantum/tess/operator_factorization.py) |
| D-05 | [blind_search.py](../../../gororoba_quantum/tess/blind_search.py) `shift_sum` vs [search-limits/grid-cost.tsv](search-limits/grid-cost.tsv) | Brute-force `shift_sum` executes $(N_t - 1) M$ 2D frame additions without sharing sub-interval partial sums across overlapping shift prefixes | **Resolved**: implemented exact bottom-up `DyadicTrackTree` (`9.20x`--`9.48x` addition reduction, `0` int64 error) and `segmented_partial_sum_gain` |
| D-06 | [blind_search.py](../../../gororoba_quantum/tess/blind_search.py) `L04`, `L05`, `L22` | Tangential escape-disk straight-track model rejects hyperbolic interstellar bodies ($v > v_{\text{esc}}$) and incurs $50.06\text{ px}$ single-sector curvature error at $2.5\text{ au}$ | **Resolved**: implemented 6-parameter `fit_heliocentric_linear_track` covering bound and hyperbolic ($e > 1$) solar-system trajectories |
| D-07 | [gororoba_quantum/tess/__init__.py](../../../gororoba_quantum/tess/__init__.py) and [docs/README.md](../../README.md) | Package docstring and documentation map described only the vendored TGLC 0.8.1 port, leaving 15 photometry, search, factorization, and quantum-bound modules unmapped | **Resolved**: updated both files to document all four package layers and link this record |
| D-08 | [blind_s19_ccd3_cross_score.py](blind_s19_ccd3_cross_score.py) `prefilter_model` on wide slab 6 (`55`--`80 au`) | Slab-center parameterization has infeasible radial velocity on wide slab 6, producing `NaN` affine prefilter coefficients and dropping slab 6 silently ([blind-s19-ccd3-wide-pattern-census-results.md](blind-s19-ccd3-wide-pattern-census-results.md)) | **Scoped in roadmap (Phase 2, Item R-04)**: anchor `prefilter_model` at the centroid of admitted Halton points rather than the raw unit-cube midpoint |

---

## 4. Sanity check against pre-registered predictions

Pre-registered predictions in [PREDICTIONS-solar-system-quantum-bounds.md](PREDICTIONS-solar-system-quantum-bounds.md)
remain untouched as committed prior to execution. Four predictions hold (`P-Q1`, `P-Q2`, `P-Q3`, `P-C3`), and two
classical threshold predictions (`P-C1`, `P-C2`) miss for exact structural reasons that expose deeper physical and
combinatorial laws:

- **`P-Q1` and `$C_0$` (hold)**: all $270$ `(device, algorithm, regime)` cells satisfy $\mathcal{S} < 10^{-3}$; the
  global maximum is $\mathcal{S}_{\max} = 1.6786 \times 10^{-4}$ (`emerald`, `Q4`, `R3`).
- **`P-Q2` (holds)**: noise-capped coherent Grover iteration counts for a minimal $128$-CZ QRAM-free oracle read
  $k_\star = 5$ (`ibm_kingston`), $4$ (`ibm_fez`, `ibm_marrakesh`, `emerald`), $2$ (`garnet`), and $1$ (`sirius`,
  `tuna_17`), all within $[1, 8]$; Garnet's measured $f_{\text{raw}} = -0.122238 < 0$ lies below geometric
  depolarization.
- **`P-Q3` (holds)**: fault-tolerant parity on `R3` requires $\epsilon_{\text{2q}}^\star = 8.355 \times 10^{-9} < 10^{-8}$
  and $D_{\text{2q}}^\star = 1.197 \times 10^8 > 10^8$; `R1` QRAM parity requires
  $B_{\text{QRAM}}^\star = 8.089 \times 10^{13}\text{ bits/s} > 10^{12}\text{ bits/s}$.
- **`P-C1` (missed on rigid 15 au threshold; causal coupling law confirmed on fresh radii)**: pre-registered `P-C1`
  predicted $< 0.10\text{ px}$ at $\Delta_0 \ge 15\text{ au}$ under zero-velocity rigid parallax-and-gravity
  demodulation using the stationary-observer AM-GM bound $\mu_\odot T^2 / (8 \theta_{\text{px}} r_0 \Delta_0^2)$. Vector
  RK4 integration across the 3D escape sphere yields $0.4246\text{ px}$ at $15\text{ au}$ opposition and
  $0.3869\text{ px}$ at $15\text{ au}$ quadrature, refuting both `P-C1` and [cd-bridge-results.md](cd-bridge-results.md)
  below $26\text{ au}$. Expanding the gnomonic quotient $\mathbf{p}_\perp / (\mathbf{p} \cdot \mathbf{n}_0)$ reveals the
  exact surviving quadratic term
  $$\mathbf{c}_2(\mathbf{v}) = \frac{-\mathbf{v}_\perp v_\parallel + \mathbf{v}_\perp v_{\oplus,\parallel} + \mathbf{v}_{\oplus,\perp} v_\parallel}{\Delta_0^2},$$
  which exceeds the self-perspective bound by $\approx \sqrt{2 r_0 / 1\text{ au}}$ because Earth's orbital speed
  $v_\oplus = 0.017202\text{ au/d}$ modulates unknown target radial motion $v_\parallel \tau$. The resulting closed-form
  `coupled_perspective_bound_px` dominates every primary and fresh (`12`, `26`, `40 au`) RK4 supremum within $0.65\%$ to
  $7.4\%$, confirms $< 0.10\text{ px}$ for rigid demodulation at $\Delta_0 \ge 25\text{ au}$ ($0.0973\text{ px}$ at
  $r_0 = 26\text{ au}$ opposition), and motivates 5-sheet radial-rate demodulation, which restores $< 0.10\text{ px}$
  down to $r_0 = 12\text{ au}$ ($0.0489\text{ px}$ at $15\text{ au}$ opposition; $0.0907\text{ px}$ at $12\text{ au}$
  opposition):

  | $r_0$ (au) | Geometry | $\Delta_0$ (au) | Raw apparent (px) | Rigid demod RK4 (px) | Coupled bound (px) | 5-sheet radial demod (px) |
  |---:|---|---:|---:|---:|---:|---:|
  | 9.0 | opposition | 8.00 | 3.4530 | 1.7535 | 1.8209 | 0.2046 |
  | 12.0 (fresh) | opposition | 11.00 | 1.7927 | 0.7830 | 0.8187 | 0.0907 |
  | 12.0 (fresh) | quadrature | 11.96 | 13.5625 | 0.6883 | 0.6927 | 0.0185 |
  | 15.0 | opposition | 14.00 | 1.1255 | 0.4246 | 0.4467 | 0.0489 |
  | 15.0 | quadrature | 14.97 | 10.5925 | 0.3869 | 0.3908 | 0.0095 |
  | 20.0 | opposition | 19.00 | 0.6519 | 0.1955 | 0.2074 | 0.0224 |
  | 26.0 (fresh) | opposition | 25.00 | 0.4165 | 0.0973 | 0.1041 | 0.0111 |
  | 30.0 | opposition | 29.00 | 0.3321 | 0.0668 | 0.0717 | 0.0076 |
  | 40.0 (fresh) | opposition | 39.00 | 0.2180 | 0.0315 | 0.0341 | 0.0036 |
  | 50.0 | quadrature | 49.99 | 3.0200 | 0.0179 | 0.0185 | 0.0003 |

- **`P-C2` (exact parity confirmed; compression saturates at $9.20\times\text{--}9.48\times$)**: `DyadicTrackTree`
  achieves $0$ `int64` discrepancy and $5.68 \times 10^{-14}$ `float64` discrepancy against `shift_sum`, while addition
  compression reads $9.20\times$ at $30\text{ au}$ (`4,001` tracks) and $9.48\times$ at $15\text{ au}$ (`31,077`
  tracks), below the predicted $12\times$ and $20\times$. Mid-sector rounding $\lfloor \xi(\tau_t) \rceil$ creates
  distinct Bresenham subpixel phase offsets across sub-intervals, making the addition ratio an invariant of $N_t = 190$
  rather than a growing function of $M$.
- **`P-C3` (holds)**: `fit_heliocentric_linear_track` recovers all four solar-system classes cleanly:

  | Body class | $r_0$ (au) | True $\Delta_0$ (au) | Fitted $\Delta_0$ (au) | $|\Delta\pi_\Delta|/\pi_\Delta$ | $v / v_{\text{esc}}$ | 6-param max res (px) | 4-param 30 au max res (px) |
  |---|---:|---:|---:|---:|---:|---:|---:|
  | Main-belt asteroid | 2.47 | 1.6003 | 1.6003 | $2.95 \times 10^{-5}$ | 0.712 | $1.43 \times 10^{-3}$ | $50.060$ |
  | Centaur | 11.96 | 11.0856 | 11.0856 | $1.02 \times 10^{-9}$ | 0.675 | $1.36 \times 10^{-8}$ | $4.587$ |
  | Kuiper-belt object | 40.01 | 39.1593 | 39.1593 | $1.96 \times 10^{-12}$ | 0.707 | $1.20 \times 10^{-11}$ | $0.592$ |
  | Hyperbolic interstellar ($e > 1$) | 25.00 | 24.2001 | 24.2001 | $1.86 \times 10^{-11}$ | 1.872 | $8.71 \times 10^{-11}$ | $0.684$ |

---

## 5. Multi-phase engineering roadmap for complete solar-system archival search

Every roadmap item targets classical GPU/CPU operator factorization until physical quantum hardware crosses the analytic
fault-tolerant thresholds of Section 1.

| Item | Target populations and scope limits lifted | Engineering work and mechanism | Dependencies | Acceptance check |
|---|---|---|---|---|
| **R-01** | Outer TNOs, detached objects, Sednoids, inner Oort cloud ($26\text{--}1000\text{ au}$; lifts `L01` upper ceiling `L03`) | Lower rigid zero-velocity single-sector floor to $26\text{ au}$ and extend distance grid geometrically to $1,000\text{ au}$ (`0.21 px` reflex parallax at $1,000\text{ au}$); compile `DyadicTrackTree` level merges into a batched CUDA/Triton kernel over $256 \times 256$ CCD cores | `primitives.py`, `operator_factorization.py` | `evaluate_dyadic_track_tree` GPU vs CPU core parity $\le 10^{-6}$ float32; $9.2\times$ fewer 2D kernel additions per core |
| **R-02** | Centaurs, Neptune Trojans, giant-planet irregular satellites ($9\text{--}26\text{ au}$; lifts `L01`, `L04`, `L05`) | Integrate 5-sheet radial-rate demodulation ($\gamma_r \in [-v_{\text{esc}}/\Delta_0, +v_{\text{esc}}/\Delta_0]$) into single-sector shift-and-stack so Chebyshev residual stays $< 0.10\text{ px}$ down to $12\text{ au}$ (`< 0.21 px` at $9\text{ au}$) | `R-01`, `coupled_perspective_bound_px` | Synthetic RK4 Centaur injection recovery efficiency $\ge 90\%$ at $S/N = 7$ across $12\text{--}26\text{ au}$ |
| **R-03** | Wide two-sector and multi-year TNO/Centaur linking (lifts 876-GPU-day wide family wall and `L06`) | Replace 189-bin per-member flat gather in [blind_s19_ccd3_cross_score.py](blind_s19_ccd3_cross_score.py) with $S = 8$ to $16$ contiguous slice correlation boxes (`segmented_partial_sum_gain`) plus hierarchical coarse-to-fine pruning before 1,000-offset LOO normalization | `segmented_partial_sum_gain`, workstation GPU lease | Exact reproduction of narrow-family top-$J$ statistics within float32 roundoff and $\ge 15\times$ measured wall-clock speedup on slab-3 timing unit |
| **R-04** | Wide cross-sector slab 6 ($55\text{--}80\text{ au}$; resolves `D-08`) | Anchor `prefilter_model` in `blind_s19_ccd3_cross_score.py` at the median of finite admitted Halton draws rather than the unit-cube center where radial velocity turns infeasible | `blind_s19_ccd3_cross_score.py` | Slab 6 `prefilter_model` returns finite response matrices with zero rejected admitted Halton orbits |
| **R-05** | Main-belt asteroids, Jupiter Trojans, Hildas, comets, hyperbolic interstellar interlopers ($1.5\text{--}12\text{ au}$ and $e > 1$; lifts `L02`, `L11`, `L22`, `L23`) | Run 30-minute unbinned FFI cadence cubes (`ffi_field.py` generalized to configurable bin width $\Delta t \in \{10, 30, 180\}\text{ min}$) with trailed line-integral matched filters ([fast_mover_trailing.py](fast_mover_trailing.py)) feeding 3-night tracklets into `fit_heliocentric_linear_track` with unbounded velocity ratio $v / v_{\text{esc}}$ | `fit_heliocentric_linear_track`, `fast_mover_trailing.py` | Sub-$0.01\text{ px}$ astrometric recovery on injected $2.5\text{ au}$ MBA and $v_\infty = 30\text{ km/s}$ hyperbolic tracks without trailing loss |
| **R-06** | Gaia DR3/DR4 unassociated focal-plane transits + TESS cross-mission fusion, planetary barycentric reflex, and 20-second Fresnel KBO occultations (lifts `L25`, `L26`) | Index Gaia epoch astrometry in heliocentric $(\xi_0, \eta_0, \omega_\alpha, \omega_\delta)$ range trees at hypothesized $(\pi_\Delta, \gamma_r)$ layers, link multi-year arcs with `fit_heliocentric_linear_track`, resolve tracklet conflicts by classical connected-component branch-and-cut MWIS, and scan TESS 20-second target light curves with Lommel-Fresnel diffraction templates | `fit_heliocentric_linear_track`, Gaia DR4 transit tables | $< 1\text{ s}$ linking + MWIS runtime per $10^5$ transits with $\ge 99\%$ purity on synthetic Gaia + TESS multi-epoch solar-system catalogs |

## Verification commands

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 GOROROBA_WORKERS=1 \
  python3 -B -W error scripts/solar_system_quantum_bounds.py \
  --check docs/evidence/tess-tglc-star-model/solar-system-quantum-bounds.json

OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 GOROROBA_WORKERS=1 \
  python3 -O -B -W error scripts/solar_system_quantum_bounds.py --self-test

OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 GOROROBA_WORKERS=1 \
  python3 -B -W error -m pytest -q tests/test_tess_primitives_and_factorization.py
```
