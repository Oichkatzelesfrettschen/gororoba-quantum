# Casimir-like wormhole: engineering and materials investigation

The metric is settled on paper: Cataldo's omega = 3 Casimir-like wormhole solves the Einstein equations exactly
([reconciliation note](casimir-wormhole-zpe-reconciliation.md), machine-checked identities in `gororoba-math`). The
investigation here turns that solution into a builder's requirement sheet, prices each requirement against known
matter, and lists the open engineering items with a falsifier and a cheapest test each.

Tags: [E] retained repository record; [X] value of the exact budget record,
[cataldo_engineering_budget.py](../../../scripts/cataldo_engineering_budget.py) writing
[budget.json](../../evidence/cataldo-engineering-budget/budget.json) under a replay gate
([record README](../../evidence/cataldo-engineering-budget/README.md)); [I] deduction
made here; [P] literature value set beside its opened page in the
[plate-realism record](../../evidence/cataldo-plate-realism/README.md#e7-literature-values).

**Evidence class.** Arithmetic on CODATA constants and on closed forms of an assumed static metric, with growth rates
from a bounded numerical mode search under two declared closures. Every row states what a source would have to
supply; no row establishes that a source exists.

## Verdict in four lines

1. The requirement sheet is closed-form except for its growth times, which come from a bounded mode search under two
   declared closures, and the build fails it at every rung above a measured plate force [E][X].
2. One scaling law governs the volume trade at fixed omega: throat tension times the squared two-sided
   coordinate-volume null-energy integral is independent of radius,
   `tau(r0) I(r0)^2 = (2 / (9 pi)) (c^4/G)^3 = 1.254e131 N^3` at omega = 3 [X][I]. A larger throat lowers the stress
   and raises that volume budget, and across omega > 0 the product stays above `(1 / (8 pi)) (c^4/G)^3` [I]. The law
   belongs to the volume measure: the affine null integral along a radial ray falls as `1/r0` beside the stress [E].
3. The throat tension falls to the atomic stress scale, 1.6e11 Pa, only at `r0 >= 5.49e15 m` (0.58 light-year), where
   the two-sided coordinate budget is 4.95e12 solar masses of null energy [X]. That radius is a necessary condition
   on one stress component; matter at that stress still carries the wrong sign of energy density.
4. Under both declared closures the radial instability e-folds in 0.67 to 1.07 `r0/c` of Killing time at every
   radius [E], and light needs at least 4.19 `r0/c` between antipodal throat points [I], so a correction relayed
   across the throat arrives after a growth factor of 513 under the slope closure and 50 under the isotropic one. A
   response law in place at every patch needs no relay; the retained stiffness law of that kind removes the real
   mode and leaves an oscillating growing pair [E].

## 1. Requirement sheet at r0 = 1e8 m

Closed forms for omega = 3: `|rho(r0)| = c^4 / (24 pi G r0^2)`, `tau = -p_r = 3 |rho|`, `p_t = (5/2) |rho|`,
`M_ADM = c^2 r0 / (3 G)`, two-sided coordinate-volume null-energy integral `I = -(4/3) (c^4/G) r0`.

| Requirement on the source | Value | Class |
|---|---|---|
| Energy density at the throat | -1.605e26 J/m^3 (1.79e9 kg/m^3 mass equivalent) | [E], [X] mass equivalent |
| Radial tension at the throat | 4.815e26 Pa | [E] |
| Radial tension force over the throat sphere | `c^4 / (2 G)` = 6.05e43 N at every radius | [I], [X] value |
| Tangential pressure at the throat | +4.013e26 Pa (`p_t / rho = -5/2`) | [E] ratio, [X] value |
| Trace of the stress tensor | positive at every `r >= r0`; a traceless source is excluded as sole source | [E], machine-checked |
| ADM mass | 22,574 solar masses | [E] |
| Null-energy integral, both ends | -90,296 solar masses (coordinate volume), -163,779 (proper volume) | [E] |
| Null-energy integral along a radial ray | -1.553e35 J/m^2 (affine) | [E] |
| Radial growth time, declared closures | 0.22 s (slope), 0.36 s (isotropic); light time of `r0` is 0.334 s | [E] growth times, [X] light time |
| Transit and tides | 6.11 days free fall, `v_max = 0.661 c`, lateral bound `r0 >= 97,509 km` | [E] |
| Free-field quantum inequality | required density exceeds the conditional bound by 5.70e76 | [E], conditional |

## 2. Scaling laws and the trade across radius [X]

Density and stress fall as `r0^-2`, the volume null-energy budget and the ADM mass rise as `r0`, and the growth time
rises as `r0`. Tension times volume budget squared equals 1.254e131 N^3 on every row. The form of that product
follows from dimensional analysis, since `c^4/G` is the only scale of the theory and `r0` the only length of the
family; the coefficient `2 / (9 pi)` and its dependence on omega and on the measure are the content (item E4).

Across omega the two legs separate [I]. The tension leg is geometric: the radial Einstein equation at a throat with
a regular lapse reads `kappa p_r(r0) = -1 / r0^2`, so `tau(r0) = c^4 / (8 pi G r0^2)` is the Morris-Thorne throat
tension of every static spherical throat, and holds here at every omega with flare-out, omega > 0 or omega < -1.
Over the throat sphere it sums to the force `4 pi r0^2 tau = c^4 / (2 G) = 6.05e43 N`, the same at every radius. The
budget leg carries the equation of state. The two-sided coordinate-volume integral is twice row N3 of the
[number ledger](casimir-wormhole-zpe-reconciliation.md#number-ledger-for-general-omega-ei),
`I = -((1 + omega) / omega) (c^4/G) r0` [E], so `tau I^2 = ((1 + omega) / omega)^2 (c^4/G)^3 / (8 pi)`: `1 / (2 pi)`
at omega = 1 and `2 / (9 pi)` at omega = 3. Since `(1 + omega) / omega > 1` on omega > 0, the product exceeds
`(1 / (8 pi)) (c^4/G)^3 = 7.05e130 N^3` there and approaches it only as omega grows without bound, so the choice of
omega recovers less than a factor 16/9 from the omega = 3 value. On 0 < omega < 1 the ledger integral runs over the
continuation past `r_max = r0 / (1 - omega)`, where the shape function changes sign and the ADM mass is
negative [E]; a model cut at `r_max` keeps `(1 + omega)^2 / (8 pi)`, still above the floor, and owes the stress of
its junction and exterior besides.

The measure sets the direction of the trade [I]. In proper volume the integral gains the factor
`F(omega) = 2 sqrt(omega) arcsin(1 / sqrt(omega + 1))` on omega > 0, which is `pi / sqrt(3)` at omega = 3 [E]. The
proper-volume product is `(F (1 + omega) / omega)^2 (c^4/G)^3 / (8 pi)`, and with `s = 1 / sqrt(omega + 1)` its
factor `F (1 + omega) / omega = 2 arcsin(s) / (s sqrt(1 - s^2))` exceeds 2, so the product stays above
`(1 / (2 pi)) (c^4/G)^3`. Along a radial null ray the affine integral is `I_Gamma = -A(omega) c^4 / (2 pi G r0)` with
`A(omega) = int_0^1 sqrt(1 - u) (1 + u/omega)^(omega/2) du` and `A(3) = 4 pi / (9 sqrt(3)) = 0.806` [E]. It falls as
`1/r0`: a larger throat lowers both the stress and the line integral, and the radius-independent form there is
`tau / I_Gamma^2 = pi G / (2 c^4 A^2)`. The volume integrals count the exotic matter a builder supplies; the line
integral is the quantity that the averaged null energy condition and the quantum inequalities bound.

On the phantom branch omega < -1 the coordinate coefficient is `1 / (72 pi)` at omega = -3/2 and vanishes as omega
approaches -1 from below, while the tension leg stays. That limit is degenerate [I]: the throat lapse
`e^{2 nu(r0)} = ((1 + omega) / omega)^(1 - omega)` goes to zero and `A(omega)` tends to 1, so the affine integral
stays at `-c^4 / (2 pi G r0)` while the coordinate-volume integral vanishes. Both declared closures are ill-posed at
omega = -3/2 [E]. Hypothesis: the vanishing coordinate integral is the small-violation regime that the volume
integral of Visser, Kar and Dadhich quantifies: their eq. 13 integrates `rho + p_r` over `4 pi r^2 dr` on both
sides of the throat, the measure of the budget leg here, and their eq. 21 takes it to zero [P].

| r0 | abs rho (J/m^3) | tension (Pa) | coordinate budget, both ends (abs, M_sun) | growth time, slope closure | equal-density Casimir gap |
|---|---|---|---|---|---|
| 1 m | 1.605e42 | 4.815e42 | 9.03e-4 | 2.24 ns | 4.05e-18 m |
| 1 km | 1.605e36 | 4.815e36 | 0.903 | 2.24 us | 1.28e-16 m |
| 1e6 m | 1.605e30 | 4.815e30 | 903 | 2.24 ms | 4.05e-15 m |
| 1e8 m (Cataldo) | 1.605e26 | 4.815e26 | 90,296 | 0.224 s | 4.05e-14 m |
| 5.49e15 m (0.58 ly) | 5.33e10 | 1.6e11 | 4.95e12 | 142 days | 3.00e-10 m |
| 6.09e20 m (64,328 ly) | 4.33 | 13.0 | 5.50e17 | 43,200 yr | 1.0e-7 m |

- The 0.58 light-year row sets the tension equal to the atomic stress scale, 1.6e11 J/m^3, an order-of-magnitude
  bound on bulk matter (Visser section 13.2, eq. 13.62, as read in the reconciliation note) [E]. Its equal-density
  Casimir gap is 0.30 nm, between the 0.246 nm lattice constant of graphene and the 0.34 nm interlayer spacing of
  graphite [P]. Hypothesis: the agreement is one mechanism seen twice,
  since the ideal law carried down to a lattice spacing is a cohesive stress. The peak static acceleration at that
  radius is 0.14 g [I], inside the retained slow-traversal bound `r0 >= 7.78e14 m` [E].
- The last row sets the density equal to an ideal plate cavity at a 100 nm gap. The throat then spans a galaxy and
  the budget is 5.5e17 solar masses [X].
- A meter-scale throat needs 9e-4 solar masses of null energy at 4.8e42 Pa, 31 decades above the atomic scale [X].
- The growth times of the table are the retained 0.6712 `r0/c` times each radius [X].

## 3. Materials gap per requirement

### 3.1 Negative energy density: ideal plate cavities [X]

Ideal Brown-Maclay plates: `rho_C = -pi^2 hbar c / (720 a^4)`, normal stress `3 rho_C`, an attraction; the table
lists magnitudes. For identical passive plates at zero temperature the Lifshitz energy stays at or below the ideal
value at every gap [E] ([verified results](persona-corpus-verified-results.md#2-verified-physics)). Item E2 sizes the
reduction: model gold and silicon plates hold 11 percent of the ideal energy at 10 nm, and 77 or 76 percent (plasma- or
Drude-model gold) or 30 percent (silicon) at 300 nm
([plate-realism record](../../evidence/cataldo-plate-realism/README.md#e2-reduction-factors-of-real-plates)), so each
row from 10 nm up is an upper bound on those plates; the 1 nm and 0.335 nm rows lie below the reach of the local
models.

| Gap a | abs rho_C (J/m^3) | abs normal stress (Pa) | over the 1e8 m requirement | throat radius of equal density |
|---|---|---|---|---|
| 1 um | 4.334e-4 | 1.300e-3 | 2.70e-30 | 6.09e22 m |
| 100 nm | 4.334 | 13.00 | 2.70e-26 | 6.09e20 m |
| 10 nm | 4.334e4 | 1.300e5 | 2.70e-22 | 6.09e18 m |
| 1 nm | 4.334e8 | 1.300e9 | 2.70e-18 | 6.09e16 m |
| 0.335 nm [P] | 3.441e10 | 1.032e11 | 2.14e-16 | 6.83e15 m |

The 1 um density and the 100 nm stress replay the retained ledger (4.33e-4 J/m^3, 13.0 Pa) [E]. At one graphite
interlayer spacing [P] the ideal law still falls 16 decades short of the 1e8 m throat. The mechanism ledger of the
reconciliation note ([negative energy by mechanism](casimir-wormhole-zpe-reconciliation.md#negative-energy-by-mechanism-and-the-gap-ledger-pei))
and the [exotic-source record](../../evidence/cataldo-exotic-sources/README.md) hold the same comparison for
squeezed light, helium under tension, critical Casimir films and the QCD bag. The equal-density column of section 2
is that ledger's identity `L = (24 pi K)^(1/4) sqrt(l_P r0)` with the plate factor 1.01 [E].

### 3.2 Plate mass [X][I]

A plate pair nets negative energy per area only when the pair's total areal mass stays below
`pi^2 hbar / (720 c a^3)`, the Brown-Maclay energy per area set against `E = m c^2`: 4.82e-24 kg/m^2 at 100 nm and
4.82e-21 kg/m^2 at 10 nm. Two graphene monolayers weigh about 1.5e-6 kg/m^2 [P], a factor 3.2e17 above the allowance
at 100 nm and 3.2e14 at 10 nm, and meet it only at a gap of 1.5e-13 m, 2,300 times below the graphite interlayer
spacing [P]. A real monolayer reflects less than an ideal plate, so those factors are lower bounds: on a model with the
constant sheet conductance `e^2 / (4 hbar)`, the source's form for photon energies up to 3 eV, a graphene pair holds
1/186 of the ideal energy
([plate-realism record](../../evidence/cataldo-plate-realism/README.md#e3-a-perforated-sheet)), which raises the 100 nm factor to about 5.9e19 as a model estimate. A stack that shares
each plate between two cavities moves the gap by `2^(1/3)`. The two material limits leave no window: a
density-matched ideal cavity keeps its stress under the atomic scale 1.6e11 Pa only at gaps of 0.30 nm or more, and
nets negative energy between graphene sheets only below 1.5e-13 m, a factor 2,000 apart in gap and 8.6e9 in areal
mass. Hypothesis (item E3): no sheet of matter is light enough at any gap. Visser's plate-mass bound
(section 12.3.2, eq. 12.36) is the related obstruction, which the reconciliation note reads at
`a_eq = 4.054e-14 m` [E]; the areal-mass inequality here is a deduction [I]. Between the plates
`rho + p_perp = 4 rho_C < 0` holds locally; the averaged null energy along a ray through the plates also takes
their positive contribution, which the energy comparison here does not integrate.

### 3.3 Tension and pressure [E][X][I]

The 1e8 m throat needs 4.815e26 Pa of radial tension against the atomic stress scale 1.6e11 J/m^3, a factor 3.01e15
[E], with 4.0e26 Pa of lateral compression beside it [X]. The null energy condition alone bounds a tension member:
`eps + p_r >= 0` gives an energy density `eps >= tau`, an energy-equivalent mass density of `tau / c^2`, 5.36e9
kg/m^3 at 1e8 m and 5.4e25 kg/m^3 at 1 m [X][I]; the dominant energy condition adds `eps >= p_t` for the lateral
compression. At fixed metric the split between member and remainder is linear [I]: a member with energy density
`eps` and tension `tau_m` raises the negative energy that the remainder supplies by `int eps dV` exactly, and raises
the null-energy deficit `-int (rho + p_r) dV` by `int (eps - tau_m) dV`, between zero and the member's energy. A
member that saturates `eps = tau_m`, a radial string, carries the whole tension at no null-energy cost and leaves a
remainder with no radial pressure and density `-4 |rho|` at omega = 3. A material member sits far from saturation.
Because the force is fixed at `c^4 / (2 G)`, a member of radial depth `L` weighs `(eps / tau_m) (L / r0)` times
`c^2 r0 / (2 G)`, the mass whose horizon radius is `r0`, at every radius; matter of density 2e3 kg/m^3 at the
1.6e11 Pa scale has `eps / tau_m` near 1e9. Structural matter and negative energy density are therefore separate
line items (item E6).

### 3.4 Stability and control [E][I]

Under both declared barotropic closures the omega = 3 throat carries one growing even radial mode, 0.6712 and
1.0731 `r0/c` [E]. The ratio to the light time is independent of radius, so scale buys no margin. The growth times
are in Killing time: the stability script takes modes proportional to `exp(s t)` on the metric `-e^{2 nu} dt^2` with
`e^{nu} = 3r / (3r + r0)`, which is 1 at infinity and 3/4 at the throat. In the static optical metric the
half-circumference of a sphere of radius `r` is `pi (r + r0/3)`, least at the throat, where `(4/3) r0` is the
retained critical impact parameter [E]. Light therefore needs at least `(4/3) pi r0 / c = 4.19 r0/c` of Killing time
between antipodal throat points; the fast mode grows by `exp(4.189 / 0.6712) = 513` in that time and the slow mode
by `exp(4.189 / 1.0731) = 50` [I]. In one e-folding, light covers a proper arc of `(3/4) (0.6712) r0 = 0.50 r0` on
the throat under the slope closure and `0.80 r0` under the isotropic one.

Three retained results bound what those numbers license [E]. The closures themselves carry radial signals at
`sqrt(3) c`, so the comparison sets an acausal growth law against a causal relay. The mode is spherical, so a
response law in place at every patch acts without a relay; a stabilizer is matter and enters the perturbation
equations as such a law. The retained law of that kind, a radial stiffness `C / r^5` in the displacement added to
the isotropic closure, removes the real growing mode above `C = 3.277` and leaves an oscillating growing pair at
every tracked `C` up to 10, where the e-folding time is 14.6 `r0/c`, longer than the antipodal light time; none of
the 21 swept tangential-response rows removes the mode. On the slope closure the same stiffness leaves the real
growing mode in place at each integer `C` from 0 to 10, with e-folding time 0.7755 `r0/c` at `C = 10`
([throat-response record](../../evidence/cataldo-throat-response/README.md#e5-radial-stiffness-on-the-slope-closure)).
Controller architecture, bandwidth and stress authority stay
hypotheses (item E5), and a different matter response needs its own perturbation equations
([radial stability](casimir-wormhole-zpe-reconciliation.md#radial-stability-under-a-declared-fluid-response-ei)).

## 4. Investigation items

Each item states the claim, what counts against it, the cheapest test and the evidence in hand; each prediction
stands recorded here before its run. Steps `engineering-budget-record`, `plate-realism-probes` and
`throat-response-probes` of the plan record `docs/state/plans/open/casimir-like-wormholes.json` own the work status.

| Item | Claim | Falsifier | Cheapest test | Evidence in hand |
|---|---|---|---|---|
| E1 requirement record | The [X] values replay from one record script with a self-test and mutants | A value that differs from the retained records beyond rounding, or an accepted mutant: a one-end integral, a flipped stress sign, a one-plate mass allowance | `scripts/cataldo_engineering_budget.py` under the repository record pattern (`--out`, `--check`, `--self-test`): the closed-form identities are settled on exact expressions before any rounding, and gates `core-self-test-09` and `core-record-check-08` run the self-test and the byte replay | the [record README](../../evidence/cataldo-engineering-budget/README.md) holds the outcome against the prediction |
| E2 real-plate correction | At zero temperature the Lifshitz reduction factor of gold and of silicon stays below 1 and deepens as the gap falls from 300 to 10 nm | A computed factor above 1, or a factor that rises as the gap falls on that range | Zero-temperature Lifshitz integral for gold (Drude and plasma prescriptions) and silicon at 10, 30, 100 and 300 nm, with the two retained dielectric values as control; the thermal term scales as `k_B T / a^3` against `hbar c / a^4` and matters at gaps of order `hbar c / (k_B T)` = 7.6 um at 300 K, outside this range | the retained bound for identical passive plates, 0.204 at eps = 6.3 and 0.223 at 7.1 [E]; the claim holds in the [plate-realism record](../../evidence/cataldo-plate-realism/README.md#e2-reduction-factors-of-real-plates): `eta_E` is 0.110 (plasma-model gold), 0.109 (Drude-model gold) and 0.113 (silicon) at 10 nm and rises with the gap in each of the six sequences, to 0.770, 0.756 and 0.301 at 300 nm; the free-electron models sit 4 to 9 percent below the measured-data factors of gold at 0.1 um |
| E3 perforated and 2D plates | Against the graphene-pair baseline, perforating or diluting a sheet lowers its Casimir energy at least as fast as its mass: the energy-to-mass ratio gains no factor above 1 against the 3.2e14 needed at 10 nm | A geometry whose ratio gains above 1, which refutes the rate claim, or 10 or more, which refutes a gain under one decade | A perforation of period below the gap with a declared reflectivity model, rim and support mass counted; the independent-patch limit, where energy and mass both scale with fill fraction and the gain is 1 by construction, is the control; hypothesis for a universal bound: one electron per `a^2` already exceeds the allowance at every gap above 5.3e-15 m | the [plate-realism record](../../evidence/cataldo-plate-realism/README.md#e3-a-perforated-sheet), on coated-disk holes homogenized to a sheet conductance, at fill fractions 0.9 to 0.1 with rim and support mass set to zero: the claim holds on the constant-conductance graphene sheet (gains 0.53 to 0.91) and the rate claim fails on a lossless plasma sheet (24 of 25 cells gain, at most 3.45); every tested gain stays under one decade, and each is a ratio inside its own sheet model, so none recovers any part of the 3.2e14 that the graphene pair misses; in the limit of patches far larger than the gap, registered masks keep the gain at 1 and independently placed masks give `f`; a perforation gains exactly when the logarithmic slope of the energy in the sheet strength lies below `log f / log(f / (2 - f))` |
| E4 trade invariant | `tau I^2 = ((1 + omega)/omega)^2 (c^4/G)^3 / (8 pi)` for the two-sided coordinate-volume integral at every omega with flare-out; infimum `1/(8 pi)` of `tau I^2/(c^4/G)^3` on omega > 0, unattained; proper-volume factor `F(omega)` and affine factor `A(omega)` as in section 2 | A ledger coefficient that disagrees; a cut at `r_max` that departs from `(1 + omega)^2/(8 pi)`; `F(3)` or `A(3)` off the retained values; a sample omega where a ball quadrature misses its closed form | The symbolic two-sided integral in the budget script against the retained ledger rows at omega = -3/2, 1/2, 1 and 3, with the cut at `r_max` for omega = 1/2 and `F(3)`, `A(3)` against the retained floats; for `F(omega)` and `A(omega)` away from omega = 3, a ball quadrature at further omega against `F = 2 sqrt(omega) asin(1/sqrt(1 + omega))` on omega > 0 and `A = (2/3) 2F1(-omega/2, 1; 5/2; -1/omega)`, which gives `A(2) = 4/5` [X] | pi times the product equals `((1 + omega)/omega)^2/8` as a rational-function identity, with 1/72, 9/8, 1/2 and 2/9 at the four values and 9/32 at the cut; `F(3)` and `A(3)` follow from their antiderivatives, the one of `A(3)` certified by a polynomial identity, and lie within two units in the last place of the retained floats and within 1e-60 of ball quadratures [X]; at omega = -2, -3/2, 1/2, 1, 2, 3 and 5 the ball quadratures of `F` and `A` lie within 1e-60 of the closed forms, with `2 sqrt(-omega) asinh(1/sqrt(-omega - 1))` for `F` on omega < -1, `A(1) = pi/4`, `A(2) = 4/5`, `A(-2) = 4 - pi`, the reduction of the source's affine integral to `A` settled for symbolic omega on omega > 0 and omega < -1, and pi times the proper-volume product, in units of `(c^4/G)^3`, above `1/2 + 1/(2 omega)` at the five positive samples [X] and, by the bound `1 + u/omega < 1 + 1/omega` of the integrand of `F`, at every omega > 0 [I]; between the samples the hypergeometric form of `A` rests on Euler's integral [I] |
| E5 local response law | On the slope closure the radial stiffness law has a neutral real root at a `C` of order 3 and leaves a growing oscillating pair above it, as on the isotropic closure; no static stiffness up to `C = 10` clears `Re(s) > 0` | A `C` in [0, 10] on the slope closure with no root in `Re(s) > 0`, real or complex, or a neutral root below `C = 1e-3` | Solve the `s^2 = 0` equation for the neutral `C` on the slope closure, then search complex roots above it by the retained shooting method; a damping term in `s X` is the next law | isotropic closure [E]: neutral root at `C = 3.277`, growing pair tracked on [3.28125, 10], e-folding time 14.6 `r0/c` at `C = 10`; slope closure in the [throat-response record](../../evidence/cataldo-throat-response/README.md#e5-radial-stiffness-on-the-slope-closure) [E]: the first claim fails on the tested grid, since at each integer `C` from 0 to 10 the real growing root stays (`s^2` from 2.2197 to 1.663, e-folding time 0.6712 to 0.7755 `r0/c`), still 1.518 at the exploratory `C = 20`, and `W(0; C)` keeps one sign on `C` = 2 to 10; the second claim holds at those eleven `C`; the stiffness enters both closures with the same coefficients; the robin start of `W(0)` is complex on the slope closure below `C = 8 sqrt(5) - 16`; the pair question stays open, since the box winding count failed its doubled-sampling rule |
| E6 member mass budget | Fixed metric [I]: a member raises the supplied negative energy by its energy and the null-energy deficit by `int (eps - tau_m) dV >= 0`. Open: a matched shell that carries part of the tension changes the geometry, and its two-sided budget, junction stress and both exteriors counted in one measure, is at least the bare throat's | A matched shell geometry with a smaller budget than the bare throat in the same measure | Thin-shell junction at the throat, beside the retained Poisson-Visser shell comparison of the reconciliation note | the fixed-metric identity of section 3.3; the [throat-response record](../../evidence/cataldo-throat-response/README.md#e6-matched-shells) [X]: the open claim fails in `M_r = int (rho + p_r) dV` and `M_E = int rho dV`, since a Schwarzschild exterior matched at `r = a` with `2M = b(a)` leaves a shell with `sigma = 0` and `P = 1/(16 pi a^3 sqrt(1 - b(a)/a)) > 0` and budgets `-(4/3)(1 - 1/a)` and `-(1/3)(1 - 1/a)`, smaller than the bare -4/3 and -1/3 in magnitude (the Visser-Kar-Dadhich mechanism); cut and paste at `r = a` makes both larger in magnitude than the bare values; the interior matter and the shell pressure remain to be supplied |
| E7 literature values [P] | Graphene pair areal mass 1.526e-6 kg/m^2, graphite interlayer spacing 0.335 nm, the lattice-spacing comparison of the 0.58 light-year row, the Visser-Kar-Dadhich reading of section 2, and the 1.3e11 Pa graphene strength behind the `throat_at_tension_1.3e11_Pa` row of `budget.json`, a sheet strength over an effective thickness that no table here uses | The page gives a value more than 5 percent from the quoted one, or a different quantity: a monolayer against a pair, a graphite spacing against a free-sheet gap, a sheet strength against a bulk stress | Open the primary sources through the documents route | each value stands beside its page in the [plate-realism record](../../evidence/cataldo-plate-realism/README.md#e7-literature-values), none withdrawn: areal mass 0.3 percent above the honeycomb value at 1.42 A, spacing 1.5 percent below the printed 3.4 A, the 0.30 nm gap between the lattice constant and the spacing, the strength equal to the intrinsic stress 130 GPa of Lee et al. p. 388, their 42 N/m over the effective thickness 0.335 nm, and the Visser-Kar-Dadhich measure at their eqs. 9 and 13 |

## 5. What a laboratory can build

The measured rung stays the plate force (Lamoreaux 1997 in the
[evidence ladder](casimir-wormhole-zpe-reconciliation.md#evidence-ladder-pe)). The ideal-plate law computes 13.0 Pa
at 100 nm [E]; that figure is a computed stress and stays a separate class from the measured force.
A bench program of that kind measures the stress of E2 directly; the ratio of E3 also needs the plate mass and an
energy reconstruction, the force integrated over separation. It measures a force between bodies and no curvature,
and the 26-decade density gap to the 1e8 m throat stands at 100 nm.

## Replay

The [record README](../../evidence/cataldo-engineering-budget/README.md#replay) holds the replay commands of the
budget record and its gates.
