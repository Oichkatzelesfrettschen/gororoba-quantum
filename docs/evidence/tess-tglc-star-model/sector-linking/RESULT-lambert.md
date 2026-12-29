# The linker's Lambert solver against a second code: result

[Prediction](PREDICTIONS-lambert.md), [table](lambert.tsv), `sector_link_lambert.py` with adam-core 0.9.0.

The linker's solver holds. On the 38 catalogued bodies, at their Horizons distances, both codes give the same orbit, and
the motions differ by at most 2.2e-9 arcsec a day, where the search errs by 0.56. Inside the linker both join the same
pairs of a sample: every 23rd same-body pair (1,266 of 29,070) and every 115th false pair (1,158 of 132,924). On 27-day arcs far from the Sun the codes differ by more than was predicted, and an integration of the known orbits,
added after the first table, sides with the linker.

| Id | Verdict |
|---|---|
| LB-1, the 38 bodies: velocities within 1e-8, motions within 1e-4 arcsec a day | holds, 2.1e-10 and 2.2e-9 |
| LB-2, the limit orbits: velocities within 1e-8 | refuted: 2.6 times the velocity over 27 days and 2.0e-8 over 1,095; 2.9e-9 over 1,470 |
| LB-3, both solvers link the same pairs, and no chi-square under 10 differs by over 0.001 | holds on the sample once the call of ADAM Core is right: the same links in all six sets, and 1.1e-4 at most; the first run failed it |

**The first run called ADAM Core wrongly.** Its [table](lambert-first.tsv) shows two of 422 pairs of sectors 19 and 20 that link
with the linker's solver alone. ADAM Core takes the sense of motion as an input, and the script always gave prograde. The
search of the linker also tries places whose short way round is retrograde, and there ADAM Core returned the long way about the
Sun, at far larger speeds. The script now gives each arc the sense of its short way. A reviewer found
this; the first reading had laid it to rounding in ADAM Core. That table also gives the largest difference over the velocity of
ADAM Core, 0.72, where this one takes the velocity of the linker, 2.6.

## Which code is off in LB-2

The rows marked "added" were run after the first table was read. The limit orbits are known, so their velocity is too, and
their end points come from a numerical integration that neither code uses.

- The linker's velocity is within 2.1e-11 on the 210 orbits inside 1,000 au, where its search ends, and within 9.2e-10
  on the six beyond.
- ADAM Core's is off by more than 1e-8 on 40 orbits over 27 days: 34 inside 1,000 au, by 3.7e-7 at most, and the six
  beyond, by up to 2.6 times the velocity. Those six are one shape at six orientations, near 5,600 au. Over the long arcs it
  is within 1.8e-10 inside 1,000 au.
- At the orbits that the linker finds, both codes give an allowed orbit and the same chi-square within 5.8e-9 on the 1,266
  sampled same-body pairs.
- The search also tries unbound arcs. On 1,499 of those that it starts from between sectors 19 and 20, the linker's step
  ends within 2.3e-14 of the arc's length from the second place, and ADAM Core's misses by more than 1e-6 on 35, by 1.6
  percent at most. Over years neither misses. The limits refuse such orbits, and the links of the sample agree in spite
  of them.

## Limits

- Both codes get the same places, times and mass. The place of TESS (Horizons), the light time and the two-body model are
  not tested here; the comparison with the Horizons tracks in the tests covers them.
- Only the velocity at the first place comes from ADAM Core. The velocity at the second and the track across each sector
  come from the linker's own propagator in both cases.
- The false pairs are a sample of 386 of 44,308 for each sector pair, with 0, 1 and 1 links, too few to compare a chance
  rate.
- The limit orbits hold three perihelia, 15, 40 and 300 au, and none that passes near 1,000 au from inside. The search begins
  at 13.5 au from TESS.
- The numbers 0.56 arcsec a day (the [linking test](RESULT.md)) and 5,600 au (300 au times 1.899 over 0.101) are not in the
  table.
