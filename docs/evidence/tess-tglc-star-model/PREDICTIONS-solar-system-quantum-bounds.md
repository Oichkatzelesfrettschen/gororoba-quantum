# Predictions: quantum hardware bounds and operator factorization for solar-system object search

Claim under test ($C_0$): every quantum algorithm executing on current quantum hardware runs slower in wall-clock time
than classical hardware on archival solar-system object searches across TESS full-frame cubes, Gaia astrometric transit
catalogs, and multi-epoch orbit-linking datasets, across every solar-system body class.

This prediction record fixes the inputs, coefficient decomposition, baselines, numerical predictions, and falsifiers
before any execution of `scripts/solar_system_quantum_bounds.py` or the operator-factorization benchmarks.

## Retained inputs

Every hardware constant enters from a tracked repository artifact:

- IBM Heron r2 (`ibm_fez`, `ibm_kingston`, `ibm_marrakesh`):
  `docs/evidence/heron_platform/targets-v2.json` (156 physical qubits, connected usable components, per-backend
  `cz`, `sx`, `measure`, and `measure_2` durations and errors, $T_1$, $T_2$, $20\ \mu\text{s}$ documented repetition
  delay floor, $2\text{ s}$ sub-job lock overhead).
- IQM Resonance (`emerald`, `garnet`, `sirius`):
  `docs/evidence/iqm/hardware.json` and `results/iqm/garnet_grover_depth_sedenion_walsh_analysis.json` (54, 20, and 16
  qubits; `cz` and `prx` durations and randomized-benchmarking fidelities; $T_1$, $T_2$; $7.62\ \mu\text{s}$ per-shot
  active-reset billing slope; measured three-iteration Grover retention $\lambda_1, \lambda_2, \lambda_3$ at 14, 28,
  and 42 CZ).
- Quantum Inspire (`tuna_17`):
  `results/quantum_inspire/box_kite_tuna_17_pre_t0_analysis.json` (17 qubits, $60\text{ ns}$ CZ, measured per-CZ
  retention $r = 0.965358$, $2.6\text{ s}$ fixed plus $5.3 \times 10^{-4}\text{ s}$ per shot).
- Quandela Cloud (`qpu:belenos`, `qpu:ascella`):
  `docs/evidence/quandela/catalogue.json` (24 modes / 12 photons and 12 modes / 6 photons, $4.94\text{ MHz}$ and
  $13.33\text{ MHz}$ source clocks, $5.97\%$ and $5.23\%$ transmittances, $82.5\%$ and $87.28\%$ Hong-Ou-Mandel
  visibilities, $300\text{ s}$ job duration ceiling).
- Classical TESS and Gaia search baselines:
  `docs/evidence/tess-tglc-star-model/search-limits/grid-cost.tsv` (15,930 to 40,605,403 single-sector velocity lattice
  points), `docs/evidence/tess-tglc-star-model/blind-s19-ccd3-wide-pattern-census-wide.json` ($8.86 \times 10^{10}$
  two-sector members at $1.7086 \times 10^{-6}\text{ s}$ per member on an RTX 4090 Laptop GPU),
  `docs/evidence/tess-tglc-star-model/detection-budget.md` ($1.3 \times 10^{11}$ float loads per second fused shift
  stack), and `docs/evidence/tess-tglc-star-model/README.md` (TGLC $m \times 532$ least-squares singular-value ratio
  $\sigma_{\min}/\sigma_{\max} = 2.159 \times 10^{-5}$, $\kappa = 4.632 \times 10^4$).

## Six-coefficient decomposition

Each `(device, algorithm, regime)` cell decomposes wall-clock execution time into six explicit coefficients:

1. $\alpha_{\text{load}}$ (input-loading gate slope): two-qubit gates per classical datum loaded into coherent
   superposition in the absence of hardware quantum random-access memory ($\alpha_{\text{load}} \ge 1$ two-qubit gate
   per addressable record in multiplexed `SELECT` state preparation).
2. $\beta_{\text{clock}}$ (hardware step-time ratio): ratio of single-shot QPU cycle time
   $T_{\text{shot}} = t_{\text{rep}} + t_{\text{meas}} + D_{\text{2q}} \tau_{\text{2q}}$ to classical GPU per-trial
   evaluation time $T_{\text{cl,trial}}$.
3. $\gamma_{\text{coh}} = -\ln(1 - \epsilon_{\text{2q}})$ (per-gate decoherence rate): exponential visibility decay
   rate per routed two-qubit gate, yielding per-iteration survival $\lambda_{\text{iter}} = e^{-\gamma_{\text{coh}} G_{\text{iter}}}$.
4. $\delta_{\text{read}} = (1 - 2 e_{\text{ro}})^{-2}$ (readout variance inflation): shot-count multiplier required to
   resolve an amplified amplitude through terminal assignment error $e_{\text{ro}}$.
5. $\kappa_{\text{cond}} = \sigma_{\max}(A) / \sigma_{\min}(A)$ (linear-system spectral condition factor): polynomial
   gate-depth multiplier $\kappa_{\text{cond}}^2$ governing quantum singular-value transformation for star-model and
   core-covariance whitening, multiplied by $n / \epsilon^2$ tomographic readout overhead.
6. $\eta_{\text{DPI}} \in \{0, 1\}$ (post-detection data-processing indicator): quantum Fisher-information gain over
   classical pixel intensities equals zero ($\eta_{\text{DPI}} = 0$) once astronomical photons undergo projective focal-plane
   intensity measurement prior to archival storage.

## Pre-registered predictions and falsifiers

| ID | Quantity and scope | Predicted outcome | Falsifier |
|---|---|---|---|
| P-Q1 | Wall-clock speedup $\mathcal{S} = T_{\text{classical}} / T_{\text{quantum}}$ across all 9 retained QPUs, 6 quantum algorithm families (Grover/Durr-Hoyer, Ambainis/QAOA tracklet MWIS, QWHT/Radon, photonic post-detection interferometry, QSVT/HHL ePSF whitening, QAE null tail), and 5 solar-system regimes (TESS slow 30-104 au, TESS fast 2-30 au, TESS cross-sector 8.86e10 wide family, Gaia DR3/DR4 unassociated transit linking, Gaia reflex/occultation) | $\mathcal{S} < 10^{-3}$ in every cell (expected band $10^{-18}$ to $10^{-4}$); $C_0$ holds across all tested cells | Any cell with $\mathcal{S} \ge 1$ falsifies $C_0$; any cell with $\mathcal{S} \ge 10^{-3}$ falsifies P-Q1 |
| P-Q2 | Noise-capped coherent Grover iteration count $k_\star$ maximising marked-state signal-to-shot-noise for a minimal QRAM-free reversible oracle ($G_{\text{iter}} = 128$ routed CZ gates) on `ibm_fez`, `ibm_kingston`, `ibm_marrakesh`, `emerald`, `garnet`, `sirius`, and `tuna_17` | $1 \le k_\star \le 8$ on every retained gate-model QPU; required quantum shots exceed classical trial evaluations on every search space $M \ge 10^4$; Garnet's measured $f = -0.122238$ lies below the geometric depolarizing curve | Any retained QPU reaching $k_\star > 8$ at $G_{\text{iter}} = 128$ CZ or requiring fewer shots than $M$ at $M \ge 10^4$ |
| P-Q3 | Analytical fault-tolerant crossover threshold $(\epsilon_{\text{2q}}^\star, D_{\text{2q}}^\star, B_{\text{QRAM}}^\star)$ where $\mathcal{S} = 1$ against the measured RTX 4090 baselines at $t_{\text{rep}} = 1\ \mu\text{s}$ | QRAM-free $8.86 \times 10^{10}$ cross-sector orbit search requires $\epsilon_{\text{2q}}^\star < 10^{-9}$ and coherent depth $D_{\text{2q}}^\star > 10^8$; pixel-cube shift-and-stack requires coherent QRAM bandwidth $B_{\text{QRAM}}^\star > 10^{12}\text{ bits/s}$ | Closed-form crossover yielding $\epsilon_{\text{2q}}^\star \ge 10^{-6}$ at $t_{\text{rep}} \ge 1\ \mu\text{s}$ |
| P-C1 | Maximum Chebyshev departure from uniform linear sky motion over a 24.97-day TESS sector across all bound Keplerian trajectories ($\|\mathbf{v}\| \le v_{\text{esc}}(r_0)$, RK4 integration) after rigid parallax and parameter-free solar transverse gravity demodulation, versus the AM-GM bound $\varepsilon_{\text{persp}}^{\max} = \mu_\odot T^2 / (8 \theta_{\text{px}} r_0 \Delta_0^2)$ | Every RK4 trajectory at $\Delta_0 \ge 15\text{ au}$ satisfies $\varepsilon_{\text{RK4}} < 0.10\text{ px}$ (opposition and quadrature); every trajectory at $\Delta_0 \ge 9\text{ au}$ satisfies $\varepsilon_{\text{RK4}} < 0.50\text{ px}$; the AM-GM formula bounds or matches the RK4 supremum within $15\%$ for $\Delta_0 \ge 15\text{ au}$ | Any bound RK4 orbit exceeding $0.10\text{ px}$ at $\Delta_0 \ge 15\text{ au}$ or $0.50\text{ px}$ at $\Delta_0 \ge 9\text{ au}$ after parallax-and-gravity demodulation |
| P-C2 | Exact shift-normalized dyadic interval-DAG (`DyadicTrackTree`) over $N_t = 190$ TESS sector 19 bins versus brute-force `blind_search.shift_sum` on the 30 au (`4,001` tracks) and 15 au (`31,077` tracks) escape disks | Maximum core pixel discrepancy $\le 10^{-12}$ in float64 and $0$ in int64; 2D image-addition count decreases by at least $12\times$ at $30\text{ au}$ and at least $20\times$ at $15\text{ au}$ relative to $(N_t - 1) M_{\text{vel}}$ | Any core pixel discrepancy $> 10^{-12}$ (float64) or nonzero (int64), or addition compression below $12\times$ at $30\text{ au}$ or $20\times$ at $15\text{ au}$ |
| P-C3 | Profiled 6-parameter linear inverse-distance plus solar-gravity solver ($\alpha_0, \delta_0, \omega_\alpha, \omega_\delta, \pi_\Delta, \gamma_r$) across noiseless two-body Keplerian arcs for main-belt ($2.5\text{ au}$), Centaur ($12\text{ au}$), Kuiper-belt ($40\text{ au}$), and unbound hyperbolic interstellar ($e > 1, v_\infty = 30\text{ km/s}$ at $25\text{ au}$) bodies | Maximum sky residual $< 0.25\text{ px}$ across all four classes over a 24.97-day TESS sector and relative inverse-distance error $|\hat{\pi}_\Delta - \pi_\Delta| / \pi_\Delta < 0.01$, while the 4-parameter zero-radial-velocity straight-track fit exceeds $1.5\text{ px}$ on the $2.5\text{ au}$ main-belt orbit | Any of the four classes exceeding $0.25\text{ px}$ residual or $1\%$ inverse-distance error under the 6-parameter solver |
