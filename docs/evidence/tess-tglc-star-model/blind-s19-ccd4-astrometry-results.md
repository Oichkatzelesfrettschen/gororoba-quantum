# Results: the CCD 4 body in five more seasons, 2021 to 2025, and its orbit

Record: [the places of 2021 to 2025](PREDICTIONS-blind-s19-ccd4-astrometry.md), committed before any pixel was fetched, with one dated addition (G-7) before any map was made. Code: [blind_s19_ccd4_astrometry.py](blind_s19_ccd4_astrometry.py). The null cells and the injected bodies of all five seasons were committed with the home cells withheld; each home cell was then opened once.

One deviation: the null cells were first scored by mistake while the images were still arriving, with 43 of the 130 images of 2025. No home cell was opened in that run; it was stopped, and all cells were scored again on the full set before the commit.

The body stands in every season, within 2.3 arcsec of the place predicted from 2018 to 2021. One orbit fits eight seasons. Two of the seven registered tests fail as written.

## Registered readings

| Season | Images | S, home cell | Largest of 80 null cells | East, north of the track, with the larger of the two errors (arcsec) | r |
|---|---|---|---|---|---|
| 2021 | 133 | 9.93 | 3.72 | 0.01, -0.21 +- 0.14 | 22.11 +- 0.11 |
| 2022 | 227 | 15.71 | 4.79 | -0.34, -0.06 +- 0.10 | 22.11 +- 0.07 |
| 2023 | 160 | 15.06 | 3.72 | -0.74, -0.07 +- 0.10 | 21.96 +- 0.07 |
| 2024 | 124 | 12.83 | 4.99 | -1.10, 0.16 +- 0.11 | 22.05 +- 0.08 |
| 2025 | 130 | 10.21 | 4.12 | -2.22, 0.22 +- 0.14 | 22.21 +- 0.11 |

| Item | Measured | Verdict |
|---|---|---|
| G-1 (power) | 80 of 80 injected bodies in each season | holds |
| G-2 (the body) | home cell above every null cell in each season; by rank alone, 1 in 81 a season | holds |
| G-3 (place) | chi-square 1.99, 0.50, 0.92, 0.63, 0.89; sum 4.9 on 10 | holds |
| G-4 (brightness) | r 22.08 | holds |
| G-5 (orbit) | a = 39.391 au | holds, with little force: the fit's own error, 0.007 au, is near the half width of the range |
| G-6 (color and drift) | halves agree in all seasons, r and g in 2022 to 2024; the g peaks of 2021 and 2025 lie elsewhere | fails |
| G-7 (one body in both surveys) | chi-square 38.6 against the Pan-STARRS1 table, 102.6 against zero; the limit is 23.2 | fails |

- **G-6.** The record set no depth for a filter read alone. In 2021 and 2025 the g images are 29 and 36, their expected S is 3.4 and 4.1, and the g peak (3.37, 3.62) is under the largest g null cell (4.13, 3.86). In 2025 the g stack reads 3.62 at the r place too, equal to its peak to two decimals ([g_band.py](blind-s19-ccd4/astrometry/g_band.py)). The two seasons say nothing on color; the test as registered fails.
- **G-7.** The places lie between the two predictions, 0.25 to 0.94 arcsec east of the Pan-STARRS1 table. The table's errors, 0.02 to 0.20 arcsec, came from a grid over two of the six directions of the orbit and were too small. The surveys do hold one body: see the test on Pan-STARRS1 below.

## Control: a known body

2018 PO175 in 99 images of 2019-2020, read by the same code, lies 0.14 west and 0.12 arcsec north of its JPL orbit (S 13.25), about one standard error on each axis. Its r place is 0.05 west and 0.13 north, its g place 0.53 west and 0.01 north, its first half 0.02 west and its second half 0.46 west ([known_body.py](blind-s19-ccd4/astrometry/known_body.py), [output](blind-s19-ccd4/astrometry/known-body.txt)). JPL's orbit rests on the same survey, so this checks the code and the stack and leaves an error common to all ZTF images unseen.

## After the opening (exploratory)

- **Orbit.** The three older seasons, measured by the same code, and the five new ones fit one orbit with the pull of the giant planets: chi-square 6.4 on 10 degrees of freedom with a floor of 0.10 arcsec, chosen after the opening and added to each season on its own (the 400 retained orbits are drawn with seed 7615, value 12 of `docs/evidence/anu_qrng/draw-2026-12-26T190001Z.json`), a = 39.391 +- 0.007 au, e = 0.1078, i = 16.793 degrees, perihelion 35.146 +- 0.001 au. Leaving out one season moves a by at most 0.0094 au and predicts that season within 0.54 arcsec. A second fit that shares no code with the first, with [REBOUND](blind-s19-ccd4/astrometry/second_fit.py) for the motion, takes the same places to a = 39.39127 au and chi-square 6.4 ([output](blind-s19-ccd4/astrometry/second-fit-orbit.txt)). The r images alone give a = 39.396 +- 0.008 au ([output](blind-s19-ccd4/astrometry/fit-orbit-red.txt)), so the shift between the filters does not move the orbit beyond its error ([fit_orbit.py](blind-s19-ccd4/astrometry/fit_orbit.py), [output](blind-s19-ccd4/astrometry/fit-orbit.txt)). Each season enters as one place, which leaves the parallax within a season unused; that is why the error on a is wider than the 0.002 au of the three-season fit to all images.
- **What the error rests on.** Without the floor the second fit gives chi-square 11.9 and an error of 0.005 au on a; with 0.20 arcsec, 0.011 au. The center moves by less than 0.0002 au. The five new seasons alone give a = 39.402 +- 0.010 au, just outside the range of G-5, which held for all eight. An error common to all seasons is not in the floor.
- **One time for each season.** Both fits take a season's stack as one place at its mean time, and the second inherits this and the floor from the table. The place of a stack is the weighted mean over some 150 days. A reader puts the difference at 0.01 to 0.08 arcsec east, growing from 2021 to 2025, and its effect on a at -0.0006 au, a tenth of the error.
- **Pan-STARRS1, unseen by the fit.** On that orbit and with no free offset the images of 2010 to 2014 read S = 16.11; the peak, 18.74, stands 0.56 arcsec away, where the orbit's own error is 0.6 to 1.9 arcsec.
- **TESS.** No TESS pixel enters the fit, but TESS found the body, and the ZTF place of 2019 lies 12 days from the middle of its sector; this is a check of the geometry and no test at a distance in time, as Pan-STARRS1 is. On that orbit the TESS cube reads S = 7.70 at zero offset, the largest of 49 placements within 3 pixels, with a flux of 1.058e-6 against 1.147e-6 for the best 43.9 au track in the same cube ([tess_flux.py](blind-s19-ccd4/astrometry/tess_flux.py)).
- **Resonance.** All 200 orbits drawn from the fit keep the angle of Neptune's 3:2 resonance within an arc of 43 to 74 degrees for 10 million years; Pluto, which librates, keeps 168 degrees, and Quaoar fills the circle ([resonance.txt](blind-s19-ccd4/astrometry/resonance.txt), run by [resonance_of_sample.py](blind-s19-ccd4/seasons/resonance_of_sample.py) on [the drawn orbits](blind-s19-ccd4/astrometry/orbits-eight.tsv.gz)). The body is a plutino. The draws follow the fit's Gaussian errors, and longer times are not run.
- **Color shift.** Over the three seasons with a g detection and the control, the g place lies 0.23 +- 0.12 arcsec west of the r place ([g-band.txt](blind-s19-ccd4/astrometry/g-band.txt)). This is two standard errors and is reported as a hint: refraction by the air would do it, and the places above mix both filters.

## Limits

The errors of 2018 to 2020 come from bodies planted with the seed of the new seasons, those within 2 arcsec of their place; that table is not retained and the script makes it again. One code measured the places; a second is not run. The places are those of season stacks, each at a mean time, and no single night carries the body: [night by night](blind-s19-ccd4-nights-results.md) 2 of 571 reach S = 5, as a steady source would. Nothing has been sent to the Minor Planet Center.
