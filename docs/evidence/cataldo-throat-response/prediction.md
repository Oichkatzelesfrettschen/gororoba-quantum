# Throat-response probes: prediction

Recorded before any run of the probe script for items E5 and E6 of
[the engineering note](../../notes/topics/casimir-wormhole-engineering-materials.md). Units: G = c = 1, r0 = 1, omega = 3.
The Cataldo metric is `ds^2 = -e^{2 nu} dt^2 + dr^2 / (1 - b/r) + r^2 dOmega^2` with `e^{nu} = 3r / (3r + 1)` and
`b(r) = 2/3 + 1/(3r)`, so `8 pi rho = -1 / (3 r^4)`, `p_r = 3 rho` and the ADM mass is 1/3.

## E5: radial stiffness on the slope closure

Law: the slope closure of `scripts/cataldo_wormhole_stability.py` (`Dp_r = 3 Drho`, `Dp_t = beta_t Drho` with the background
slope) plus the radial stiffness `C / r^5` in the displacement, the closure `stiffslope:C`; at C = 0 it is the slope
closure, whose even mode has `s^2 = 2.219692` (growth time 0.6712). Solver: the retained two-sided shooting, robin and
dirichlet outer conditions, two outer radii, two throat starts.

| Id | Claim | Predicted | Counts against |
|---|---|---|---|
| S1 | The real growing root at C = 0 continues in C and reaches s^2 = 0 at one neutral C* | C* between 3.0 and 6.0, above the isotropic 3.277 because the slope mode starts faster | C* outside [3.0, 6.0]; no crossing in [0, 10]; a crossing below 1e-3 |
| S2 | Below C* the real root keeps Re(s) > 0 | every tracked C in [0, C*) has its real root above 0 | a tracked C below C* with no root in Re(s) > 0 |
| S3 | Above C* a growing oscillating pair (non-real s^2) remains at every tested C up to 10 | at C in {C* + 0.5, 5, 6, 8, 10} (those above C*), one root with Im(s^2) != 0 in the searched box `-4 <= Re(s^2) <= 1`, `0 < Im(s^2) <= 2` | a tested C with winding count 0 over that box and no positive real root |
| S4 | The pair at C = 10 grows slower than the C = 0 mode | e-folding time 1/Re(s) between 5 and 50 r0/c | outside that range |

Each root must hold across both outer conditions and both radii to 1e-4 relative, and each winding count must be
unchanged under doubled sampling, before it counts.

## E6: matched shells

Measures, each two-sided, in coordinate volume `dV = 4 pi r^2 dr` with a shell at radius a counted as
`4 pi a^2` times its surface density (Visser, Kar and Dadhich 2003 use this volume for the radial one):
`M_r = int (rho + p_r) dV`, `M_t = int (rho + p_t) dV` and `M_E = int rho dV`. Shell density sigma and surface
pressure P follow from the Lanczos equations, computed from the extrinsic curvature of each side. Bare throat:
`M_r = -4/3` and `M_E = -1/3` by hand; `M_t` is computed, not predicted.

Family A (cut and paste): two copies of the Cataldo region r >= a joined by one shell at a > 1.
Family B (Schwarzschild exterior): the Cataldo region 1 <= r <= a on each side, matched at r = a to a Schwarzschild
exterior of mass M, one shell per side.

| Id | Claim | Predicted (hand derivation, exact algebra) | Counts against |
|---|---|---|---|
| T1 | Family A: `M_r(a) = -2 sqrt((3a + 1)(a - 1)/3) - 4/(3a)` | equality at every tested a, and `abs(M_r) > 4/3` for every a > 1 | a tested a with `abs(M_r) <= 4/3` or another closed form |
| T2 | Family A: `M_E(a) = -2 sqrt((3a + 1)(a - 1)/3) - 1/(3a)` | `abs(M_E) > 1/3` for every a > 1 | a tested a with `abs(M_E) <= 1/3` |
| T3 | Family B with `2M = b(a)` has sigma = 0 | sigma = 0 exactly | sigma != 0 |
| T4 | Family B with `2M = b(a)` has surface pressure `P = 1 / (16 pi a^3 sqrt(1 - b(a)/a))` > 0 | equality, so the shell meets `sigma + P >= 0` | another value or a negative P |
| T5 | Family B with `2M = b(a)` has `M_r = -(4/3)(1 - 1/a)` and `M_E = -(1/3)(1 - 1/a)` | both smaller in magnitude than the bare throat's for every a > 1, so the falsifier of E6, a matched geometry with a smaller budget in the same measure, is met in M_r and M_E | either magnitude at least the bare value |
| T6 | Family B in `M_t` | not predicted; the record states it beside the bare value | none |

T5 is the mechanism of Visser, Kar and Dadhich (2003): a Schwarzschild exterior removes the tail of negative energy
beyond a, and the shell that joins it needs no surface energy. It says nothing about matter that supplies the
interior or the shell pressure.
