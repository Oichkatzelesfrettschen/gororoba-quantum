# Gauge map for odd perturbations with X'(0) != 0: predictions and checks

Status: predictions committed before the run of [odd_gauge_check.py](odd_gauge_check.py); results below. This record
checks the argument of [odd-throat-gauge.md](odd-throat-gauge.md) for item 3 of the successor row (odd perturbations with
X'(0) != 0 need a gauge other than the comoving one), after an adversarial review of that note.

## Scope stated first

The solver's reduction (`generic_reduction` in scripts/cataldo_wormhole_stability.py) uses the comoving diagonal gauge:

- g_ty = 0 and delta u^y = 0;
- a perturbation at fixed y follows a fluid element, so it is a Lagrangian perturbation;
- the stiffness law kappa dp_r = 3 kappa drho + (C / r^5) X and the tangential law kappa dp_t = 3 kappa drho are
  therefore posed on Lagrangian quantities.

The conclusion of odd-throat-gauge.md, that the comoving odd sector misses no regular mode, holds for this Lagrangian
law. A law posed on Eulerian perturbations at fixed coordinates in another gauge defines a different model, and the
record uses it as the known-bad control.

## Argument under test

Two gauge maps take a regular non-comoving mode into the solver's gauge:

- **Radial map:** y -> y + xi(y) e^(s t) with xi = -v / (s u^t), u^t = e^(-n0), removes v = delta u^y, so
  X_c = X - r0' xi.
- **Time map:** t -> t + T(y) e^(s t) with T' = h_c e^(-2 n0) removes the remaining g_ty. It leaves X and the
  fluid perturbations unchanged, and its constant shifts the lapse perturbation n by s T(0).

After both maps:

- The comoving constraint forces X_c'(0) = 0 for a regular mm.
- With r0' = 2 y, X_c'(0) = X'(0) + 2 v(0) / (s u^t(0)) =: I0.
- So every regular mode in any gauge has I0 = 0. X'(0) itself is the gauge part -2 xi(0), and the comoving sector
  carries the mode with X_c'(0) = 0.

## Predictions

| # | Check | Prediction | Source | Counts against |
|---|---|---|---|---|
| G1 | the off-diagonal Einstein tensor at h = 0 against einstein_mixed | equal in every component (control; passed in the self-test before this commit) | construction | any difference |
| G2 | the radial pure gauge (n = n0' xi, mm = m0' xi + xi', X = r0' xi, h = s e^(2 m0) xi, v = -s e^(-n0) xi, matter by its derivative) and the time pure gauge (n = s T, h = -e^(2 n0) T') in the linearized equations on a generic static background with its own anisotropic fluid | every residual component zero | Lie derivative of a solution | a nonzero residual: a sign or convention error |
| G3 | the closure residuals on the radial pure gauge, omega = 3 background | Lagrangian radial and tangential: 0. Eulerian radial: -(2 C y / r^5) xi. Eulerian tangential: (kappa p_t0' - 3 kappa rho0') xi, nonzero and odd in y | own derivation; the red team derived the same two Eulerian residuals | a nonzero Lagrangian residual, or an Eulerian residual of another form |
| G4 | E^t_y = 0 with h and v on the omega = 3 background, solved for mm, with regular X = a + b y + c y^2, v = v0 + v1 y, h = h0 + h1 y | h drops out of E^t_y. The 1/y coefficient of mm is I0 / 2 = (b + (3/2) v0 / s) / 2, with e^(n0(0)) = 3/4 | pole: own gauge derivation. h independence: the red team's derivation, not derived independently here | h in E^t_y, or a pole coefficient of another form |
| G5 | the solver's reduced coefficients c2, c1, c0 and d | free of the lapse perturbation n, so the constant of the time map drops out | the reduction's own check | n present |
| G6 | the comoving mm series at the throat | b / (2 y) - a / 4 + c - b y / 4 + (7 a / 16 - c / 4) y^2 + O(y^3), with n0' = y / 2 + O(y^3) | the red team's expansion | another series |

Verdict rule: G1 and G2 calibrate the tensor and the conventions, and a failure of either stops the verdict on G3 to G6.
If G3 and G4 pass, item 3 closes with the scope above. A failure of either reopens it.

## Results

(after the run)
