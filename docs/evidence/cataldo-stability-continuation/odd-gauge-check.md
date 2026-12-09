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

## Results (run after commit f3dcfb5ca)

Record [odd-gauge-check.json](odd-gauge-check.json), from the script at f3dcfb5ca on the compute workstation (SymPy,
28 s). Every prediction passes.

| # | Measured | Verdict |
|---|---|---|
| G1 | all four components equal einstein_mixed at h = 0 | pass |
| G2 | all five residual components zero for the radial and for the time pure gauge | pass |
| G3 | Lagrangian radial and tangential residuals 0. Eulerian radial -2 C y xi / (y^2 + 1)^5 = -(2 C y / r^5) xi. Eulerian tangential -4 y (108 y^4 + 273 y^2 + 173) xi / (3 (y^2 + 1)^5 (3 y^2 + 4)^2), nonzero and odd | pass |
| G4 | h_part_of_E_ty = 0; the 1/y coefficient of mm is b/2 + 3 v0 / (4 s), which equals I0 / 2 | pass |
| G5 | c2, c1, c0 and d are free of n | pass |
| G6 | mm = b / (2 y) - a / 4 + c - b y / 4 + (7 a / 16 - c / 4) y^2 + O(y^3), with n0' = y / 2 - 7 y^3 / 8 + O(y^5) | pass |

Reading:

- **E^t_y in a general gauge (G4).** With h and v present, the equation solved for mm is
  mm = (X' - n0' X) / r0' + 12 v / (s y (3 y^2 + 4)^2) on the omega = 3 background (the recorded
    denominator 9 y^6 + 33 y^4 + 40 y^2 + 16 factors as (y^2 + 1)(3 y^2 + 4)^2).
  - The off-diagonal metric perturbation drops out.
  - The 1/y pole of a regular mode has coefficient I0 / 2, with I0 = X'(0) + 2 v(0) / (s u^t(0)).
  - So every regular mode in any gauge has I0 = 0, and X'(0) itself is free only through the velocity, that is
    through the gauge.
- **Closure (G3).** The same pure-gauge displacement leaves the Lagrangian stiffness law satisfied and breaks the
  Eulerian one at order xi.
  - The scope statement above is the condition under which odd-throat-gauge.md holds.
  - That condition is how the solver poses the law: in the comoving gauge, a fixed y is a fluid element.
- **Item 3.** It closes by this predictions-first record. The comoving odd sector misses no regular mode of the
  Lagrangian stiffness law at any C, because the gauge map and the throat constraint hold for every C (G3 and G4 carry
  C as a symbol or do not involve it). The odd spectrum itself stays checked at C = 10 only, as odd-throat-gauge.md
  states.

Second derivation: the adversarial review of odd-throat-gauge.md derived the h independence, the Eulerian residuals
(with the opposite sign convention for xi) and the G6 series independently. Its report is in the review record
[docs/archive/reviews/cataldo-odd-gauge-check/README.md](../../archive/reviews/cataldo-odd-gauge-check/README.md).

## Review corrections (after the local review of the pull request)

The standing pair (codex daybreak-blue medium, agy Neon medium) read the record at d189352ad. The predictions table
above is unchanged since f3dcfb5ca. These corrections narrow or fix statements of the pre-run text and of the Results.

- **Reach of the conclusion (codex, blocking).** G4 is a throat statement for s != 0. It shows that a mode regular at
  the throat in any gauge has I0 = 0. The no-missed-mode conclusion needs one more fact.
  - The solver's X in the comoving gauge equals the Lagrangian radius perturbation dR = X + r0' delta u^y / (s u^t).
    That quantity is gauge-invariant: the radial pure gauge changes X by r0' xi and delta u^y by -s u^t xi, and the
    rerun records dR = 0 on the pure gauge (key `lagrangian_radius_perturbation` of G3). The time map changes
    neither X nor delta u^y.
  - The solver's conditions sit on X, which is dR in its gauge.
    - Parity: the finite-difference operator (`_operator` in scripts/cataldo_wormhole_stability.py) imposes it
      through the ghost point X_0 = parity X_1.
    - Decay: the compactified grid y = scale tan(pi z / 2) imposes it at both ends.
    - The shooting solver starts the even sector from the throat series and the outer side from the decaying root.
    - The throat indices 0 and 3 make every regular odd solution O(y^3), so X'(0) = 0 there without a separate
      condition.
  - Its reduction contains the lapse perturbation n only through n', which it eliminates by the conservation law.
  - So a mode regular at the throat and decaying in its dR is in the solver's sector, whatever the asymptotics of the
    gauge displacements xi and T, including a lapse constant that differs between the two ends.
  - Within that reach, the conclusion stands: the comoving throat condition X'(0) = 0 excludes no such mode with
    s != 0. The case s = 0 (static perturbations) is outside the construction and outside item 3, which concerns
    growing modes.
- **Time-map sign (agy).** Under the passive shift t -> t + T(y) e^(s t), the off-diagonal perturbation changes by
  +e^(2 n0) T', so removing h_c needs T' = -h_c e^(-2 n0), and n shifts by -s T. The pre-run text reads
  T' = h_c e^(-2 n0) and s T(0).
- **G5 is vacuous as coded (agy).** A linear equation in X cannot carry n inside the coefficients c2, c1, c0 and d, so
  that check passes by construction. What it was meant to carry holds for two other reasons:
  - the solver's own check that the reduction leaves no term outside X, X' and X'';
  - G2 at constant T, where the pure gauge n = s T, h = 0 solves the linearized equations.
- **G1 component set (codex).** G1 now also compares G^1_0 and G^3_3, and both pass on the rerun below.
- **Loops (codex).** Every loop over independent symbolic items now runs through parallel.ordered_map:
  - the first-order truncations of the inverse metric and of the mixed Ricci tensor (after the hosted review);
  - the 64 Christoffel symbols and the 16 Ricci components;
  - the five residual components;
  - the G1 and G2 zero tests;
  - the six background reductions of G3.

  G4 to G6 each reduce one expression in sequence, so they stay serial.
- **G6 order.** The series of n0' is odd, so its remainder is O(y^5). The record prints O(y^4).

Rerun after these changes: every key of the first record keeps its value, and the rerun after the hosted review writes
identical bytes. G1 gains G10 = true and G33 = true, and G3
gains lagrangian_radius_perturbation = 0.

## Corrections to odd-throat-gauge.md

odd-throat-gauge.md keeps its bytes, because a plan receipt pins its digest. The adversarial review of it (agy Neon,
read-only) and the results above leave its conclusion standing and correct four of its statements.

- **Scope.** The conclusion holds for the stiffness law posed on Lagrangian perturbations, which is how the solver
  poses it: in the comoving gauge a fixed y is a fluid element. A law posed on Eulerian perturbations in another gauge
  is a different model. The gauge shift breaks it at order xi (G3 above).
- **The series.** "mm = b/(2 y) - a/4 + c - b y/4" is truncated. The series is b/(2 y) - a/4 + c - b y/4
  + (7 a/16 - c/4) y^2 + O(y^3). The terms -a/4 and -b y/4 come from n0' = y/2 + O(y^3), that is n0''(0) = 1/2. The
  division by s in the constraint assumes s != 0, as the Reach paragraph states.
- **The general gauge, now checked.** With g_ty and delta u^y present, the off-diagonal perturbation drops out of
  E^t_y, and the throat pole of mm has coefficient I0 / 2, with I0 = X'(0) + 2 delta u^y(0) / (s u^t(0))
  (G4 above). The paragraph on the gauge freedom is therefore an exact statement, not only a hand
  derivation.
- **Parity and decay.** The map pairs an odd X with an even xi and delta u^y, so X - 2 y xi stays odd. A mode that
  decays at large |y| stays decaying in the comoving gauge when y xi decays, that is when
  delta u^y / u^t = o(1/|y|). The time displacement adds a constant to the lapse perturbation n. The reduced
  equation contains n only through its derivative (G5 above), so that constant drops out.
