# First-principles quantum hardware bounds, classical operator factorizations, and TESS-Gaia architecture audit

Pre-registered prediction record: [PREDICTIONS-solar-system-quantum-bounds.md](PREDICTIONS-solar-system-quantum-bounds.md).
Producer and validator: [solar_system_quantum_bounds.py](../../../scripts/solar_system_quantum_bounds.py).
Retained deterministic output: [solar-system-quantum-bounds.json](solar-system-quantum-bounds.json).
Shared primitives and factorized operators: [primitives.py](../../../gororoba_quantum/tess/primitives.py) and
[operator_factorization.py](../../../gororoba_quantum/tess/operator_factorization.py).
Focused test suite: [test_tess_primitives_and_factorization.py](../../../tests/test_tess_primitives_and_factorization.py).

## Verdict on the universal negative claim ($C_0$)

Committed claim ($C_0$): every quantum algorithm executing on current quantum hardware runs slower in wall-clock time
than classical hardware on archival solar-system object searches across TESS full-frame cubes, Gaia astrometric
transit catalogs, and multi-epoch orbit-linking datasets, across every solar-system body class.

The computation covers less than that sentence: across 9 retained devices, the 6 modeled algorithm families and 5
regimes, under the stated cost model, no cell reaches $\mathcal{S} = T_{\text{classical}} / T_{\text{quantum}} = 1$
([solar-system-quantum-bounds.json](solar-system-quantum-bounds.json)). It does not establish that every quantum
algorithm runs slower: an algorithm family, device or cost model outside the matrix is untested.

- 204 of the 270 cells are bounded. The largest bound is $\mathcal{S}_{\max} = 1.6786 \times 10^{-4}$ (`emerald`, Q4,
  R3) and the smallest is $1.32 \times 10^{-17}$.
- 66 cells are unbounded, with null `speedup_upper_bound` and `t_quantum_lower_bound_s`: 30 photonic cells lack a deterministic entangler, and 36 QSVT cells have
  a coherent survival below $10^{-18}$. Holding survival at $10^{-18}$ gives each of those 36 an upper bound between
  $9.55 \times 10^{-32}$ and $7.02 \times 10^{-21}$.
- 120 cells are marked executable and 150 are not: in those, $\lceil\log_2 M\rceil$ (25 to 48) exceeds the device
  width. The flag applies the index register to every cell. The Q4 hypothesis loop, the Q5 system register and the Q2
  subproblem route need no such register in principle; their bounds stay in the matrix.
- The Q4 maximum is on a transmon device. A transmon has no interferometer mesh, so the cell is the gate-model analog:
  it prepares the trial phases as a circuit and samples them at an **assumed** 256 shots per hypothesis. The photonic
  Q4 cells take each mesh setting as $\max(10\ \text{ms}, 1000\,t_{\text{shot}})$, an **assumed** thermo-optic
  reconfiguration time. The retained Belenos timing fit ([belenos_offcone_packets.json](../quandela/belenos_offcone_packets.json),
  `job_duration_fit`) measures 6.0 s per circuit entry, so the floor sits below the measured cost and the Q4 time stays a
  lower bound.
- `validate()` pins the counts of this list (204, 120, 30 and 36), $\mathcal{S}_{\max}$ against the bounded cells, and
  the crossover thresholds $D_{\text{2q}}^\star > 10^8$ and a coherent QRAM bandwidth above $10^{12}$ bit/s, and the 14
  and 2 crossing cells of the sensitivity table. Every other number of the note (the $\mathcal{S}_{\max}$ and
  $\mathcal{S}_{\min}$ values, the sensitivity maxima, the calibration table, the crossover values and the tables of
  section 4) transcribes the record, which `--check` reproduces; the prose restating them carries no check of its own.
  The survival floor $10^{-18}$, the 256 shots and the $\max(10\ \text{ms}, 1000\,t_{\text{shot}})$ mesh time are
  constants of the script, outside the record.

### Sensitivity to the cost model

Each row recomputes all 270 cells under the named relaxation.

| Relaxation | $\mathcal{S}_{\max}$ | Cell | Cells with $\mathcal{S} \ge 1$ |
|---|---:|---|---:|
| cost model | 0.000168 | `emerald/Q4/R3` | 0 |
| zero job overhead | 0.000168 | `emerald/Q4/R3` | 0 |
| 1 shot per hypothesis, no preparation gates (Q4) | 0.214 | `emerald/Q4/R3` | 0 |
| $n/\lceil\log_2 M\rceil$ parallel copies | 0.000353 | `ibm_kingston/Q4/R3` | 0 |
| free coherent QRAM | 0.183 | `emerald/Q1/R3` | 0 |
| noiseless | 13.7 | `emerald/Q1/R3` | 14 |
| zero job overhead, 1 shot, parallel copies, unit readout factor | 0.32 | `ibm_fez/Q4/R3` | 0 |
| the previous row, parallel gates on disjoint pairs and free QRAM | 1.4 | `ibm_kingston/Q1/R3` | 2 |
The verdict therefore depends on gate noise (noiseless hardware crosses unit speedup in 14 cells) and, jointly, on the
QRAM, shot, copy and gate-parallelism assumptions (2 cells cross).

Four classical measurements come out of the same decomposition:

1. **Observer-coupled perspective estimate and 5-sheet radial-rate demodulation**: unknown target radial velocity
   couples to Earth's orbital velocity, so rigid zero-velocity demodulation falls below $0.10\text{ px}$ only from
   $\Delta_0 = 26.7\text{ au}$ over every observer-target phase; five radial sheets, at five times the track count,
   lower that to $15.2\text{ au}$. This refutes the $15\text{ au}$ hypothesis of [cd-bridge-results.md](cd-bridge-results.md).
2. **Shift-normalized dyadic interval-DAG (`DyadicTrackTree`)**: matches `shift_sum` on the 30 au bank and needs
   $9.20\times$ fewer 2D additions there, at $7.4\times$ the peak memory.
3. **Multi-segment partial-sum model (`segmented_partial_sum_gain`)**: a cost formula, never timed; on the
   repository's 15 au bank it returns $0.96$ to $1.00$, no gain.
4. **6-parameter inverse-distance plus solar-gravity fit (`fit_heliocentric_linear_track`)**: recovers noiseless
   main-belt, Centaur, Kuiper-belt and two hyperbolic arcs with relative inverse-distance error at most
   $2.1 \times 10^{-8}$.

---

## 1. First-principles six-coefficient decomposition

For an archival dataset of $N_{\text{data}}$ classical records and a hypothesis space of size $M$, the cost model bounds
the wall-clock time of each modeled algorithm family from six coefficients:

$$T_{\text{quantum}} \ge T_{\text{job}} + N_{\text{shots}}(M, \gamma_{\text{coh}}, G_{\text{step}}, \delta_{\text{read}}, \kappa_{\text{cond}}) \cdot \left(t_{\text{floor}} + D_{\text{2q}} \tau_{\text{2q}}\right).$$

1. **Input-loading gate slope ($\alpha_{\text{load}}$)**: archival TESS calibrated pixels and Gaia focal-plane transit
   records reside in classical memory. Hardware quantum random-access memory (coherent superposition lookup in
   $O(\operatorname{polylog} L)$ physical gate depth) is absent from every retained quantum processor. Optimal
   QRAM-free unary-iteration quantum read-only memory (QROM) lookup over an $L_{\text{table}}$-entry classical table
   costs $G_{\text{QROM}} = 2(L_{\text{table}} - 1)$ two-qubit gates per oracle call in unary iteration
   ($\alpha_{\text{load}} = 2$ CZ gates per addressable record). This is one construction's cost and no lower bound:
   select-swap lookup spends extra qubits to cut the count, by about $3\times$ on 155 qubits.
2. **Hardware step-time ratio ($\beta_{\text{clock}} = T_{\text{shot}} / T_{\text{cl,trial}}$)**: per-shot repetition and
   active-reset floors span $7.62\ \mu\text{s}$ on IQM Resonance, $21.34\text{--}21.88\ \mu\text{s}$ on IBM Heron r2,
   $27.4\text{--}56.8\ \mu\text{s}$ per two-photon coincidence window on Quandela, and $530\ \mu\text{s}$ on Tuna-17.
   Classical GPU evaluation requires $1.7086 \times 10^{-6}\text{ s}$ per 6D two-sector orbit member
   ([blind-s19-ccd3-wide-pattern-census-results.md](blind-s19-ccd3-wide-pattern-census-results.md)) and
   $2.4 \times 10^{-11}\text{ s}$ per pixel-track shift evaluation ([detection-budget.md](detection-budget.md)).
3. **Per-gate decoherence rate ($\gamma_{\text{coh}} = -\ln(1 - \epsilon_{\text{2q}})$)**: after $k$ coherent amplitude-
   amplification iterations of $G_{\text{iter}}$ routed two-qubit gates each, marked-state signal excess above the
   $1/M$ maximally mixed background satisfies
   $\Delta P(k) \le e^{-k \gamma_{\text{coh}} G_{\text{iter}}} \sin^2((2k + 1)\arcsin(M^{-1/2}))$.
   The script takes $k_\star$ as the integer argmax of this expression and computes
   $N_{\text{shots}} = \delta_{\text{read}} / \max(\Delta P(k_\star) + M^{-1}, M^{-1})$ numerically.
   On IQM Garnet ([garnet_grover_depth_sedenion_walsh_analysis.json](../../../results/iqm/garnet_grover_depth_sedenion_walsh_analysis.json)),
   measured 3-qubit Grover retention decays as $\lambda_1 = 0.830646$, $\lambda_2 = 0.729867$, $\lambda_3 = 0.519077$
   at $14, 28, 42$ CZ gates, exhibiting negative second-difference curvature $f_{\text{raw}} = -0.122238$ faster than
   memoryless geometric depolarization due to coherent phase over-rotation and spectator crosstalk.
4. **Readout variance multiplier ($\delta_{\text{read}} = (1 - 2 e_{\text{ro}})^{-2}$)**: terminal assignment error
   $e_{\text{ro}}$ attenuates binary contrast by $(1 - 2 e_{\text{ro}})$, multiplying required shot counts by
   $\delta_{\text{read}}$ on gate-model devices. On the photonic meshes the loss $1 - T$ is per-photon transmission
   loss, not assignment error, and the shot multiplier is the two-photon coincidence factor $T^{-2}$.
5. **Linear-system spectral condition factor ($\kappa_{\text{cond}} = \sigma_{\max}(A) / \sigma_{\min}(A)$)**: TGLC's
   $m \times 532$ ePSF plus background design matrix exhibits $\sigma_{\min}/\sigma_{\max} = 2.159 \times 10^{-5}$
   ($\kappa_{\text{cond}} = 4.6318 \times 10^4$, [README.md](README.md)). Quantum singular-value transformation (QSVT)
   and HHL linear solvers incur $\Omega(\kappa_{\text{cond}})$ coherent block-encoding depth per shot plus
   $\Omega(n_{\text{cols}} / \epsilon^2)$ tomographic shots to extract all $532$ classical ePSF grid weights needed by
   downstream pixel subtraction, whereas classical `DGELSY` solves each frame in $12\text{ ms}$. The script charges
   $32\,\kappa_{\text{cond}}$ two-qubit gates per shot (linear-$\kappa$ solver depth with an **assumed** 32-gate block
   encoding) and $10^4$ shots per column (**assumed** $\epsilon = 0.01$). The registration wrote the depth as
   $\kappa_{\text{cond}}^2$; the linear depth is the smaller, so each Q5 bound is the looser upper bound on the speedup
   under the registered model, and the 36 cells below the survival floor are the count of the linear-depth model.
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

| Device | Substrate | Usable qubits / modes | $\tau_{\text{2q}}$ | $\epsilon_{\text{2q}}$ | $\gamma_{\text{coh}}$ | $e_{\text{ro}}$ (photonic: loss $1 - T$) | $\delta_{\text{read}}$ (photonic: $T^{-2}$) | Shot floor $t_{\text{floor}}$ | $k_\star$ ($128$ CZ) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `ibm_fez` | Heavy-hex transmon | 155 q | 68.0 ns | 0.00245 | 0.00245 | 0.0101 | 1.042 | 21.34 us | 6 |
| `ibm_kingston` | Heavy-hex transmon | 153 q | 68.0 ns | 0.00190 | 0.00190 | 0.0095 | 1.039 | 21.38 us | 8 |
| `ibm_marrakesh` | Heavy-hex transmon | 147 q | 68.0 ns | 0.00277 | 0.00277 | 0.0154 | 1.064 | 21.88 us | 5 |
| `emerald` | Square-grid transmon | 54 q | 40.0 ns | 0.00278 | 0.00278 | 0.0121 | 1.050 | 7.62 us | 5 |
| `garnet` | Square-grid transmon | 20 q | 40.0 ns | 0.00593 | 0.00594 | 0.0196 | 1.083 | 7.62 us | 2 |
| `sirius` | Star-resonator transmon | 16 q | 312.0 ns | 0.08731 | 0.09135 | 0.0180 | 1.076 | 7.62 us | 1 |
| `tuna_17` | Ninja-star transmon | 17 q | 60.0 ns | 0.03464 | 0.03526 | 0.0340 | 1.151 | 530.00 us | 1 |
| `qpu:belenos` | Photonic MZI mesh | 12 p / 24 m | 56.80 us | 0.17500 | 0.19237 | 0.9403 | 280.577 | 56.80 us | 0 |
| `qpu:ascella` | Photonic MZI mesh | 6 p / 12 m | 27.43 us | 0.12720 | 0.13605 | 0.9477 | 365.592 | 27.43 us | 0 |

### Analytical fault-tolerant crossover thresholds

Setting $\mathcal{S} = T_{\text{classical}} / T_{\text{quantum}} = 1$ for Grover search under this cost model gives the
hardware needed for wall-clock parity with one RTX 4090 GPU. The gate-error threshold uses survival $1/e$
($\epsilon^\star = 1/D^\star$); at survival $0.9$ it is $8.8 \times 10^{-10}$.

- **Cross-sector wide Keplerian orbit search (`R3`, $M = 8.8585 \times 10^{10}$ two-sector members,
  $T_{\text{cl}} = 1.5136 \times 10^5\text{ s}$ per realization, $G_{\text{iter}} = 512$ logical two-qubit gates)**:
  - Ideal Grover iteration count: $k_{\text{ideal}} = \frac{\pi}{4}\sqrt{M} = 2.3376 \times 10^5$.
  - Required coherent logical two-qubit gate depth: $D_{\text{2q}}^\star = k_{\text{ideal}} G_{\text{iter}} = 1.1969 \times 10^8$.
  - Required logical two-qubit gate error rate: $\epsilon_{\text{2q}}^\star \le 1 / D_{\text{2q}}^\star = 8.355 \times 10^{-9}$
    ($2.27 \times 10^5\times$ lower than `ibm_kingston`'s physical CZ median).
  - Required logical two-qubit gate duration (assuming coherent QRAM or implicit analytic ephemeris without pixel lookup):
    $\tau_{\text{2q,logical}}^\star \le 1.265\text{ ms}$ across at least $160$ error-corrected logical qubits.
  - Without coherent memory, which is the case `P-Q3` names, each iteration also loads and unloads the $560{,}932$ table
    entries by unary iteration: $1{,}122{,}374$ gates, $D^\star = 2.62 \times 10^{11}$, $\epsilon^\star = 3.81 \times 10^{-12}$ and
    $\tau^\star \le 0.58\ \mu\text{s}$. A select-swap load of 32-bit words needs about $2\sqrt{32 \times 560{,}932} \approx 8{,}500$ gates each
    way, an estimate outside the record that leaves $D^\star \approx 4 \times 10^9$ and $\epsilon^\star \approx 2.5 \times 10^{-10}$.
- **Single-sector CCD shift-and-stack (`R1`, $190 \times 2048^2$ float32 pixels, $T_{\text{cl}} = 64.0\text{ s}$)**:
  - Coherent QRAM addressing bandwidth required to query the pixel cube $k_{\text{ideal}} = 2.030 \times 10^5$ times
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
| D-04 | [cd-bridge-results.md](cd-bridge-results.md) line 55 and [blind_search.py](../../../gororoba_quantum/tess/blind_search.py) `L01` (`30 au` floor) | Unmeasured hypothesis claimed `< 0.10 px` linearity down to `15 au` under rigid parallax demodulation, omitting the bilinear observer-target radial-parallax coupling | **Resolved**: falsified below `26.7 au`; `coupled_perspective_bound_px` stays within 0.6% of the sampled residual from `r0 = 9 au`; 5-sheet radial demodulation holds `< 0.10 px` from `15.2 au` in [operator_factorization.py](../../../gororoba_quantum/tess/operator_factorization.py) |
| D-05 | [blind_search.py](../../../gororoba_quantum/tess/blind_search.py) `shift_sum` vs [search-limits/grid-cost.tsv](search-limits/grid-cost.tsv) | Brute-force `shift_sum` executes $(N_t - 1) M$ 2D frame additions without sharing sub-interval partial sums across overlapping shift prefixes | **Resolved**: implemented bottom-up `DyadicTrackTree` (`9.20x` fewer additions at 30 au with `0` int64 error, `9.48x` counted at 15 au) and the `segmented_partial_sum_gain` cost model |
| D-06 | [blind_search.py](../../../gororoba_quantum/tess/blind_search.py) `L04`, `L05`, `L22` | Tangential escape-disk straight-track model rejects hyperbolic interstellar bodies ($v > v_{\text{esc}}$) and incurs $50.06\text{ px}$ single-sector curvature error at $2.5\text{ au}$ | **Resolved**: implemented 6-parameter `fit_heliocentric_linear_track` covering bound and hyperbolic ($e > 1$) solar-system trajectories |
| D-07 | [gororoba_quantum/tess/__init__.py](../../../gororoba_quantum/tess/__init__.py) and [docs/README.md](../../README.md) | Package docstring and documentation map described only the vendored TGLC 0.8.1 port, leaving 15 photometry, search, factorization, and quantum-bound modules unmapped | **Resolved**: updated both files to document all four package layers and link this record |
| D-08 | [blind_s19_ccd3_cross_score.py](blind_s19_ccd3_cross_score.py) `prefilter_model` on wide slab 6 (`55`--`80 au`) | Slab-center parameterization has infeasible radial velocity on wide slab 6, producing `NaN` affine prefilter coefficients and dropping slab 6 silently ([blind-s19-ccd3-wide-pattern-census-results.md](blind-s19-ccd3-wide-pattern-census-results.md)) | **Scoped in roadmap (Phase 2, Item R-04)**: anchor `prefilter_model` at the centroid of admitted Halton points rather than the raw unit-cube midpoint |

---

## 4. Verdicts on the committed predictions

[PREDICTIONS-solar-system-quantum-bounds.md](PREDICTIONS-solar-system-quantum-bounds.md) keeps its committed text. A
prediction **holds**, is **missed** (the predicted outcome fails and its falsifier is not met) or is **falsified**.

| ID | Verdict | Measurement against the committed text |
|---|---|---|
| `C0` | no computed cell reaches 1 | Scope as in the verdict above. |
| `P-Q1` | holds; expected band missed at both ends | Every bounded cell is below $10^{-3}$. The maximum $1.68 \times 10^{-4}$ is above the expected $10^{-4}$, and the 36 QSVT cells lie below $10^{-18}$ (their survival-floor bounds reach at most $7.02 \times 10^{-21}$). |
| `P-Q2` | falsified | $k_\star$ at 128 CZ is 6 (`ibm_fez`), 8 (`ibm_kingston`), 5 (`ibm_marrakesh`), 5 (`emerald`), 2 (`garnet`), 1 (`sirius`, `tuna_17`), inside $[1, 8]$. The clause "required quantum shots exceed classical trial evaluations on every $M \ge 10^4$" fails on five devices, with shots$/M$ = 0.025 (`ibm_kingston`), 0.039 (`ibm_fez`), 0.049 (`ibm_marrakesh`, `emerald`) and 0.168 (`garnet`); `sirius` reads 1.08 and `tuna_17` 1.05. |
| `P-Q3` | holds | With the table loads of a QRAM-free search, $\epsilon^\star_{\text{2q}} = 3.81 \times 10^{-12} < 10^{-9}$ and $D^\star = 2.62 \times 10^{11} > 10^8$ (survival $1/e$); $B^\star_{\text{QRAM}} = 8.09 \times 10^{13} > 10^{12}$ bits/s. An earlier version judged the row by the coherent-memory figures ($8.355 \times 10^{-9}$) and read it as missed. |
| `P-C1` | falsified, all three clauses | At $\Delta_0 = 15$ au the supremum is 0.372 px (opposition) and 0.385 px (quadrature) against 0.10; at 9 au it is 1.340 and 1.430 px against 0.50; the AM-GM formula is 0.10 to 0.17 of the supremum from 15 au, so it neither bounds it nor matches within 15%. |
| `P-C2` | falsified | Parity holds at 30 au (0 in int64, $5.7 \times 10^{-14}$ in float64); compression is $9.20\times$ (predicted $12\times$) and $9.48\times$ at 15 au (predicted $20\times$). Parity is measured at 30 au only. |
| `P-C3` | holds | Includes the registered $v_\infty = 30$ km/s case; the 13.3 km/s case is an extra row. |

### Linearity after demodulation

The suprema are maxima over a finite velocity sample (radial fractions to $\pm 0.99$ of escape speed) of a residual
about a per-axis Chebyshev line, so sampling reads low and the line fit reads high: each value is an estimate.
`coupled_perspective_bound_px` bounds the quadratic term
$$\mathbf{c}_2 = \frac{-\mathbf{v}_\perp v_\parallel + \mathbf{v}_\perp v_{\oplus,\parallel} + \mathbf{v}_{\oplus,\perp} v_\parallel}{\Delta_0^2}$$
and is an empirical estimate of the integrated supremum, not a bound on it. The worst sampled ratio over heliocentric
phase (10 degree steps) is
1.0048 at 5 au, 1.0002 at 9 au, 0.9986 at 12 au, 0.9978 at 15 au, 0.9948 at 26 au, 0.9949 at 40 au. It stays within 0.6% of 1 from $r_0 = 9$ au and is exceeded at 5 au (1.0048) and 9 au (1.0002).
The crossing of 0.10 px over every observer-target angle is $\Delta_0 = 26.7$ au rigid (solar elongation 40 degrees)
and 15.2 au with 5 sheets (solar elongation 0 degrees; 0 is conjunction, where TESS does not observe). The 5-sheet
residual peaks at the sheet edges (radial fraction $\pm 0.2$, $\pm 0.6$), reads 0.212 px at $r_0 = 12$ au opposition,
and costs five times the track count.

| $r_0$ (au) | Geometry | $\Delta_0$ (au) | Raw (px) | Rigid demod (px) | Coupled estimate (px) | AM-GM (px) | 5 sheets (px) |
|---:|---|---:|---:|---:|---:|---:|---:|
| 9.000 | opposition | 8.00 | 3.4906 | 1.7989 | 1.8209 | 0.3933 | 0.4831 |
| 9.000 | quadrature | 8.94 | 18.9211 | 1.4534 | 1.4567 | 0.3146 | 0.1283 |
| 10.000 | opposition | 9.00 | 2.7270 | 1.3403 | 1.3550 | 0.2797 | 0.3565 |
| 9.055 | quadrature | 9.00 | 18.7832 | 1.4303 | 1.4337 | 0.3088 | 0.1259 |
| 12.000 | opposition | 11.00 | 1.8161 | 0.8110 | 0.8187 | 0.1560 | 0.2122 |
| 12.000 | quadrature | 11.96 | 13.5625 | 0.6883 | 0.6927 | 0.1320 | 0.0538 |
| 15.000 | opposition | 14.00 | 1.1421 | 0.4428 | 0.4467 | 0.0770 | 0.1137 |
| 15.000 | quadrature | 14.97 | 10.5925 | 0.3869 | 0.3908 | 0.0674 | 0.0275 |
| 16.000 | opposition | 15.00 | 1.0054 | 0.3724 | 0.3756 | 0.0629 | 0.0951 |
| 15.033 | quadrature | 15.00 | 10.5669 | 0.3847 | 0.3886 | 0.0670 | 0.0274 |
| 20.000 | opposition | 19.00 | 0.6617 | 0.2055 | 0.2074 | 0.0314 | 0.0516 |
| 20.000 | quadrature | 19.97 | 7.7773 | 0.1861 | 0.1876 | 0.0284 | 0.0116 |
| 26.000 | opposition | 25.00 | 0.4222 | 0.1030 | 0.1041 | 0.0139 | 0.0254 |
| 26.000 | quadrature | 25.98 | 5.9064 | 0.0958 | 0.0964 | 0.0129 | 0.0053 |
| 30.000 | opposition | 29.00 | 0.3364 | 0.0709 | 0.0717 | 0.0090 | 0.0173 |
| 30.000 | quadrature | 29.98 | 5.0927 | 0.0667 | 0.0671 | 0.0084 | 0.0035 |
| 40.000 | opposition | 39.00 | 0.2203 | 0.0338 | 0.0341 | 0.0037 | 0.0081 |
| 40.000 | quadrature | 39.99 | 3.7908 | 0.0322 | 0.0324 | 0.0035 | 0.0015 |
| 50.000 | opposition | 49.00 | 0.1628 | 0.0191 | 0.0192 | 0.0019 | 0.0045 |
| 50.000 | quadrature | 49.99 | 3.0204 | 0.0184 | 0.0185 | 0.0018 | 0.0008 |
### Dyadic compression

At 190 bins the compression is 6.66 (109 tracks), 8.30 (509 tracks), 9.02 (1,201 tracks), 9.20 (4,001 tracks), 9.87 (10,037 tracks), 9.48 (31,077 tracks), 9.60 (59,721 tracks), 9.58 (101,657 tracks), 9.58 (194,165 tracks): a plateau near 9.5 from $10^4$ tracks. At 30 au it grows with the bin
count: 6.19 (48), 7.54 (96), 9.20 (190), 12.58 (380).

[solar-system-quantum-bounds-cost.json](solar-system-quantum-bounds-cost.json) records five alternating runs of each
evaluator on 1,000 tracks of the 30 au bank over a $74 \times 178$ frame: median wall time 1.82 s for `shift_sum` and
0.85 s for the tree (build included), peak resident memory 246 MiB and 1,828 MiB. They were taken before the tree ran
its patterns in threads. On a loaded host both read slower and in either order (3.4 to 6.1 s against 4.5 to 6.9 s with
threads), so the time ordering depends on host load and stays unsettled. Outside the cost file, all 4,001 tracks took 20.2 s
on one thread and 7.0 s on four in one pair of runs, and 22.1 s and 11.6 s in another, with equal output. The stable result is the cost in memory, $7.4\times$. Timings are not
byte-checked.

### Ephemeris fit

| Case | $r_0$ (au) | True $\Delta_0$ (au) | Fitted $\Delta_0$ (au) | Relative $\pi_\Delta$ error | $v / v_{\text{esc}}$ | $v_\infty$ (km/s) | 6-param max (px) | 4-param 30 au max (px) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `main_belt_asteroid_2.5au` | 2.47 | 1.6003 | 1.6003 | 2.1e-08 | 0.712 | 0.0 | 1.6e-06 | 50.060 |
| `centaur_12au` | 11.96 | 11.0856 | 11.0856 | 9.1e-13 | 0.675 | 0.0 | 1.6e-11 | 4.587 |
| `kuiper_belt_40au` | 40.01 | 39.1593 | 39.1593 | 2.1e-12 | 0.707 | 0.0 | 1.7e-11 | 0.592 |
| `hyperbolic_interstellar_25au_e_gt_1` | 25.00 | 24.2001 | 24.2001 | 1.6e-13 | 1.872 | 13.3 | 1.3e-11 | 0.684 |
| `hyperbolic_interstellar_25au_v_inf_30km_s` | 25.00 | 24.2001 | 24.2001 | 9.7e-12 | 3.699 | 30.0 | 5.3e-11 | 0.610 |
---

## 5. Multi-phase engineering roadmap for complete solar-system archival search

Every roadmap item targets classical GPU/CPU operator factorization. The thresholds of Section 1 are where this cost
model would change that choice.

| Item | Target populations and scope limits lifted | Engineering work and mechanism | Dependencies | Acceptance check |
|---|---|---|---|---|
| **R-01** | Outer TNOs, detached objects, Sednoids, inner Oort cloud ($27\text{--}1000\text{ au}$; lifts `L01` upper ceiling `L03`) | Lower rigid zero-velocity single-sector floor to $27\text{ au}$ and extend distance grid geometrically to $1,000\text{ au}$ (`0.21 px` reflex parallax at $1,000\text{ au}$); compile `DyadicTrackTree` level merges into a batched CUDA/Triton kernel over $256 \times 256$ CCD cores | `primitives.py`, `operator_factorization.py` | `evaluate_dyadic_track_tree` GPU vs CPU core parity $\le 10^{-6}$ float32; $9.2\times$ fewer 2D kernel additions per core at 190 bins |
| **R-02** | Centaurs, Neptune Trojans, giant-planet irregular satellites ($9\text{--}27\text{ au}$; lifts `L01`, `L04`, `L05`) | Integrate 5-sheet radial-rate demodulation ($\gamma_r \in [-v_{\text{esc}}/\Delta_0, +v_{\text{esc}}/\Delta_0]$) into single-sector shift-and-stack so the sampled Chebyshev residual stays $< 0.10\text{ px}$ from $15.2\text{ au}$ (`0.21 px` at $11\text{ au}$), at five times the track count | `R-01`, `coupled_perspective_bound_px` | Synthetic RK4 Centaur injection recovery efficiency $\ge 90\%$ at $S/N = 7$ across $15\text{--}27\text{ au}$ |
| **R-03** | Wide two-sector and multi-year TNO/Centaur linking (lifts 876-GPU-day wide family wall and `L06`) | Replace 189-bin per-member flat gather in [blind_s19_ccd3_cross_score.py](blind_s19_ccd3_cross_score.py) with $S = 8$ to $16$ contiguous slice correlation boxes (`segmented_partial_sum_gain`) plus hierarchical coarse-to-fine pruning before 1,000-offset LOO normalization | `segmented_partial_sum_gain`, workstation GPU lease | Exact reproduction of narrow-family top-$J$ statistics within float32 roundoff and a measured wall-clock ratio on the slab-3 timing unit, recorded whatever its value |
| **R-04** | Wide cross-sector slab 6 ($55\text{--}80\text{ au}$; resolves `D-08`) | Anchor `prefilter_model` in `blind_s19_ccd3_cross_score.py` at the median of finite admitted Halton draws rather than the unit-cube center where radial velocity turns infeasible | `blind_s19_ccd3_cross_score.py` | Slab 6 `prefilter_model` returns finite response matrices with zero rejected admitted Halton orbits |
| **R-05** | Main-belt asteroids, Jupiter Trojans, Hildas, comets, hyperbolic interstellar interlopers ($1.5\text{--}12\text{ au}$ and $e > 1$; lifts `L02`, `L11`, `L22`, `L23`) | Run 30-minute unbinned FFI cadence cubes (`ffi_field.py` generalized to configurable bin width $\Delta t \in \{10, 30, 180\}\text{ min}$) with trailed line-integral matched filters ([fast_mover_trailing.py](fast_mover_trailing.py)) feeding 3-night tracklets into `fit_heliocentric_linear_track` with unbounded velocity ratio $v / v_{\text{esc}}$ | `fit_heliocentric_linear_track`, `fast_mover_trailing.py` | Sub-$0.01\text{ px}$ astrometric recovery on injected $2.5\text{ au}$ MBA and $v_\infty = 30\text{ km/s}$ hyperbolic tracks without trailing loss |
| **R-06** | Gaia DR3/DR4 unassociated focal-plane transits + TESS cross-mission fusion, planetary barycentric reflex, and 20-second Fresnel KBO occultations (lifts `L25`, `L26`) | Index Gaia epoch astrometry in heliocentric $(\xi_0, \eta_0, \omega_\alpha, \omega_\delta)$ range trees at hypothesized $(\pi_\Delta, \gamma_r)$ layers, link multi-year arcs with `fit_heliocentric_linear_track`, resolve tracklet conflicts by classical connected-component branch-and-cut MWIS, and scan TESS 20-second target light curves with Lommel-Fresnel diffraction templates | `fit_heliocentric_linear_track`, Gaia DR4 transit tables | $< 1\text{ s}$ linking + MWIS runtime per $10^5$ transits with $\ge 99\%$ purity on synthetic Gaia + TESS multi-epoch solar-system catalogs |

## Verification commands

`--check` compares byte for byte except for the eleven solver and integrator outputs of `TOLERANT_KEYS`, which carry
relative tolerances inside `TOLERANT_SECTIONS` (relative $10^{-9}$; $10^{-9}$ px and $10^{-10}$ for noiseless-fit residuals).

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 GOROROBA_WORKERS=1 \
  python3 -B -W error scripts/solar_system_quantum_bounds.py \
  --check docs/evidence/tess-tglc-star-model/solar-system-quantum-bounds.json

OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 GOROROBA_WORKERS=1 \
  python3 -O -B -W error scripts/solar_system_quantum_bounds.py --self-test

# Host-dependent timings, not byte-checked
python3 -B scripts/solar_system_quantum_bounds.py \
  --cost-out docs/evidence/tess-tglc-star-model/solar-system-quantum-bounds-cost.json

OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 GOROROBA_WORKERS=1 \
  python3 -B -W error -m pytest -q tests/test_tess_primitives_and_factorization.py
```
