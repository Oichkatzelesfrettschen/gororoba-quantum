# Which orbit propagators of the TESS record differ, and by how much

The predictions are in [PREDICTIONS.md](PREDICTIONS.md), committed at 528463280 before the run. The script is
[propagator_models.py](propagator_models.py) and its record [propagator-models.json](propagator-models.json). All six
predictions hold.

## Reading

The hand-written solvers agree; the two physical models do not. A heliocentric two-body orbit carried from sector 19 to
sector 73 misses a body at 36.3 au by 2.2 to 2.5 TESS pixels, because it holds the Sun at rest while the giant planets
move it. Motion about the barycenter with the mass of the Sun and planets misses by 0.002 pixel.

The cross-sector search uses the first model and still covers the body. Its four free parameters absorb the motion of
the Sun: at most 0.12 pixel remains at any epoch. The price is a fitted distance that is too large by 0.19 to 0.21
percent at 33 to 36.3 au and by 0.48 percent at 200 au. The injections of that search follow the same model as its
trial orbits, so they measure neither the missed motion nor the distance error.

## Results

| Id | Predicted | Measured | Verdict |
|---|---|---|---|
| P1 | solvers within 0.001 px over 1,500 days | largest 7.7e-10 px, six functions | holds |
| P2 | heliocentric 0.5 to 3 px raw at 36.3 au in sector 73, barycentric at most a tenth | 2.20 to 2.47 px; 0.0019 to 0.0024 px | holds |
| P3 | absorbed to at most 0.5 px | largest 0.123 px (33 au, sector 19) | holds |
| P4 | distance moves at most 1 percent | 0.19 to 0.48 percent, always outward | holds |
| P5 | 2018 PO175 followed to 0.5 px | 0.106, 0.054 and 0.078 px in sectors 19, 59 and 73; distance +0.20 percent | holds |
| P6 | ephemerides within 0.01 arcsec at 30 au | 0.0004 arcsec | holds |

Largest separation in TESS pixels over the three radial speeds of each distance:

| Distance (au) | Raw heliocentric, S59 | Raw heliocentric, S73 | Raw barycentric, S73 | Absorbed, any sector |
|---|---|---|---|---|
| 33 | 1.34 | 2.70 | 0.0039 | 0.123 |
| 36.3 | 1.22 | 2.47 | 0.0024 | 0.118 |
| 60 | 0.76 | 1.51 | 0.0002 | 0.093 |
| 110 | 0.42 | 0.83 | 0.00001 | 0.069 |
| 200 | 0.23 | 0.46 | 0.0000004 | 0.051 |

## Consequences

- The cross-sector null results keep their covering claim on this count. The lattice steps by 0.7 pixel and the frame adds
  at most 0.12.
- A forced read that carries one fixed heliocentric state across sectors, with no fit, uses the barycentric model or an
  n-body path. The known-body gate already records 86 arcsec for such a path over 6.5 years.
- A distance quoted from a heliocentric family fit over these sectors carries the bias above. It is a systematic error of
  the model, outside the statistical interval.
- The duplicated solvers are a maintenance cost and no source of a wrong number here. A new script takes the barycentric
  function in place of another copy.

## Limits

- The Earth stands in for TESS in the synthetic orbits, in reference and model alike; the 2018 PO175 row uses the
  spacecraft at Horizons. Light time enters that row alone.
- The fit weighs 27 epochs a sector equally and holds the direction at t0. A search peak has an error of its own there.
- The integrated Sun departs from DE440s by at most 7.5e-5 au, or 0.02 pixel at 36 au. The mass of the inner planets
  sits on the Sun in the integration, and their pull on its velocity (about 5e-8 au a day) gives that size over 1,480
  days (an estimate).
- At 200 au with the radial fraction -0.5 the best fit is unbound, so a bound cut would drop it. That distance lies
  outside the range of the cross-sector families.
- The torch copy of the universal-variable solver in blind_s19_ccd3_cross_score.py was not run: it is a method on a card
  class. It uses the series of cross_data.kepler with one more iteration.
- The sector limits are rounded to a tenth of a day.

## Name collision found on the way

gororoba_quantum/rebound.py has the import name of the REBOUND package. A script that puts gororoba_quantum on the path
and then runs `import rebound` receives the helper, without an error until its first use. Retained case files bind the
helper by digest, so it keeps its name, and `integrator` here imports the package past it.

## Replay

DE440s is the JPL kernel with the sha256 in the record. DIR caches six Horizons answers and two at t0, whose digests the
record holds; Horizons writes the time of the query into each answer, so a fresh fetch changes the digests.

```sh
D=docs/evidence/tess-tglc-star-model/propagator-models
"$PYTHON" "$D/propagator_models.py" --self-test
"$PYTHON" "$D/propagator_models.py" run --kernel DE440S --horizons DIR --out FILE
```

Measured with rebound 4.6.0, astropy 8.0.3, jplephem and numpy 2.5.4 on CPython 3.14.7.
