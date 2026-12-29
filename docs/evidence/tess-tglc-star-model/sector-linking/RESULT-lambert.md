# The linker's Lambert solver against a second code: result

[Prediction](PREDICTIONS-lambert.md), [table](lambert.tsv), `sector_link_lambert.py` with adam-core 0.9.0 at its default
tolerance of 1e-10 and 35 steps.

The linker's solver holds: a numerical integration confirms it on every orbit and trial arc tested. On the 38 catalogued
bodies, at their Horizons distances, both codes give the same orbit, and the motions differ by at most 2.2e-9 arcsec a day,
where the search errs by 0.56. Inside the linker both join the same pairs of two samples. The codes differ by more than was
predicted on some orbits at the limits: over 27 days on 34 of 210 inside 1,000 au (3.7e-7 of the velocity at most) and on
the six beyond, and over 1,095 days on five beyond (2.2e-8). The integration was added after the first table was read.

| Id | Verdict |
|---|---|
| LB-1, the 38 bodies: velocities within 1e-8, motions within 1e-4 arcsec a day | holds, 2.1e-10 and 2.2e-9 |
| LB-2, the limit orbits: velocities within 1e-8 | refuted: 2.6 times the velocity over 27 days and 2.0e-8 over 1,095; 2.9e-9 over 1,470 |
| LB-3, both solvers link the same pairs, and no chi-square under 10 differs by over 0.001 | refuted as run, by a fault of the call; after its repair the same sample agrees, 1.1e-4 at most |
| LB-4, the same on a second sample, predicted after the repair | holds: 0 of 2,418 pairs differ, 7.9e-5 at most |

**The first run called ADAM Core wrongly.** Its [table](lambert-first.tsv) shows two of 422 pairs of sectors 19 and 20 that link
with the linker's solver alone. ADAM Core takes the sense of motion as an input, and the script always gave prograde. The
search of the linker also tries places whose short way round is retrograde, and there ADAM Core returned the long way about the
Sun, at far larger speeds. The script now gives each arc the sense of its short way. A reviewer found
this; the first reading had laid it to rounding in ADAM Core. That table also gives the largest difference over the velocity of
ADAM Core, 0.72, where this one takes the velocity of the linker, 2.6.

Each sample holds every 23rd same-body pair (1,266 and 1,263 of 29,070) and every 115th false pair (1,158 and 1,155 of
132,924).

## Which code is off in LB-2

The rows marked "added" were run after the first table was read. The limit orbits are known, so their velocity is too, and
their end points come from a numerical integration that neither code uses.

- The linker's velocity is within 2.1e-11 on the 210 orbits inside 1,000 au, where its search ends, and within 9.2e-10
  on the six beyond.
- ADAM Core's, as called here, is off by more than 1e-8 on 40 orbits over 27 days: 34 inside 1,000 au and the six beyond,
  which are one shape at six orientations, near 5,600 au. A tolerance of 1e-14 with 200 steps leaves 39, so the settings are not
  the cause. Over the long arcs it is within 1.8e-10 inside 1,000 au.
- At the orbits that the linker finds, both codes give an allowed orbit and the same chi-square within 5.8e-9 on the 1,266
  same-body pairs of the first sample.
- The search also tries unbound arcs. The integration from each velocity was compared with the second place on the 42 starts of
  the first screen for every 230th same-body pair, 43 a sector pair. The linker's step misses by at most 1.6e-12 of the arc,
  bound or not. ADAM Core's misses by more than 1e-6 on 35 of 1,499 unbound arcs between sectors 19 and 20, by 1.6 percent at
  most, and on none over years. The limits refuse such orbits.

## Limits

- Both codes get the same places, times and mass. The place of TESS (Horizons), the light time and the two-body model are
  not tested here; the comparison with the Horizons tracks in the tests covers them.
- Only the velocity at the first place comes from ADAM Core. The velocity at the second and the track across each sector
  come from the linker's own propagator in both cases.
- Of the false pairs 0 or 1 link in each set, too few to compare a chance rate.
- The limit orbits hold three perihelia, 15, 40 and 300 au, and none that passes near 1,000 au from inside. The search begins
  at 13.5 au from TESS.
- The numbers 0.56 arcsec a day (the [linking test](RESULT.md)) and 5,600 au (300 au times 1.899 over 0.101) are not in the
  table.
