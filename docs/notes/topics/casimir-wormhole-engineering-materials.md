# Casimir-like wormhole: engineering and materials investigation

The metric is settled on paper: Cataldo's omega = 3 Casimir-like wormhole solves the Einstein equations exactly
([reconciliation note](casimir-wormhole-zpe-reconciliation.md), machine-checked identities in `gororoba-math`). The
investigation here turns that solution into a builder's requirement sheet, prices each requirement against known
matter, and lists the open engineering items with a falsifier and a cheapest test each.

Tags: [E] retained repository record; [X] exploratory arithmetic of
[engineering_budget.py](../../evidence/cataldo-engineering-budget/engineering_budget.py), written to
[budget.json](../../evidence/cataldo-engineering-budget/budget.json), bound to no gate yet; [I] deduction made here;
[U] literature value quoted from memory, source not opened on the page, to be opened or withdrawn.

**Evidence class.** Arithmetic on CODATA constants and on closed forms of an assumed static metric. Every row states
what a source would have to supply; no row establishes that a source exists.

## Verdict in four lines

1. The requirement sheet is exact and the build fails it at every rung above a measured plate force [E][X].
2. One scaling law governs every trade at fixed omega: tension times the squared null-energy budget is independent of
   radius, `tau(r0) I(r0)^2 = (2 / (9 pi)) (c^4/G)^3 = 1.254e131 N^3` at omega = 3 [X][I]. A larger throat lowers the
   stress and raises the budget; no radius lowers both, and across omega > 0 the product stays above
   `(1 / (8 pi)) (c^4/G)^3` [I].
3. Bulk matter carries the throat tension only at `r0 >= 5.49e15 m` (0.58 light-year), where the two-sided budget is
   4.95e12 solar masses of null energy [X].
4. Under both declared closures the radial instability e-folds in 0.67 to 1.07 `r0/c` of Killing time at every
   radius [E], so a signal from one point of the throat reaches the antipode 6.2 e-foldings late under the slope
   closure and 3.9 under the isotropic one; only local, distributed control stays causally possible [I].

## 1. Requirement sheet at r0 = 1e8 m

Closed forms for omega = 3: `|rho(r0)| = c^4 / (24 pi G r0^2)`, `tau = -p_r = 3 |rho|`, `p_t = (5/2) |rho|`,
`M_ADM = c^2 r0 / (3 G)`, two-sided coordinate null-energy integral `I = -(4/3) (c^4/G) r0`.

| Requirement on the source | Value | Class |
|---|---|---|
| Energy density at the throat | -1.605e26 J/m^3 (1.79e9 kg/m^3 mass equivalent) | [E] |
| Radial tension at the throat | 4.815e26 Pa | [E] |
| Tangential pressure at the throat | +4.013e26 Pa (`p_t / rho = -5/2`) | [E] ratio, [X] value |
| Trace of the stress tensor | positive at every `r >= r0`; a traceless source is excluded as sole source | [E], machine-checked |
| ADM mass | 22,574 solar masses | [E] identity 1/3, [X] value |
| Null-energy integral, both ends | -90,296 solar masses (coordinate), -163,779 (proper volume) | [E] |
| Radial growth time, declared closures | 0.22 s (slope), 0.36 s (isotropic); light time of `r0` is 0.334 s | [E] |
| Transit and tides | 6.11 days free fall, `v_max = 0.661 c`, lateral bound `r0 >= 97,509 km` | [E] |
| Free-field quantum inequality | required density exceeds the conditional bound by 5.70e76 | [E], conditional |

## 2. Scaling laws and the trade across radius [X]

Density and stress fall as `r0^-2`, the null-energy budget and the ADM mass rise as `r0`, and the growth time rises
as `r0`. Tension times budget squared equals 1.254e131 N^3 on every row. The form of that product follows from
dimensional analysis, since `c^4/G` is the only scale of the theory and `r0` the only length of the family; the
coefficient `2 / (9 pi)` and its dependence on omega are the content (item E4).

Across omega the two legs separate [I]. The throat tension `tau(r0) = c^4 / (8 pi G r0^2)` holds at every omega,
since `p_r = omega rho` and `kappa rho(r0) = -1 / (omega r0^2)`. The two-sided budget is twice row N3 of the
[number ledger](casimir-wormhole-zpe-reconciliation.md#number-ledger-for-general-omega-ei),
`I = -((1 + omega) / omega) (c^4/G) r0` [E]. Their product is
`tau I^2 = ((1 + omega) / omega)^2 (c^4/G)^3 / (8 pi)`: `1 / (2 pi)` at omega = 1, `2 / (9 pi)` at omega = 3, and
above the floor `1 / (8 pi)`, 7.05e130 N^3 (hand arithmetic, outside `budget.json`), at every omega > 0, so the choice of omega recovers at most a factor
16/9 from the omega = 3 value. On the phantom branch omega < -1 the coefficient is `1 / (72 pi)` at omega = -3/2 and
vanishes as omega approaches -1 from below; the tension leg stays, and the slope closure is ill-posed at
omega = -3/2 [E]. Hypothesis: that limit is the small-violation regime that the volume integral of Visser, Kar and
Dadhich quantifies.

| r0 | abs rho (J/m^3) | tension (Pa) | budget, both ends (M_sun) | growth time, slope closure | equal-density Casimir gap |
|---|---|---|---|---|---|
| 1 m | 1.605e42 | 4.815e42 | 9.03e-4 | 2.24 ns | 4.05e-18 m |
| 1 km | 1.605e36 | 4.815e36 | 0.903 | 2.24 us | 1.28e-16 m |
| 1e6 m | 1.605e30 | 4.815e30 | 903 | 2.24 ms | 4.05e-15 m |
| 1e8 m (Cataldo) | 1.605e26 | 4.815e26 | 90,296 | 0.224 s | 4.05e-14 m |
| 5.49e15 m (0.58 ly) | 5.33e10 | 1.6e11 | 4.95e12 | 142 days | 3.00e-10 m |
| 6.09e20 m (64,328 ly) | 4.33 | 13.0 | 5.50e17 | 43,200 yr | 1.0e-7 m |

- The 0.58 light-year row sets the tension equal to the bulk atomic limit, 1.6e11 J/m^3 (Visser section 13.2,
  eq. 13.62, as read in the reconciliation note) [E]. Its equal-density Casimir gap is 0.30 nm, the order of a
  lattice spacing [U].
- The last row sets the density equal to an ideal plate cavity at a 100 nm gap. The throat then spans a galaxy and
  the budget is 5.5e17 solar masses [X].
- A meter-scale throat needs 9e-4 solar masses of null energy at 4.8e42 Pa, 31 decades above the atomic limit [X].
- The growth times of the table are the retained 0.6712 `r0/c` times each radius; the 43,200 yr of the last row is
  hand arithmetic outside `budget.json`.

## 3. Materials gap per requirement

### 3.1 Negative energy density: ideal plate cavities [X]

Ideal Brown-Maclay plates: `rho_C = -pi^2 hbar c / (720 a^4)`, pressure `3 rho_C`. Real plates fall below the ideal
law once the gap nears the plasma wavelength (hypothesis: open item E2).

| Gap a | abs rho_C (J/m^3) | pressure (Pa) | over the 1e8 m requirement | throat radius of equal density |
|---|---|---|---|---|
| 1 um | 4.334e-4 | 1.300e-3 | 2.70e-30 | 6.09e22 m |
| 100 nm | 4.334 | 13.00 | 2.70e-26 | 6.09e20 m |
| 10 nm | 4.334e4 | 1.300e5 | 2.70e-22 | 6.09e18 m |
| 1 nm | 4.334e8 | 1.300e9 | 2.70e-18 | 6.09e16 m |
| 0.335 nm | 3.441e10 | 1.032e11 | 2.14e-16 | 6.83e15 m |

The 1 um density and the 100 nm pressure replay the retained ledger (4.33e-4 J/m^3, 13.0 Pa) [E]. At one graphite
interlayer spacing [U] the ideal law still falls 16 decades short of the 1e8 m throat. The mechanism ledger of the
reconciliation note ([negative energy by mechanism](casimir-wormhole-zpe-reconciliation.md#negative-energy-by-mechanism-and-the-gap-ledger-pei))
and the [exotic-source record](../../evidence/cataldo-exotic-sources/README.md) hold the same comparison for
squeezed light, helium under tension, critical Casimir films and the QCD bag. The equal-density column of section 2
is that ledger's identity `L = (24 pi K)^(1/4) sqrt(l_P r0)` with the plate factor 1.01 [E].

### 3.2 Plate mass [X][I]

A plate pair nets negative energy per area only when its areal rest mass stays below `pi^2 hbar / (720 c a^3)`:
4.82e-24 kg/m^2 at 100 nm and 4.82e-21 kg/m^2 at 10 nm. Two graphene monolayers weigh about 1.5e-6 kg/m^2 [U], a
factor 3e17 above the allowance at 100 nm and 3e14 at 10 nm, and reach it only at a gap of 1.5e-13 m, 2,300 times
below their own interlayer spacing. The plates outweigh the vacuum energy they bound at every gap a solid holds.
Visser's plate-mass bound (section 12.3.2, eq. 12.36) is the related obstruction, which the reconciliation note
reads at `a_eq = 4.054e-14 m` [E]; the areal-mass inequality here is a deduction [I]. Between the plates
`rho + p_perp = 4 rho_C < 0` holds locally; the averaged null energy along a ray through the plates takes their
positive contribution.

### 3.3 Tension and pressure [E][X][I]

The 1e8 m throat needs 4.815e26 Pa of radial tension against 1.6e11 J/m^3 for bulk atomic matter, a factor 3.01e15
[E], with 4.0e26 Pa of lateral compression beside it [X]. A positive-energy member that obeys the dominant energy
condition carries tension `tau` only at energy density `tau` or more, a mass density of `tau / c^2`: 5.36e9 kg/m^3
at 1e8 m and 5.4e25 kg/m^3 at 1 m [X][I]. Structural matter and negative energy density are therefore separate
line items: a strong member adds positive energy that the source must offset (item E6).

### 3.4 Stability and control [E][I]

Under both declared barotropic closures the omega = 3 throat carries one growing even radial mode, 0.6712 and
1.0731 `r0/c` [E]. The ratio to the light time is independent of radius, so scale buys no control margin. The growth
times are in Killing time: the stability script takes modes proportional to `exp(s t)` on the metric
`-e^{2 nu} dt^2` with `e^{nu} = 3r / (3r + r0)`, which is 1 at infinity and 3/4 at the throat [E]. The optical
half-circumference `pi (r + r0/3)` of a sphere of radius `r` is least at the throat, so light needs at least
`(4/3) pi r0 / c = 4.19 r0/c` of Killing time between antipodal throat points; the fast mode grows by
`exp(4.189 / 0.6712) = 513` in that time and the slow mode by `exp(4.189 / 1.0731) = 50` [I]. A static throat
observer's clock runs at 3/4 of that rate and reads the same ratios. A stabilizer therefore senses and acts within
a patch much smaller than `0.67 r0`, at every patch of the throat at once, with stress authority set against the
1e26 Pa background at 1e8 m. The verdict holds for the declared closures; a different matter response needs its
own perturbation equations
([radial stability](casimir-wormhole-zpe-reconciliation.md#radial-stability-under-a-declared-fluid-response-ei)).

## 4. Investigation items

Each item states the claim, what counts against it, the cheapest test and the evidence in hand; each prediction
stands recorded here before its run. Step `engineering-materials-budget` of the plan record
`docs/state/plans/casimir-like-wormholes.json` owns the work status.

| Item | Claim | Falsifier | Cheapest test | Evidence in hand |
|---|---|---|---|---|
| E1 requirement record | The [X] values replay from one record script with a self-test and mutants | A value that differs from the retained ledger beyond rounding | Move `engineering_budget.py` to the repository record pattern (`--out`, `--check`, `--self-test`) and bind a gate | seven values match the retained records to the printed digits: throat density, tension, equal-density gap, both null-energy integrals, the 1 um density and the 100 nm pressure |
| E2 real-plate correction | Lifshitz theory with tabulated permittivity keeps real gold or silicon plates below the ideal law at every gap, with the largest loss under 100 nm | A material whose computed pressure exceeds the ideal law at any gap | Lifshitz integral for gold (Drude and plasma prescriptions) at 10, 30, 100 and 300 nm | none |
| E3 perforated and 2D plates | Thinning or perforating a plate lowers its Casimir energy at least as fast as its mass, so the energy-to-mass ratio gains under one decade against the factor 3e14 at 10 nm | A geometry whose ratio gains more than one decade | Scattering-formula estimate with a declared reflectivity model of a perforated plate, fill fraction 0.1 to 1 | none |
| E4 trade invariant | `tau I^2 = ((1 + omega)/omega)^2 (c^4/G)^3 / (8 pi)` at every omega with flare-out, floor `1/(8 pi)` on omega > 0 | An omega > 0 at which the product falls below the floor, or a ledger coefficient that disagrees | Exact rational check in the ledger script at the four ledger omegas; Lean statement in gororoba-math | six radii agree to six digits at omega = 3 [X]; the N3 coefficients at omega = -3/2, 1 and 3 agree by hand |
| E5 local control gain | A local stress feedback term removes the growing mode only above a gain of order the background stress | A stabilizing gain below 1e-3 of the background | Add a feedback stiffness to the slope closure of `scripts/cataldo_wormhole_stability.py` and scan the gain | none |
| E6 member mass budget | Positive-energy tension members raise the required negative energy by at least their own rest energy | A support geometry with net budget below the bare throat's | Thin-shell estimate at the throat with a dominant-energy-condition shell | none |
| E7 [U] values | Graphene areal mass and graphite interlayer spacing as quoted, and the 1.3e11 Pa graphene strength behind the `throat_at_tension_1.3e11_Pa` row of `budget.json`, which no table here uses | The page gives a different value | Open the primary sources through the documents route | none |

## 5. What a laboratory can build

The measured rung stays the plate force (Lamoreaux 1997 in the
[evidence ladder](casimir-wormhole-zpe-reconciliation.md#evidence-ladder-pe)). The ideal-plate law computes 13.0 Pa
at 100 nm [E]; that figure is a computed pressure and stays a separate class from the measured force.
A bench program of that kind measures E2 and E3 directly. It measures a force between bodies and no curvature, and
the 26-decade density gap to the 1e8 m throat stands at 100 nm.

## Replay

    python3 -I docs/evidence/cataldo-engineering-budget/engineering_budget.py | cmp - docs/evidence/cataldo-engineering-budget/budget.json
