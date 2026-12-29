# The linker's Lambert solver against a second code: result

[Prediction](PREDICTIONS-lambert.md), [table](lambert.tsv), `sector_link_lambert.py` with adam-core 0.9.0.

The linker's solver holds. On the 38 catalogued bodies both codes give the same orbit, and the motions differ by at most
2.2e-9 arcsec a day, where the search errs by 0.56. The two codes part on 27-day arcs, and there an integration of the
known orbits sides with the linker.

| Id | Verdict |
|---|---|
| LB-1, the 38 bodies: velocities within 1e-8, motions within 1e-4 arcsec a day | holds, 2.1e-10 and 2.2e-9 |
| LB-2, the limit orbits: velocities within 1e-8 | refuted: 0.72 of the velocity over 27 days and 2.0e-8 over 1,095; 2.9e-9 over 1,470 |
| LB-3, both solvers link the same pairs | refuted: over 27 days the linker joins 410 of 422 same-body pairs with its own solver and 408 with ADAM Core's; the other five sets agree |

## Which code is off

The rows marked "added" were run after the first table was read.

- The 216 limit orbits are known, so their velocity is too. With end points from a numerical integration that neither
  code uses, the linker's velocity is within 9.2e-10 of it on every arc. ADAM Core's is within 2.2e-8 over the long arcs.
  Over 27 days it is wrong by more than 1e-6 on six orbits. These are one shape at six orientations: 300 au at
  perihelion, eccentricity 0.899, seen at aphelion near 5,600 au, where the body turns by 0.00002 degrees about the Sun in
  27 days. The search of the linker ends at 1,000 au.
- At the orbits that the linker finds with its own solver, both codes give the same chi-square, within 5.8e-9 on all
  1,266 pairs. That includes the two pairs that ADAM Core loses, so their links are real by both codes. hypothesis: the
  larger rounding of ADAM Core on short arcs misleads the search, which takes differences over small steps.

## Limits

- Both codes get the same places, times and mass. The place of TESS (Horizons), the light time and the two-body model are
  not tested here; the comparison with the Horizons tracks in the tests covers them.
- Only the Lambert solver of ADAM Core is used, not its orbit determination or its covariances.
