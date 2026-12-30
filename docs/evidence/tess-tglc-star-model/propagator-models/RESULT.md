# Which orbit propagators of the TESS record differ, and by how much

The predictions are in [PREDICTIONS.md](PREDICTIONS.md), committed at 528463280 before the run. The script is
[propagator_models.py](propagator_models.py) and its record [propagator-models.json](propagator-models.json).

## Reading

The hand-written solvers agree; the two physical models do not. A heliocentric two-body orbit carried from sector 19 to
sector 73 misses a body at 36.3 au by 2.2 to 2.5 TESS pixels, because it holds the Sun at rest while the giant planets
move it. Motion about the barycenter with the mass of the Sun and planets misses by 0.002 pixel.

The cross-sector searches use the first model. Each trial orbit is one fixed state, and a body shows through a member
whose distance and velocity are shifted to imitate the motion of the Sun. The two narrow families do that for nearly all of their orbits: in an even
sample of each box the median miss is 0.02 to 0.03 pixel and none of 4,000 (CCD 4) and 1,809 (CCD 3) orbits is missed by 0.5 pixel. They fail in a thin layer:
an orbit that falls inward at the escape limit is missed by about half a pixel in the CCD 4 box and 0.3 in the CCD 3 box, and at the near, eastward edge of that limit by up to 2.78 pixels (CCD 4) and 2.31 (CCD 3). The injections of those searches follow the model of the trial orbits, so they show neither the miss nor the shift.

## Predictions

All six hold on the orbits that the record named. Those orbits all move east, which turns out to be the easy case for P3
and P4; the next section holds what they miss.

| Id | Predicted | Measured on the 15 eastward orbits |
|---|---|---|
| P1 | solvers within 0.001 px over 1,500 days | largest 7.7e-10 px, six functions |
| P2 | heliocentric 0.5 to 3 px raw at 36.3 au in sector 73, barycentric at most a tenth | 2.20 to 2.47 px; 0.0019 to 0.0024 px |
| P3 | absorbed to at most 0.5 px | largest 0.123 px (33 au, sector 19). As a statement on every orbit of the family it is false: see the headings and the box below |
| P4 | distance moves at most 1 percent | 0.19 to 0.48 percent outward |
| P5 | 2018 PO175 followed to 0.5 px | 0.106, 0.054 and 0.078 px in sectors 19, 59 and 73; distance +0.20 percent |
| P6 | ephemerides within 0.01 arcsec at 30 au | 0.0004 arcsec |

Largest separation in TESS pixels over the three radial speeds of each distance:

| Distance (au) | Raw heliocentric, S59 | Raw heliocentric, S73 | Raw barycentric, S73 | Absorbed, any sector |
|---|---|---|---|---|
| 33 | 1.34 | 2.70 | 0.0039 | 0.123 |
| 36.3 | 1.22 | 2.47 | 0.0024 | 0.118 |
| 60 | 0.76 | 1.51 | 0.0002 | 0.093 |
| 110 | 0.42 | 0.83 | 0.00001 | 0.069 |
| 200 | 0.23 | 0.46 | 0.0000004 | 0.051 |

## After the predictions (exploratory)

Outside readers attacked two versions of this page. Their points led to these rows, which have no prediction. A reader found
the heading and corner values first, and then that the CCD 3 corners lie outside the admission rule; the script here gives the same numbers from its own code.

**Heading.** Zero radial speed, 0.9 of circular speed, three sectors fitted, free parameters.

| Tangential velocity toward | Absorbed at 33 au (px) | Absorbed at 36.3 au (px) | Distance shift at 36.3 au (percent) |
|---|---|---|---|
| east | 0.120 | 0.115 | +0.21 |
| north | 0.532 | 0.485 | +0.31 |
| west | 0.097 | 0.092 | -0.15 |
| south | 0.529 | 0.482 | +0.28 |

North and south at 33 au pass the 0.5 pixel of P3. The sign and size of the distance shift depend on the heading. A likely
reason: the family bends a track along its own velocity alone. A reader derived the shift of the Sun without an orbit solver and found it to lie within
about 1 degree of due east from this field, with largest values of 1.171 pixels in sector 59 and 2.321 in sector 73 at 36.3 au; the n-body runs give 1.171 and 2.326.

**Box.** A true orbit at a point of the family's box, and the best member inside the box in sectors 59 and 73. Both families reach
0.999999 of the escape limit in radial velocity. An earlier version of this page put the true orbits at 0.99 of it and let the members go on to 1,
which hid the failure at the limit; two readers found it independently. A CCD 3 member also keeps the admission rule here: its sector 19 track stays within 1
pixel of the candidate's.

An even sample (Halton points, uniform in the four box coordinates; the distance runs evenly for CCD 4 and in its logarithm for CCD 3, as in each search) shows how common a miss is:

| Family | Orbits | Median miss (px) | Above 0.1 px | Above 0.25 px | Above 0.5 px | Largest (px) |
|---|---|---|---|---|---|---|
| CCD 4, 31.5 to 34.65 au | 4,000 | 0.029 | 2.9 percent | 0.7 percent | 0 | 0.48 |
| CCD 3 narrow, 34.65 to 38.115 au, admitted | 1,809 | 0.018 | 4.0 percent | 0.6 percent | 0 | 0.32 |

At the inward escape limit itself the whole face of the box is worse. A regular scan of the other three coordinates there gives:

| Family | Orbits on the face | Median miss (px) | Above 0.5 px | Above 1 px | Largest (px) |
|---|---|---|---|---|---|
| CCD 4 | 1,029 | 0.49 | 364 | 7 | 2.78 |
| CCD 3, admitted | 1,757 | 0.30 | 11 | 5 | 1.74 |

The orbits above 1 pixel all lie at the largest eastward offset and at the nearest distance (CCD 3: the nearest that the admission rule lets in), at any
northward offset. That edge from inside to the limit, with the radial velocity as a share of the limit (negative is inward):

| Radial share | CCD 4 at (-1, 1, -1): largest miss, rms (px) | CCD 3 at (-0.5567, 1, -1): largest miss, rms (px) |
|---|---|---|
| -0.9 | 0.18, 0.13 | 0.21, 0.17 |
| -0.98 | 0.18, 0.13 | 1.07, 0.75 |
| -0.99 | 0.68, 0.41 | 1.69, 1.26 |
| -0.995 | 1.73, 1.26 | - |
| -1 | 2.78, 2.12 | 2.31, 1.78 |

The CCD 3 point sits on the boundary of the admission rule, between the steps of the scan, which is why its miss is the larger one.

The likely mechanism is one of room (inference). The family imitates the motion of the Sun by a shift of its four parameters. An orbit that sits on three limits at once,
the nearest distance, the largest eastward offset and the inward escape speed, has no room for that shift, and the raw miss of 2 to 3 pixels returns.

For a Gaussian image of width 0.8 pixel, the kernel of the search, the mean signal kept over either sample is above 99.9 percent, and at the worst
CCD 4 corner 17 percent (inference: exp(-d^2 / 4 s^2) at the rms miss).

**Sectors, observer, direction, light.** At 36.3 au eastward, TESS in place of the Earth changes the absorbed residual by
0.0002 pixel, and a fitted direction at t0 leaves the shift at +0.21 percent. A fit to sector 19 and one later sector leaves
0.003 pixel and a shift of -0.04 to -0.05 percent. Light time moves the body by 0.144 pixel in every sector, the same to
0.0003 pixel, so a start pixel read from the images takes it up.

## Consequences

- The narrow cross-sector searches keep their coverage except for orbits that fall inward near the escape limit at the near, eastward edge of the
  box: beyond about 0.98 of the limit for CCD 4, and somewhere between 0.9 and 0.98 for CCD 3. There the motion of the Sun can cost most of the signal, and those searches say nothing of a body on such an orbit. The sample puts the share of
  the box with a miss above 0.5 pixel below about 0.1 percent (CCD 4) and 0.2 percent (CCD 3), if an even sample is read as a random one. The
  distance from a true orbit to its nearest member is the larger effect elsewhere: up to 2.49 pixels, median 0.92, for CCD 4
  ([results](../blind-s19-candidate-cross-sector-results.md)), and at most 0.542 pixel over 3,000 test orbits for CCD 3 narrow
  ([results](../blind-s19-ccd3-cross-sector-results.md)).
- A new cross-sector family uses the barycentric model, which removes the miss at no cost in parameters.
- A forced read that carries one fixed heliocentric state across sectors uses the barycentric model or an n-body path. The
  known-body gate already records 86 arcsec for such a path over 6.5 years.
- A distance from a heliocentric fit over three epochs carries a shift of -0.15 to +0.31 percent at 33 to 36.3 au, outside its
  statistical interval.
- The duplicated solvers cost maintenance and give no wrong number here.

## Limits

- No lattice member was compared with an n-body track; the box rows use the best continuous member. The distance to the nearest lattice member adds to the
  miss, so the signal lost to both together is larger than either figure and was not computed.
- The box rows place both families on one line of sight (RA 79.8, Dec 31.8), not on the two candidate pixels, and minimize the
  squared miss from four starts, so a smaller largest miss may exist.
- The wide CCD 3 family (15 to 300 au, 3 steps, unbound orbits admitted) was not tested.
- 2018 PO175 was 39.4 au away, outside both narrow families. Its row tests the form of the model on a real body and says
  nothing of what those families cover. It has 50 to 54 epochs a sector; the synthetic orbits have 27.
- The solvers run on one mass and without the time scale and observer code around them. The hyperbolic branch of
  known_bodies_by_limit.py and the torch solver of blind_s19_ccd3_cross_score.py were not run.
- The integrated Sun departs from DE440s by at most 7.5e-5 au, or 0.02 pixel at 36 au, because the mass of the inner planets
  sits on it.
- At 200 au with the radial fraction -0.5 the free fit is unbound. The record holds the best bound fit there, 0.046 pixel, as the prediction asks.
- The solver agreement holds for the 15 states tested. A reader found 1.5e-8 pixel at 33 au and 0.99 of the inward limit, 6e-6 pixel for the fixed-step
  integrator at 15 au and 0.95, and refusals outside the range each function was written for.

## Name collision found on the way

gororoba_quantum/rebound.py has the import name of the REBOUND package. A script that puts gororoba_quantum on the path
and then runs `import rebound` receives the helper, without an error until its first use. Retained case files bind the
helper by digest, so it keeps its name, and `integrator` here imports the package past it, also when the helper is already loaded.

## Replay

DE440s is the JPL kernel with the sha256 in the record. [horizons/](horizons/) holds the eight answers of JPL Horizons, so a
replay with the same kernel and the source files whose digests the record names gives the same bytes. An empty directory fetches them again, with other digests, since each
answer carries the time of its query.

```sh
D=docs/evidence/tess-tglc-star-model/propagator-models
"$PYTHON" "$D/propagator_models.py" --self-test
"$PYTHON" "$D/propagator_models.py" run --kernel DE440S --horizons "$D/horizons" --out FILE
```

Measured with rebound 4.6.0, astropy 8.0.3, jplephem 2.24 and numpy 2.5.4 on CPython 3.14.7.
