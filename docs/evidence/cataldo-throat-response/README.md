# Throat response: radial stiffness on the slope closure, and matched shells

`scripts/cataldo_throat_response.py` writes [response.json](response.json) with `--out` and compares it byte for byte
with `--check`; `--self-test` refuses the mutants listed under Controls. The [prediction record](prediction.md) was
committed before the script existed. The record answers items E5 and E6 of the
[engineering note](../../notes/topics/casimir-wormhole-engineering-materials.md). Units are G = c = r0 = 1 with
omega = 3.

**Evidence class.**

- E6 is exact algebra on an assumed metric. sympy integrates the rational densities exactly and keeps the shell terms
  as surds.
  - Each closed form is compared with the computed budget at the seven shell radii 65/64, 9/8, 3/2, 2, 4, 10 and
    100, to 1e-50 at 60 digits.
  - A sign is decided where its 60-digit value lies farther than 1e-40 from zero.
  - A value is written at six significant digits once a relative move of 1e-30 leaves its string unchanged.
- E5 is IEEE double through the retained two-sided shooting solver of `scripts/cataldo_wormhole_stability.py`, whose
  bytes this record leaves unchanged.
  - Each value is written at the most decimals, up to four, that all of its variants share.
  - A value counts under the prediction's rule only when every variant converged (Newton distance `|W / W'|`
    below 1e-9, matching residual below 1e-4) and the variants agree to 1e-4 relative.
- Neither item models a material. E5 asks whether one declared response law stabilizes the throat, and E6 asks what a
  matched geometry costs in three stated measures.

## E5: radial stiffness on the slope closure

**Law.**

- The slope closure (`Dp_r = 3 Drho`, `Dp_t` from the background slope) plus a radial stiffness `C / r^5` in the
  displacement.
- The reduced even-mode coefficients are linear in the stiffness and contain no product of the stiffness with the
  tangential response. `--self-test` checks this on the generic reduction and refuses a planted `px beta` and a
  planted `px^2` term.
- So the law's coefficients equal the slope closure's plus the difference of the retained `stiff:C` and `stiff:0`
  closures, which share the radial response `omega`.
- At C = 0 the tables equal the slope closure's bit for bit.

**Search.** Successive seeded solves walk C = 0, 1, ..., 10, and each C starts from the root its predecessor
accepted.

- Each C is solved under both outer conditions (robin, dirichlet), outer radii 30 and 60, and throat starts 1e-5 and
  1e-6.
- A row is accepted when every variant is finite, has a Newton distance `|W / W'|` below 1e-9 and a matching
  residual below 1e-4, is real and at or above s^2 = 0.02, and all eight agree to 1e-4 relative. The walk stops at the
  first row that fails.
- Two observations are recorded at each C:
  - the sign changes of `W` under the robin outer condition, throat start 1e-6, on the positive axis
    `0.001 <= s^2 <= 3` (600 points, outer radius 60);
  - the sign of `W(s^2 = 0; C)` at outer radius 400.
- C = 15, 20, 30 and 40 are exploratory, outside the prediction, seeded from the C = 10 root.

| C | s^2 | e-folding time (r0/c) | sign changes on the axis | sign of W(0) |
|---|---|---|---|---|
| 0 | 2.2197 | 0.6712 | 1 | complex |
| 1 | 2.1201 | 0.6868 | 1 | complex |
| 2 | 2.0338 | 0.7012 | 1 | -1 |
| 3 | 1.9596 | 0.7144 | 1 | -1 |
| 4 | 1.8959 | 0.7263 | 1 | -1 |
| 5 | 1.841 | 0.7370 | 1 | -1 |
| 6 | 1.7944 | 0.7465 | 1 | -1 |
| 7 | 1.7540 | 0.7551 | 1 | -1 |
| 8 | 1.7192 | 0.7627 | 1 | -1 |
| 9 | 1.6890 | 0.7695 | 1 | -1 |
| 10 | 1.663 | 0.7755 | 1 | -1 |

Every row passes its gates.

**Complex W(0) at C = 0 and 1.** The robin outer start takes the decaying root of the local characteristic equation.
At s^2 = 0 its discriminant is `l^2 (gamma^2 - 4 beta)`.

- Where the slope closure's tangential response tends to -3, that discriminant tends to `C^2/16 + 2C - 4`. It is
  negative below `C = 8 sqrt(5) - 16 = 1.8885`, where the start and `W(0)` are complex. The isotropic closure's
  value is `12 + C^2/16`, positive at every C.
- The formula gives -4 at C = 0 and -1.9375 at C = 1. The record stores the consequence: `w0_sign` is
  `"complex"` at C = 0 and 1 and real from C = 2 on, at outer radius 400.
- The retained threshold solver therefore needs another zero-energy outer condition below C = 1.8885.

**Exploratory rows.**

- C = 15 and 20 give s^2 = 1.5710 and 1.518, both accepted.
- At C = 30 the variants give 1.4603 and 1.4604, but at least one variant misses the convergence gate. The walk stops
  there, so C = 40 is not solved.

| Id | Predicted | Outcome |
|---|---|---|
| S1 | one neutral C* in [3.0, 6.0], above the isotropic 3.277 | **fails** on the tracked branch at the integer C of the grid: its shared s^2 string runs from 2.2197 at C = 0 to 1.663 at C = 10, and the walk never stops, so no threshold search starts. On C = 2 to 10 the sign of `W(0; C)` never changes, and `validate_e5` requires `W(0; 3)` and `W(0; 6)` to share a sign, which one simple neutral point in [3, 6] would break; the isotropic control's changes between C = 3 and 4, beside its threshold. A neutral point between grid points or on another branch is not excluded. |
| S2 | below C* every tracked root has Re(s) > 0 | holds at all eleven integer C, each row accepted |
| S3 | a growing oscillating pair above C* | untested: the record holds no pair search |
| S4 | the pair's e-folding time at C = 10 between 5 and 50 | untested: the record holds no pair search. The real root at C = 10 has e-folding time 0.7755. |

**Verdict.**

- The prediction fails on its tested grid. At each integer C from 0 to 10, the radial stiffness that clears the real
  growing mode of the isotropic closure at C = 3.277 leaves the slope closure's real mode in place. It lowers s^2 from
  2.2197 to 1.663, lengthening the e-folding time from 0.6712 to 0.7755.
- The exploratory rows show the decrease flattening, with s^2 = 1.518 at C = 20.
- Item E5's own claim, that no static stiffness up to C = 10 clears `Re(s) > 0`, holds at the eleven sampled C on
  this closure.

**Mechanism.** The stiffness enters the two closures' equations with the same coefficients, so the difference lies
in the modes. s^2 falls by 0.0996 from C = 0 to 1 here, and by 0.266 on the isotropic closure from its retained
0.8684.

- **Hypothesis:** the slope mode overlaps the `C / r^5` term less than the isotropic mode does.
- **Next discriminating check:** the first-order shift `ds^2 / dC` at C = 0, computed from the eigenfunction through
  the Lagrange identity of the continuation script, against the measured slopes.

**Control.** The isotropic closure runs through the same code.

- It reproduces the retained C = 0 growth time 1.0731 and the retained neutral root 3.2770, solved from
  `W(s^2 = 0; C) = 0` at outer radii 400 and 800 to a bracket of 1e-7. Its `W(0)` sign flips between C = 3 and 4.
- Its row at C = 3, close to that root, fails the gates: 0.0732 at radius 200 against 0.2235 to 0.2239 at 800. The
  walk stops there, and the threshold search runs on [2, 4].

**Not done.**

- The prediction's box for complex roots is `-4 <= Re(s^2) <= 1`, `0 < Im(s^2) <= 2`. The winding count over it,
  with its lower edge at `Im(s^2) = 0.005` (a deviation from the predicted box), changed under doubled sampling on
  both closures. That includes the isotropic control at C = 10, where the retained answer is one pair. The count
  failed the prediction's own convergence rule and is not in the record; the script retains no producer for it.
- The record therefore makes no statement about complex roots on the slope closure, and none about the fastest mode.
- **Exploratory, after the record:** the finite-difference spectrum of the stability search was run on this law.
  - Command: `"$PYTHON" -B -W error scripts/cataldo_throat_response.py --explore-spectrum`, 23 s on the
    workstation. It runs `spectrum_probe` at both map scales of the stability search (2.0 and 4.0), and counts an
    eigenvalue when `_converged` matches it between n and 2n; a counted eigenvalue is real when
    `|Im(s^2)| < 1e-4` and a pair otherwise, and a real one is growing above `s^2 = 1e-6`.
  - Slope law, n = 600 against 1200: at each integer C from 0 to 10 the method gives one positive real eigenvalue;
    at C = 10 the two map scales give 1.6626 and 1.6622, beside the record's shared string 1.663. It finds no
    converged complex pair.
  - Isotropic law, each C at n = 600 and 1200:
    - C = 0 and 2 give the real roots 0.8684 and 0.3376.
    - C = 10 gives the pair s^2 = -1.658 ± 0.177i in all four runs.
    - C = 4 gives no eigenvalue at scale 2.0 with n = 600. Its three other runs give a value near s^2 = -0.19 with
      `|Im(s^2)| <= 0.001`, at the edge of the method's tolerance. That matches the retained `stiff:4` verdict:
      unresolved, a complex candidate without a converged match across map scales.
  - So the method sees a well-separated pair where one is known, and leaves a near-real candidate undecided.
  - The exploration ran after the record, under no prediction. A prediction for this pair search, committed before a
    run on fresh C, is the next check that can move S3 and S4.

## E6: matched shells

**Measures.**

- `M_r = int (rho + p_r) dV`, `M_t = int (rho + p_t) dV` and `M_E = int rho dV`.
- Each is two-sided, in coordinate volume `dV = 4 pi r^2 dr`, with a shell at radius a counted as `4 pi a^2` times
  its surface density.
- A shell carries `sigma` in `rho` and its surface pressure `P` in `p_t`, and contributes nothing to `p_r`.

**Bare throat.** `M_r = -4/3`, `M_E = -1/3` and `M_t = +0.575364`.

**Families.**

- **Family A** (cut and paste): two copies of the Cataldo region `r >= a` joined by one shell.
- **Family B:** the Cataldo region `1 <= r <= a` on each side, matched at `r = a` to a Schwarzschild exterior with
  `2M = b(a)`.

| a | A: M_r | A: M_E | A: M_t | B: M_r | B: M_E | B: M_t | B: shell P |
|---|---|---|---|---|---|---|---|
| 65/64 | -1.60318 | -0.618567 | 0.458351 | -0.0205128 | -0.00512821 | 3.45169 | 0.132848 |
| 9/8 | -2.03910 | -1.15021 | 0.189656 | -0.148148 | -0.0370370 | 1.22742 | 0.0368164 |
| 3/2 | -2.80374 | -2.13708 | -0.382008 | -0.444444 | -0.111111 | 0.696256 | 0.00923511 |
| 2 | -3.72172 | -3.22172 | -1.00101 | -0.666667 | -0.166667 | 0.594390 | 0.00325598 |
| 4 | -7.54444 | -7.29444 | -3.16812 | -1.00000 | -0.250000 | 0.553954 | 3.44857e-4 |
| 10 | -19.4206 | -19.3206 | -9.26699 | -1.20000 | -0.300000 | 0.561632 | 2.06295e-5 |
| 100 | -199.342 | -199.332 | -99.3267 | -1.32000 | -0.330000 | 0.573725 | 1.99614e-8 |

Family B's shell has `sigma = 0` at every radius.

| Id | Predicted | Outcome |
|---|---|---|
| T1 | family A `M_r = -2 sqrt((3a + 1)(a - 1)/3) - 4/(3a)`, larger in magnitude than 4/3 | holds at all seven radii |
| T2 | family A `M_E = -2 sqrt((3a + 1)(a - 1)/3) - 1/(3a)`, larger in magnitude than 1/3 | holds at all seven radii |
| T3 | family B `sigma = 0` | holds at all seven radii |
| T4 | family B `P = 1 / (16 pi a^3 sqrt(1 - b(a)/a)) > 0` | holds at all seven radii |
| T5 | family B `M_r = -(4/3)(1 - 1/a)`, `M_E = -(1/3)(1 - 1/a)`, both below the bare magnitudes | holds at all seven radii |
| T6 | family B in `M_t`: not predicted | above the bare 0.575364 at a = 65/64 to 2, below it at a = 4, 10 and 100, positive at every radius |

**Verdict.**

- The item's open claim fails in `M_r` and `M_E`. Family B is a matched geometry whose budget is smaller in
  magnitude than the bare throat's in both measures, which is the falsifier the item states.
- The mechanism is that of Visser, Kar and Dadhich (2003). The Schwarzschild exterior removes the negative-energy tail
  beyond a. The shell that joins it carries no surface energy, and its positive surface pressure satisfies
  `sigma + P >= 0`.
- Family A shows the opposite: cutting and pasting adds a shell of negative surface energy, which makes both budgets
  larger in magnitude than the bare values at every tested radius.
- In `M_t`, family B is positive at every radius. It lies above the bare value at a = 65/64 to 2, where the shell
  pressure is large, and below it at a = 4, 10 and 100.
- None of this supplies the interior matter or the shell's pressure. The interior keeps `rho = -1/(24 pi r^4)` on
  `1 <= r <= a`.

## Controls

- The Morris-Thorne densities reproduce the Cataldo `8 pi rho = -1/(3 r^4)` and `p_r = 3 rho` and satisfy the static
  conservation law exactly. The Schwarzschild densities vanish.
- The shell equations reproduce the Poisson-Visser thin-shell values `sigma = -sqrt(1 - 2M/a)/(2 pi a)` and
  `P = (1 - M/a)/(4 pi a sqrt(1 - 2M/a))` on a symmetric Schwarzschild junction.
- `--self-test` refuses or detects each of these mutants:
  - a shell side with its normal reversed, refused by the Poisson-Visser control, and T1 breaks;
  - `p_t` without its `Phi'^2` term, refused by the conservation control;
  - the shells left out of the budget, detected through T1 and T2, which are recorded predictions rather than
    admission checks;
  - a row gate that passes NaN, a negative variant, a split or a large residual;
  - a stiffness coupled to the tangential response, or entering squared;
  - a moved isotropic threshold, a moved C = 0 root of either closure, and a gap in the tracked grid;
  - a moved verdict of S1 (out of range, below the isotropic threshold) or S2 (a truncated branch, a split row, a
    decayed root).
- `tests/scripts/test_cataldo_throat_response.py` recomputes every value of every E6 row from closed forms in exact
  rationals, `math.sqrt` and `math.log`, the bare `M_t = 2 log(4/3)` included.
  - The `M_t` closed forms are `2 log((3a + 1)/(3a)) - 3a^2 sqrt(f)/(3a + 1)` for family A and
    `2 log(4a/(3a + 1)) + 1/(2a sqrt(f))` for family B, with `f = 1 - b(a)/a`.
  - The tests also check that the stiffness law at C = 0 is the slope closure.

## Replay

- `"$PYTHON" -B -W error scripts/cataldo_throat_response.py --check docs/evidence/cataldo-throat-response/response.json`
- `"$PYTHON" -B -W error scripts/cataldo_throat_response.py --self-test`
- Gates `core-cataldo-throat-response-check` and `core-cataldo-throat-response-self-test` of `ci/gates.json` run them.
- `--out` also writes [response.platform.json](response.platform.json): the CPU model, NumPy dispatch targets and
  OpenBLAS cores of the run, in the fields `ci/run_gates.py` prints as its numeric stack. A byte mismatch under
  `--check` prints that platform beside the running one, which separates a platform change from a changed result.
