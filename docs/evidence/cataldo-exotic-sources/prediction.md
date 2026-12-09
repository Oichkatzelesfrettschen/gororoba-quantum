# Exotic-source bounds for Casimir-like wormholes: prediction record

Written 2026-12-09T23:02:16Z, before `scripts/cataldo_exotic_source_bounds.py` exists or runs. The script computes each quantity below
from CODATA constants and the sourced material values it cites; this record fixes the predicted outcome and what counts
against it. Throat radii: r0 = 1e8 m (Cataldo), 1e-15 m (femto), 1.0166 l_P (Garattini); omega = 3 unless named.

## P1. Helium-3 and helium-4 as the exotic source

- Inputs: liquid densities of 4He and 3He at saturated vapor pressure near 0 K, their cavitation (most negative)
  pressures, the thermodynamic (critical) Casimir amplitude of 4He films, the 4He sound speed.
- Prediction: every helium state satisfies the null energy condition, rho c^2 + p > 0, with p/(rho c^2) no more
  negative than -1e-12 in magnitude; the critical Casimir free-energy density of a 10 nm film is below 1e3 J/m^3; a
  phonon (sound-speed) Casimir energy is c_s/c below the electromagnetic one; the strongest helium term falls short of
  the 1.61e26 J/m^3 negative density at r0 = 1e8 m by at least 20 orders.
- Against: any helium term with negative rho c^2 + p, or a negative energy density within 10 orders of the requirement.

## P2. Species count against measured caps

- Inputs: N(r0) = Lambda(r0) = 90 r0^2/(omega pi^3 l_P^2); species cutoff length L* = sqrt(N) l_P; the collider reach
  of quantum-gravity (black-hole) searches; the shortest separation where Newtonian gravity is measured.
- Prediction: L*/r0 = 0.984 at every r0 (scale-free identity). A collider cutoff near 10 TeV caps N near 1e30 and the
  species-supported throat near 1e-20 m, excluding both 1e8 m (N = 3.7e85) and 1e-15 m (N = 3.7e39).
- Against: a cap that admits N = 3.7e39, or an L*/r0 that varies with r0.

## P3. Planck throat

- Prediction: the ratio of a signal quantum hbar c/r0 to the throat energy scale c^4 r0/G is (l_P/r0)^2 exactly, so
  about 0.97 at r0 = 1.0166 l_P (a resolving quantum carries the throat's own energy); the probe energy hbar c/r0 exceeds
  the LHC collision energy by about 1e15.
- Against: a ratio that differs from (l_P/r0)^2, or a probe gap below 1e10.

## P4. Femto throat

- Prediction: Lambda = 3.7e39; |rho(r0)| = 1.6e72 J/m^3, at least 1e36 times nuclear saturation density; the static
  Ford-Roman ratio 5.7e30 (r0^2 scaling from 5.70e76 at 1e8 m); signal-to-throat ratio 2.6e-40.
- Against: any of these off by more than a factor of 2 from the scaling laws.

## P5. Wave transmission through the omega = 1 (Ellis) throat

- Prediction: a massless scalar s-wave transmits with T proportional to (omega r0)^2 as omega r0 -> 0 (log-log slope
  2 +- 0.1) and T -> 1 for omega r0 >> 1; an electromagnetic l = 1 wave falls faster (slope near 4). A useful channel
  through a femto throat therefore needs wavelengths near 1e-15 m, quanta near 1 GeV.
- Against: a low-frequency slope outside 2 +- 0.1 for the scalar s-wave.

## Addendum, 2026-12-09T23:09:32Z: after the first run, before the second

The first run (grid from k r0 = 0.01) matched P1 to P4 and the scalar slope of P5 (2.004). The electromagnetic l = 1
slope read 6.002, not the "near 4" of P5; that deviation is kept as a finding: each of the two centrifugal barriers
contributes (k r0)^(2l+1), so T scales as (k r0)^(4l+2). Revised claim, tested on a fresh grid that adds
k r0 = 0.001 and 0.002:

- P5a. Matching the zero-energy solutions r and r arctan(l/r0) to e^(ikl) gives, for the massless scalar s-wave,
  T = 4 (k r0)^2/(4 (k r0)^2 + pi^2), so T/(4 (k r0)^2/pi^2) -> 1. Prediction: at k r0 = 0.001 the ratio lies within
  2e-4 of 1 (the first run read 1.0013 at k r0 = 0.01, an error that shrinks in proportion to k r0). Against: a ratio
  outside 1 +- 2e-4 at k r0 = 0.001.
- P5b. Electromagnetic l = 1 slope between k r0 = 0.001 and 0.002 equals 6 within 0.01. Against: a slope outside.
