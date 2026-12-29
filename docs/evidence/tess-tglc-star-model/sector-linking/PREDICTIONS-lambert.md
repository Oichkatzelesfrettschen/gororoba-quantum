# The linker's Lambert solver against a second code: prediction

Recorded 2026-12-29, before the two solvers met on any input here.

The linker solves Lambert's problem by correcting a straight line with a two-body propagator, twelve times. ADAM Core
0.9.0 solves it by Izzo's method, in Rust. They share no code and no method. `sector_link_lambert.py` compares them:

- on the 38 catalogued bodies at their Horizons distances, between sector 19 and each of sectors 20, 59 and 73;
- on 216 orbits at and near the limits of the linker (perihelion 15.001 to 300 au, eccentricity 0 to 0.899, inclination
  0 to 59.99 degrees, four places on the orbit), over 27, 1,095 and 1,470 days;
- inside the linker, every 23rd same-body pair and every 115th displaced false pair, linked once with each solver.

Known before: `lambert` agrees with a numerical integration to 3e-11 of the velocity on other orbits; an earlier record
uses ADAM Core 0.8.0 on two bodies over an arc of one sector ([orbit check](../inference-calibration/RESULT.md)).

| Id | Statement | Refuted by |
|---|---|---|
| LB-1 | On the 38 bodies the velocities differ by at most 1e-8 of their size and the motions by at most 1e-4 arcsec a day | a larger difference in any sector pair |
| LB-2 | On the limit orbits that the linker allows, the velocities differ by at most 1e-8 of their size | a larger difference on any arc |
| LB-3 | Both solvers link the same pairs, and no chi-square under 10 differs by more than 0.001 | one pair that links with one alone, or a larger difference |

A difference in the motion of a body above the error of the search, 0.56 arcsec a day, would show the linker wrong. Both
solvers receive the same places, so the test says nothing about TESS's position, the light time or the two-body model.

## Second sample

Recorded 2026-12-29T11:20Z, after the first table was read and before any pair below was linked with ADAM Core.

LB-3 failed in the first run because the script gave ADAM Core the wrong sense of motion on retrograde arcs, and it was
repaired with that result in view. The repaired call is therefore tested on other pairs: every 23rd same-body pair from the
12th on and every 115th displaced false pair from the 58th on, in the three sector pairs.

| Id | Statement | Refuted by |
|---|---|---|
| LB-4 | Both solvers link the same pairs of the second sample, and no chi-square under 10 differs by more than 0.001 | one pair that links with one alone, or a larger difference |
