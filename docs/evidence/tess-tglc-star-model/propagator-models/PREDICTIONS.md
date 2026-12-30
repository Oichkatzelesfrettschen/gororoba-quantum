# Predictions: which orbit propagators of the TESS record differ, and by how much

Recorded before any number below is computed. One earlier estimate fixes the scale: the Sun moves about the
barycenter of the solar system by about 0.005 au under Jupiter alone, which is 28 arcsec, or 1.4 TESS pixels, at 36 au.

## Question

The scripts of this record hold several hand-written two-body propagators and two physical models. One model puts the
Sun at rest in the heliocentric frame with the mass of the Sun (blind_s19_cross_data.py, blind_s19_ccd3_cross_score.py,
blind_s19_candidate_family.py). The other moves the body about the barycenter with the mass of the Sun and the giant
planets (blind_s19_ccd4_seasons.py). The cross-sector searches carry the first from sector 19 to sectors 59 and 73, about
1,095 and 1,470 days later. Their injections follow the same model, so no injection can show an error of it.

## Method

- Solver stage. Each two-body function is read from its source file by name and run on the same states and the same
  mass, against a 40-digit universal-variable solution in mpmath. States: distances 33, 36.3, 60, 110 and 200 au on the
  line of sight of the sector 19 field, tangential speed 0.9 of circular, radial fraction -0.5, 0 and 0.5 of the bound
  limit. Differences are divided by the distance and given in TESS pixels of 21 arcsec.
- Model stage. The reference integrates the Sun (with the mass of the inner planets) and the four giant planets from
  DE440s, and the body as a test particle, with REBOUND IAS15. Its control is the place of the Sun against DE440s at
  the epochs used. Each model starts from the exact state at BTJD 1828.636. "Raw" is the angle between the model and the
  reference seen from the Earth. "Absorbed" is what remains after the four parameters of the search family (distance,
  two tangential velocities, bound radial velocity; the direction at t0 fixed) are fitted to the reference in the three
  sectors together.
- Known body. 2018 PO175 is the catalogued object at the CCD 3 peak. Its light-time corrected direction from TESS at JPL
  Horizons replaces the reference, and the same family is fitted.
- Ephemeris stage. The heliocentric place of the Earth from the builtin ephemeris of astropy, which
  search-limits/known_bodies_by_limit.py uses, against DE440s from 2018 to 2027.

## Predictions

| Id | Prediction | Counts against it |
|---|---|---|
| P1 | Every solver agrees with the 40-digit solution to 0.001 px over 1,500 days | any solver above 0.001 px |
| P2 | At 36.3 au in sector 73 the heliocentric model is off by 0.5 to 3 px raw, and the barycentric model by at most a tenth of that | either range missed |
| P3 | The family absorbs the error: the largest joint residual over all orbits is at most 0.5 px | above 0.5 px; above 1 px the covering claim of the cross-sector family fails |
| P4 | The fitted distance moves by at most 1 percent | above 1 percent |
| P5 | The family follows 2018 PO175 to 0.5 px in the three sectors | above 0.5 px |
| P6 | The two ephemerides differ by less than 0.01 arcsec at 30 au | 0.01 arcsec or more |

The run changes no score of the search. A failed P3 or P5 is a reason to repeat the cross-sector reads with the
barycentric model; a pass leaves them as they are.
