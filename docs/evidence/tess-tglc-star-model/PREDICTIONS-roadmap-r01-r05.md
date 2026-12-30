# Predictions: TESS-Gaia operator-factorization roadmap items R-01, R-02, R-04, and R-05

This prediction record fixes the inputs, controls, quantitative predictions, and falsifiers prior to executing
`scripts/verify_tess_roadmap_r01_r05.py` on branch `tess/radial-sheets-and-slab6`.

## Scope and baseline controls

1. **R-01 (`26--1000 au` outer grid + multi-channel `DyadicTrackTree` blind-search stacker)**:
   - Extends single-sector geometric distance coverage from `[30, 100] au` (`L01`, `L03`) to `[26, 1000] au` while
     evaluating 2-channel `(u, w)` Huber score and inverse-variance weight cubes simultaneously through one shared
     `DyadicTrackTree` (`dyadic_blind_search_stack`).
   - Control: per-track brute-force `blind_search.shift_sum(u, dx, dy)` and `blind_search.shift_sum(w, dx, dy)`.
2. **R-02 (`9--26 au` 5-sheet radial-rate + solar-gravity demodulated track bank)**:
   - Replaces zero-radial-velocity zero-gravity tangential tracks (`L04`, `L05`) with `demodulated_track_bank_px` across
     `n_radial_sheets = 5` uniform radial-rate sheets $\gamma_r \in [-v_{\text{esc}}/\Delta_0, +v_{\text{esc}}/\Delta_0]$
     plus zero-parameter solar transverse gravitational acceleration $-\mu_\odot \mathbf{r}_0 \tau^2 / (2 r_0^3)$.
   - Control: 1-sheet (`gamma_r = 0`, zero solar gravity) tangential velocity grid on synthetic RK4 Centaur injections at
     $r_0 = 12.0\text{ au}$ and $r_0 = 15.0\text{ au}$ with nonzero radial speed $|v_\parallel| = 0.75 v_{\text{esc}}$.
3. **R-04 (wide cross-sector slab 6 `55--80 au` feasible-interior `prefilter_model` anchor)**:
   - Repairs `blind_s19_ccd3_cross_score.prefilter_model` when the unit-cube origin `u = 0` exceeds the radial-velocity
     speed ceiling (`room <= 0`, returning `NaN` in `Frame.radial_limit`) by anchoring the finite-difference expansion
     at a deterministic interior admitted (or feasible) Halton point `u0` and shifting `offset` by `-u0 @ response`.
   - Control: unmodified `u = 0` expansion on wide slabs `1..5` (must remain bit-identical) and on wide slab `6`
     (`55--80 au`, where `u = 0` produces `NaN`).
4. **R-05 (configurable sub-hour FFI cadence binning + trailed ePSF matched filter + unbounded fast-mover recovery)**:
   - Parameterizes `field_reader.bin_edges`, `field_reader.read_field`, and `ffi_field.bin_frames` by
     `bin_minutes` ($\Delta t \in \{10, 30, 180\}\text{ min}$, default `180.0`), constructs unit-energy line-integral
     trailed templates (`trailed_psf_kernel`), and feeds trailed 30-minute cadence detections into
     `fit_heliocentric_linear_track`.
   - Control: untrailed point-source kernel on a $4.0\text{ px}$ trailed fast mover ($\sigma_{\text{px}} = 0.8\text{ px}$)
     and 4-parameter straight-track astrometric fit on a $2.5\text{ au}$ main-belt asteroid and an $e > 1$ hyperbolic
     interstellar trajectory.

## Pre-registered predictions and falsifiers

| ID | Roadmap item and observable | Predicted outcome | Falsifier |
|---|---|---|---|
| P-R01 | Multi-channel `(u, w)` `dyadic_blind_search_stack` versus per-track `shift_sum` at `26 au` and `1000 au` reflex-parallax detectability over a 24.97-day TESS sector | Core S/N map discrepancy $\le 10^{-12}$ in float64 across all tracks at `26 au`; single shared DAG reduces total 2D array additions across `(u, w)` by $\ge 8.5\times$; reflex parallax peak-to-peak excursion at `1000 au` opposition exceeds $0.15\text{ px}$ | Any core S/N pixel discrepancy $> 10^{-12}$, addition reduction $< 8.5\times$, or `1000 au` parallax excursion $\le 0.15\text{ px}$ |
| P-R02 | Synthetic RK4 Centaur ($r_0 = 12\text{ au}$, $|v_\parallel| = 0.75 v_{\text{esc}}$) blind stack S/N under 5-sheet radial+gravity bank versus 1-sheet zero-radial bank on a noise-free PSF cube (`sigma = 0.8 px`, $N_t = 190$ bins) | 5-sheet bank recovers $\ge 92\%$ of ideal co-moving track S/N and improves peak stack amplitude by $\ge 8\%$ over the 1-sheet zero-radial bank (whose $0.75 v_{\text{esc}}$ radial drift smears endpoints by $> 0.6\text{ px}$) | 5-sheet S/N retention $< 92\%$ of co-moving oracle or $< 8\%$ amplitude gain over 1-sheet zero-radial bank at $12\text{ au}$ |
| P-R04 | Repaired `prefilter_model` on wide cross-sector slabs `1..6` (`blind_s19_ccd3_cross_score.py`) | Wide slabs `1..5` produce bit-for-bit identical `(bins, offset, response)` arrays to the `u = 0` expansion; wide slab `6` (`55--80 au`) returns finite `(offset, response)` and rejects $0$ admitted Halton test orbits out of $100,000$ draws at `ADMIT_PX + PREFILTER_SLACK_PX` (where at least $500$ Halton draws admit in sector 19) | Any bit difference on slabs `1..5`, any `NaN`/`Inf` in slab `6` `(offset, response)`, $< 500$ admitted Halton draws in slab `6`, or $\ge 1$ admitted Halton draw rejected by the slab `6` affine prefilter |
| P-R05 | Trailed matched-filter S/N gain at trail length $L = 4.0\text{ px}$ ($\sigma = 0.8\text{ px}$), configurable `bin_edges(..., bin_minutes=30.0)` cadence partitioning, and 30-minute trailed-centroid -> `fit_heliocentric_linear_track` recovery on $2.5\text{ au}$ main-belt and $25\text{ au}$ hyperbolic ($e > 1$) trajectories | `trailed_psf_kernel` S/N agrees with analytic `trailed_fraction(4.0, 0.8)` within $2 \times 10^{-3}$ and exceeds point-source matched-filter S/N by $\ge 25\%$; 30-minute cadence trailed centroids (`N = 48` epochs across 24.97 days) fit both $2.5\text{ au}$ MBA and $e > 1$ hyperbolic trajectories with RMS astrometric residual $< 0.05\text{ px}$ and relative $\pi_\Delta$ error $< 0.01$ | Analytic trail agreement worse than $2 \times 10^{-3}$, trailed-over-point S/N gain $< 25\%$ at $L = 4.0\text{ px}$, or 30-minute centroid fit exceeding $0.05\text{ px}$ RMS or $1\%$ $\pi_\Delta$ error |
