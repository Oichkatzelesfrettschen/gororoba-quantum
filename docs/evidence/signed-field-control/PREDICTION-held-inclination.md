# Prediction: the 40 disks with the inclination held

Written before any fit with a held or drawn inclination. The free fits are known: stars and gas agree within 30 degrees
on 32 of 40 galaxies; 15 galaxies have a fit that ends at a bound, and 10 of those agree against 22 of the other 25.
Most of the 15 end at an inclination of 85 degrees or a speed of 1000 km/s, where the axis ratio gives 35 to 58 degrees.

Mechanism. In a tilted-disk field the inclination trades against the speed, and the position angle turns the pattern.
The two act on different symmetries of the field, so a wrong inclination should cost fit quality and leave the angle.
The bound is then a sign of a weak or irregular field, and holding the inclination should repair few angles.

| Item | Prediction | Counts against it |
| --- | --- | --- |
| K, all 40, held | 31 to 35 agree | 30 or fewer, or 36 or more |
| L, the 15, held | 10 to 12 agree | 9 or fewer, or 13 or more |
| M, bounds, held | at most 8 galaxies still end at a bound | 9 or more |
| N, drawn against held | the count of all 40 differs by at most 1 | 2 or more |
| O, thick against held | the count of all 40 differs by at most 1 | 2 or more |
| P, 40 synthetic disks held 10 degrees off | median angle error below 1 degree | 1 degree or more, which would refute the mechanism |
| Q, stars of one galaxy with gas of another | 10 to 25 percent within 30 degrees, near the 1 in 6 of chance | above 25 percent, which would make agreement a weak test |

A held fit cannot have a lower cost than the free fit of the same map. Where it does, the free fit stopped in a local
minimum; the script counts those.

Assumed, not measured: an axis ratio gives the inclination to about 10 degrees, and the intrinsic ratio is 0.2 in `thick`.

## Addendum: extreme pixels, before the robust fits of all 40

The held fits are read, and a reviewer tried a robust fit on the nine galaxies that disagree with a held inclination:
four of them came within 30 degrees. Those nine are known, so the count below is mostly exploratory; the other 31 are new to it.

Two arms: errors with 10 km/s added in quadrature, and a loss that grows with the size and not the square of a misfit
past 2 errors, with the inclination free (`robust`) and held (`robust-held`).

| Item | Prediction | Counts against it |
| --- | --- | --- |
| R, all 40, robust and held | at least 34 agree | 33 or fewer |
| S, the 31 that agree under `held` | at least 30 still agree | 29 or fewer, which would mean the loss trades galaxies and repairs none |

The same review found that the solver flags a bound only within 1e-10 of it, while its fits stop up to 1e-5 of the range
short. Item M counts a galaxy at a bound within 1e-5 of the range from here on, for the free fits too.

## Second addendum: a correction, and the floor apart from the loss

Correction. The solver's flag takes the fit's own tolerance, 1e-6 times the size of the bound or 1, and not 1e-10. The
threshold of 1e-5 of the range was chosen after the held fits were read, so item M under it is a recount. In item S, 29 or
fewer means that the damped fit loses galaxies as well as gaining them.

Two further arms split the damped fit with the inclination held: the 10 km/s alone, and the loss alone. Both parts were seen
only together, so this is exploratory. Expected: the loss alone agrees on at least 32 of 40, and the 10 km/s alone on fewer
than the loss, since extreme velocities and not small errors would then turn the angles. The reverse order counts against
extreme velocities as the cause.
