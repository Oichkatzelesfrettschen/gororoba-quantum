# Signed field control

This directory fits a rotating disk's line-of-sight velocity field and tests that the sign of the velocity and the position angle come out right under projection, beam smearing, masking and correlated noise. It does two things: a synthetic set of 100 disks with known truth, under three mutations (velocity flipped, columns mirrored, both), and a read-only check of 40 MaNGA DR17 galaxies, comparing the stellar and the H-alpha gas field of each.

Convention: velocity is positive away from the observer; the position angle runs from north through east to the receding side; the sky offsets come from the header WCS (CDELT1 negative, so columns increase to the west).

The inference steps carry over to moving objects in images: the sign and angle controls, the mutation tests, and the check of whether the fit's own errors cover the truth. The physics does not: a rotation curve in a galaxy says nothing about the orbit of a trans-Neptunian object.

## Files

- `signed_field.py`: the model, the fit, the synthetic run (`--n`, `--out`) and the real run (`--real`, `--out`, with `MANGA_MAPS_ROOT` naming the held MaNGA directory).
- `PREDICTION.md`: the prediction and its addendum, committed before the decisive runs.
- `noise_area.py`, `fresh_disks.json`: the widened errors, and the 100 fresh disks that tested them.
- `synthetic_record.json`, `real_record.json`: the retained records.
- `held_inclination.py`, `PREDICTION-held-inclination.md`, `held_record.json`: the same galaxies with the inclination held.
- `kinematic_axis.py`, `PREDICTION-disagreeing-disks.md`, `axis-calibration.json`, `disagreeing-disks.json`: the axis without a disk model, and the five galaxies that agree under no fit.
- `line_cut.py`, `PREDICTION-line-cut.md`, `line-cut-open.json`, `line-cut-short.json`: the gas verdict when any strong line carries the detection, and the depth it needs.
- `side_spectra.py`, `PREDICTION-side-spectra.md`, `side-spectra-{halpha,oiii}-{controls,short}.json`, `side-spectra-systemic.json`, `side-spectra-channels.json`, `cubes-sha256.txt`: the gas axis from summed spectra of the public cubes.
- `line_ratios.py`, `PREDICTION-line-ratios.md`, `line-ratios-open.json`, `line-ratios-five.json`: the gas velocity spread and line ratios.
- `archive_search.py`, `archive-search.json`: the search for deeper cubes of three galaxies, with a control per archive.
- `real_galaxies.json`: the fixed list of 40 galaxies, committed before the real run.
- `tests/gororoba_quantum/test_signed_field.py`: convention and noiseless-fit checks.

## Seeds

Disk k takes the uint16 value at index k of the ANU QRNG draw `docs/evidence/anu_qrng/draw-2026-12-27T230831Z.json`. The code holds no seed literal.

## Results (measured)

Synthetic, 100 disks (`synthetic_record.json`):

- A: receding side correct on 100 of 100; median absolute position-angle error 0.27 degrees. Passes (at least 99 and at most 5 degrees).
- B: velocity flip gives PA + 180 on 100 of 100; mirrored columns give minus PA on 100 of 100; both give 180 minus PA on 100 of 100. The brief's wording "unchanged" for the combined case holds on 5 of 100; the derivation in `PREDICTION.md` gives 180 minus PA, which the data follow.
- C: one-sigma interval covers the truth on 4 of 100 (the band was 55 to 80). Fails. The fit's errors are too small by a factor of about 13.5 (68th percentile of |z|; 13.7 in the first run). The covariance uses white-noise pixels; the correlated noise is not in it.

Errors widened by the noise area (`noise_area.py`): each error is multiplied by sqrt(k 4 pi s^2 + 1 - k), with s the beam's
Gaussian width in pixels and k the share of pixels kept.

| Disks, within one error / within two | As first run | With fixed slope steps |
| --- | --- | --- |
| first 100, as fitted | 4 / 6 | 4 / 6 |
| first 100, widened | 71 / 96 | 71 / 99 |
| 100 fresh, as fitted | 6 / 10 | 7 / 10 |
| 100 fresh, widened (58 to 80 / at least 90 predicted) | 71 / 97 | 72 / 98 |
| worst widened miss, errors | 6.8 | 2.6 |

The first run is the test of the prediction; commit `c7425176c` holds its records. The solver's own steps of about 1e-8 met
FFT rounding where the smoothed brightness is near 1e-12, and the stated error collapsed to between 0.2 and 0.6 of its
value on disks 1, 87, 93, 100 and 199. The fit now takes slopes with fixed steps, and the retained records are of that
rerun, whose bands were also written first. The failure is the pixel count. The factor
is exact where the model changes slowly over the beam. With the full noise covariance, ten disks need 81 to 97 percent of
it (a check outside the retained scripts; a second reader found 80 to 99 percent on twelve), least at the widest beams, so the widened error is somewhat too large there. The derivation also assumes that the masked
pixels are scattered; a mask in one block needs the factor without k. Another estimator needs its own factor; a measured noise spread is the safe choice.

Real, 40 MaNGA galaxies (`real_record.json`, SPX-MILESHC-MASTARSSP files, held read-only):

- D: stellar and gas position angles agree within 30 degrees on 32 of 40 galaxies; median difference 8.2 degrees. Passes the recorded threshold of 30 of 40.

## The inclination held (measured)

`held_inclination.py` fits the same 40 galaxies with the inclination of the axis ratio (`held_record.json`), against
[PREDICTION-held-inclination.md](PREDICTION-held-inclination.md). Its items were committed before the fits they judge; the
damped arms were committed before their fits, after the first three arms were read. The bound count was fixed after the held
fits were read, so item M is a recount.

| Fit | Agree within 30 degrees, all 40 | The 15 whose free fit the solver flags at a bound | The other 25 | Median difference, degrees | Galaxies at a bound |
| --- | --- | --- | --- | --- | --- |
| free (`real_record.json`) | 32 | 10 | 22 | 8.2 | 16 |
| held at acos(b/a) | 31 | 9 | 22 | 4.9 | 13 |
| held, disk of intrinsic ratio 0.2 | 31 | 9 | 22 | 4.9 | 11 |
| drawn toward acos(b/a), 10 degrees wide | 32 | 10 | 22 | 6.5 | 17 |
| free, extreme pixels damped | 33 | 11 | 22 | 5.0 | 13 |
| held, extreme pixels damped | 33 | 11 | 22 | 4.1 | 6 |
| held, 10 km/s added to each error alone | 31 | 9 | 22 | 5.4 | 11 |
| held, damping loss alone | 32 | 10 | 22 | 3.9 | 8 |

A galaxy is at a bound when a fitted value lies within 1e-5 of its range from the wall. The solver's own flag takes 1e-6 times
the size of the bound or 1, and misses fits that stop just short; it gives 15 free and 7 held. The held count is 13 at every
threshold from 1e-5 to 1e-3, 8 at 1e-6 and 7 at 1e-7. The drawn arm also widens every error by the noise area.

| Item | Prediction | Result | Verdict |
| --- | --- | --- | --- |
| K, all 40, held | 31 to 35 | 31 | holds, at its edge |
| L, the 15, held | 10 to 12 | 9 | fails, by one galaxy; of the 16 at a bound by the count above, 10 agree |
| M, galaxies at a bound, held | at most 8 | 13 within 1e-5, 8 within 1e-6, 7 by the solver's flag | turns on the threshold: fails at 1e-5, chosen after the read, and holds at 1e-6 |
| N, drawn against held | at most 1 apart | 1 | holds |
| O, thick against held | at most 1 apart | 0 | holds |
| P, 40 synthetic disks held 10 degrees off | median below 1 degree | 0.24, largest 1.45 | holds |
| Q, stars of one galaxy with gas of another, held | 10 to 25 percent | 16 percent | holds; a random angle gives the same |
| R, all 40, held and damped | at least 34 | 33 | fails, by one galaxy |
| S, the 31 that agree when held, damped | at least 30 stay | 29 | fails, by one galaxy |

- A held inclination brings no galaxy into agreement, and moves one out: 10213-12701, from 22.7 to 44.1 degrees. On these 40
  galaxies, and for the values tried, a badly fitted inclination is not what parts stars from gas.
- Holding it does not end the bounds. The speed and the turnover radius reach their walls instead: 13 galaxies against 16.
- The angle of some galaxies depends on how misfits are counted. With 10 km/s added to each error and a misfit past 2 errors
  counted by its size, four galaxies come into agreement and two leave it, so the damped fit is another choice and no plain
  repair. The loss alone gives 32 and the 10 km/s alone 31, as expected if extreme velocities turn the angles, by a margin
  of one galaxy.
- Five galaxies agree under none of the eight fits: 10213-6102, 10214-12704, 10215-1902, 10215-6101 and 10217-1902. The
  section below asks why.
- The median difference falls from 8.2 to 4.9 degrees when the inclination is held, which no item predicted.
- On synthetic disks with noise and masked pixels, an inclination 10 degrees off leaves the angle alone (item P). That tests
  the geometry, and no extreme pixels or weak rotation.
- The held fits cost 2.4 percent more chi-square at the median. One held fit costs less than the free one, by 6 parts in a million, so
  at least one free fit had stopped in a local minimum.
- The width of 10 degrees, the noise area, the 10 km/s, the 2 errors and the threshold of 1e-5 are assumptions. The free fits
  were known when the prediction was written, so this is a test on 40 known galaxies and no fresh sample.

## The five galaxies that agree under no fit (measured)

`kinematic_axis.py` reads the five without a disk model: it takes the axis about which a field is most nearly
antisymmetric, and asks first whether the field has one ordered rotation at all
([PREDICTION-disagreeing-disks.md](PREDICTION-disagreeing-disks.md), committed before the maps were read;
`axis-calibration.json`, `disagreeing-disks.json`). T is gas that turns about another axis than the stars; D is a field
that one ordered rotation cannot follow. Spaxels with H-alpha below three times its error are cut; the tanh fits kept them.

| Galaxy | Gas spaxels kept | Predicted | Verdict | What decides it |
| --- | --- | --- | --- | --- |
| 10213-6102 | 148 of 965 | D | undecided | the gas covers 5.2 beams, and the rule needs 8 |
| 10214-12704 | 18 of 2,502 | D | D, by the stars | stellar odd share 0.63, stellar axis moves 122 degrees over the radius, median dispersion 287 km/s |
| 10215-1902 | 377 of 377 | T | D, by the gas | gas odd share 0.55 where 0.75 passes, residual ratio 0.53 where 0.5 passes |
| 10215-6101 | 366 of 739 | D | undecided | 25 percent of the gas spaxels have all their mirror points, and the rule needs 30 |
| 10217-1902 | 26 of 363 | undecided | undecided | the gas covers 0.9 beams |

- Two of five items hold (10214-12704 and 10217-1902) and three fail. No galaxy is called T.
- In 10213-6102, 10214-12704 and 10217-1902 the disagreement of the tanh fits rests on gas velocities at spaxels where
  H-alpha lies below three times its error: 85, 99 and 93 percent of the spaxels they used. The stars of 10213-6102 and 10217-1902 turn in
  good order (odd share 0.997 and 0.970).
- A deeper H-alpha cube decides the three undecided galaxies. The next section states how deep, and that no searched archive holds one.
- 10214-12704 is D on the stars alone, which the prediction calls weak evidence: 7 of 32 agreeing galaxies fail that way.
- Control C1 holds: the stellar axes are 345, 251 and 213 degrees against 345, 253 and 211. C3 holds: without the signal
  cut the four passing fields, all stellar, turn by 1, 1, 28 and 2 degrees. C2 and C4 read galaxies called T, and there are none.

Exploratory, after the verdicts and outside the retained scripts: the gas of 10215-1902 is smooth and lopsided. It
approaches at up to about 135 km/s on one side of the center and stays within about 40 km/s of zero on the other. With
the reflection center moved 3 arcsec east and 1 arcsec south, the best of 81 centers tried, the odd share is 0.95, the residual
ratio 0.17 and the axis 326 degrees, 75 from the stars', with 38 percent of the spaxels entering. The move leaves out more than half of the
field, the flat side above all, so it proves no displaced center. hypothesis: the gas of 10215-1902 turns apart from its stars about a center displaced
by about one beam. Rival: a one-sided flow, which gives the same readings: ten planted ones, flat on one side of the
center, pass every order check at the assumed center and at the best moved one, as ten displaced disks do (exploratory).
These files give all emission lines of a spaxel one common velocity, so another line in them is no second tracer; single-line fits to the data
cube would be. A rule that fits the center, calibrated on displaced synthetic disks and predicted before it reads other
galaxies, would test it.

## The three galaxies short of H-alpha (measured)

**No deeper cube found, for the instruments a control confirms.** `archive_search.py` asks each archive within 0.02 degrees of each galaxy, and at a control
position it is known to cover; an answer counts only when the control returns rows (`archive-search.json`, 2026-12-29, with every
query). Zero rows for all three: ESO raw data (MUSE, SINFONI, KMOS, VIMOS, FLAMES, ERIS, X-shooter), Gemini through CADC (GMOS,
NIFS, GNIRS), CFHT through CADC (SITELLE, OASIS), Keck (KCWI, OSIRIS), SMOKA (KOOLS-IFU, Kyoto 3DII, FOCAS, PFS), and the William Herschel Telescope (SAURON, INTEGRAL, OASIS, WEAVE). MAST lists
the MaNGA cubes alone for 10213-6102 and 10215-6101 and timed out for 10217-1902, again on 2026-12-30. MaNGA observed each galaxy on one plate, so no repeat adds depth. Not
searched: the northern archives of the GTC and Calar Alto, whose services gave no usable answer, and CDS. A control shows that the archive answers, and
covers only the instruments present at its own place: VIMOS, FLAMES and ERIS at ESO, GMOS-S, OASIS, TIGER, PFS, INTEGRAL and WEAVE returned no row there either. A deeper cube in one of these stays possible.

**A detection in any strong line changes no verdict.** The DAP gives all lines of a spaxel one velocity, so the H-alpha cut
tests one line while the velocity rests on all. `line_cut.py` keeps a spaxel when H-alpha, [N II] 6585 or [O III] 5008
reaches three times its error ([PREDICTION-line-cut.md](PREDICTION-line-cut.md), `line-cut-open.json`, `line-cut-short.json`).

| Item | Result | Verdict |
| --- | --- | --- |
| L-1, no T on the 35 open galaxies | 0 T | holds (read before the file was committed) |
| L-2, at most 4 of 35 verdicts change | 2, both from undecided to D | holds (the same) |
| L-3, 10217-1902 stays undecided | 73 spaxels for 26, 2.6 beams | holds |
| L-4, 10213-6102 keeps more spaxels and is no T | 156 for 148, 5.5 beams, undecided | holds |
| L-5, 10215-6101 is no T | 451 for 366, 27 percent with all mirror points for 25, undecided | holds |

**Summed spectra keep the light the cut throws away. One reads T by the rule, for a reason that does not hold, so all three stay open.** `side_spectra.py` takes the starlight off the public cubes, sums the rest in eight wedges and fits one rotation to all of
them ([PREDICTION-side-spectra.md](PREDICTION-side-spectra.md), with its amendments). On 8 of 8 control galaxies the axis lies within 13 degrees of the map gas axis, in H-alpha and in [O III] alike.
The full rule is stricter than that comparison: it gives D to 6 of 8 controls in [O III] and to none in H-alpha, where 7 fits miss the limit of 2 in chi-square per channel, since a Gaussian does not describe very bright lines, and the stars of the eighth fail their checks. That limit was added after
the three spectra had been seen, so an H-alpha verdict of "undecided" says little by itself. The reasons below stand without it.

| Galaxy | H-alpha and [N II] | [O III] | What the spectra show |
| --- | --- | --- | --- |
| 10213-6102 | no rotation (chi-square gain 0.9) | no line, gain 3.3 | the H-alpha of the maps is mostly night sky, see below |
| 10215-6101 | undecided, the fit fails (3.9 per channel) | T by the rule, not used | the gas shines on one side; the axis follows the systemic velocity assumed |
| 10217-1902 | no rotation (gain 8.1 where 25 is needed) | no rotation (gain 2.5) | a faint line without a direction |

- **10213-6102: night sky in place of gas.** Its excess lies at 6973 and 6981 Å, where the noise is 1.4 and 1.7 times the usual, and is as strong in the outer spaxels as in the inner ones. At the wavelength of the stars' own H-alpha, 6987 to 6990 Å, neither shows an
  excess (`side-spectra-channels.json`). [O III] shows no line in any wedge. W-7 fails: 58 percent of its 148 spaxels lie on channels with raised noise, against 30 percent of the channels, less than the factor of two predicted. That count is a poor test, since the light of bright gas raises the noise as well, and three controls
  exceed the factor. The gas axis of the maps, 17 degrees, is no evidence of rotating gas.
- **10215-6101: the T of [O III] is no measurement.** Nor would the T that H-alpha gives without the limit on chi-square. Gas on one side cannot separate its systemic velocity from its rotation. With the center held to 60, 100 or 600 km/s of the stars the axis reads 245, 220 or 115
  degrees, and 320, 0 or 95 in H-alpha (`side-spectra-systemic.json`, exploratory). The two lines agree on 95 to 115 degrees only when the gas moves 180 to 340 km/s against the stars as a whole. The rule guards the end of the range for the speed and not for the center. W-9 fails by the letter. The error of a wedge now follows the noise of each channel, which changed no verdict and left the eight control axes within 13 degrees (W-10 and W-11 hold).
- **Where the gas of 10215-6101 is bright it moves with the stars** (exploratory): -100 and -120 km/s in the wedges at 90 and 135 degrees, against -78 and -109 for the stars. In the wedge at 45 degrees it reads -220 in H-alpha and -280 in [O III], against +245 for the stars. That wedge is
  the place to look for a second stream.

**The depth that would decide them (a calculation).** A cut on H-alpha at 3 / f stands for data f times deeper, if the faint fluxes are
real. For 10213-6102 they are not, so its row is void as an exposure time. The gas field stops being short of data at these exposures:

| Galaxy | MaNGA exposure | Least factor | Observation that decides it |
| --- | --- | --- | --- |
| 10215-6101 | 3.0 h | 2.25 | an integral-field cube of H-alpha near 7120 Å with 6.8 h at MaNGA's depth per hour |
| 10213-6102 | 2.3 h | 6.25, void | first a detection: a cube with sky lines resolved at 6973 and 6981 Å, or [O II] 3728 |
| 10217-1902 | 3.0 h | none up to 36 | first a detection: H-alpha reaches three times its error in 26 of 363 spaxels, and most of the field holds no measurable line |

- The disagreement of 10213-6102 shrinks where H-alpha is detected: the axes lie 32 degrees apart on its 148 spaxels, against 147 in the
  held tanh fit, which used all 965.
- The verdicts that the lowered cut gives (D at every depth with enough data) come from noisy velocities, so they predict nothing about a deeper cube.

## Gas velocity spread and line ratios (measured)

`line_ratios.py` asks whether the gas of the five galaxies that agree under no fit looks shocked or blown out, a rival to rotation as the cause of its velocities ([PREDICTION-line-ratios.md](PREDICTION-line-ratios.md) with its amendment, `line-ratios-five.json`, and the 35 other
galaxies as control in `line-ratios-open.json`). Shocks raise the width of the lines and [N II]/H-alpha together. Neither quantity gives an axis, so no verdict above changes.

**The maps do not decide it.** In none of the five does enough gas move against the stars for a comparison with the rest. In 10215-6101 it covers 2.9 beams, where even complete separation would stay below two errors; the others have fewer than 2 beams on one side.

| Galaxy | Spaxels with both lines | Median width, km/s | Median H-alpha equivalent width, Å | Width with the ratio, rank correlation |
| --- | --- | --- | --- | --- |
| 10213-6102 | 61 of 148 | 180 | 1.1 | too few beams (2.2) |
| 10214-12704 | 0 of 18 | | | too few beams |
| 10215-1902 | 377 of 377 | 90 | 7.0 | 0.9 errors below zero (-0.26) |
| 10215-6101 | 247 of 366 | 82 | 9.9; 5.0 over all with H-alpha | 0.4 errors above zero (0.18) |
| 10217-1902 | 0 of 26 | | | too few beams |

- **In 10215-6101 the gas that moves with the stars is lit by young stars.** It gives 81 percent of the H-alpha light of the spaxels with both lines, has an equivalent width of 25 Å, and 84 percent of its 101 four-line spaxels are star-forming. The gas that moves 100 km/s or more against the stars gives 17 percent of the light and has
  1.8 Å; 38 percent of its 52 four-line spaxels are star-forming. The four-line cut favors bright gas, so these shares describe the light and not the area.
- **Whether that second part is shocked stays open.** It is wider (93 km/s for 77) and higher in [N II]/H-alpha (-0.35 for -0.41 in the logarithm; -0.33 for -0.41 in fluxes summed without a cut on [N II]), each by less than one error. It covers 2.9 beams against 4.0. If the two sides kept the separation seen, about 23
  beams on each would show it.
- **[O I] 6302, which shocks raise most, gives no hint either.** Over H-alpha it stands 0.7 dex higher on that gas in the spaxels that detect it (49 against 91), but a cut at three errors keeps only high ratios where H-alpha is faint. Summed over all spaxels without the cut the difference is 0.43 dex. The 201 spaxels
  without H-alpha show [O I] too, 0.105 with an error of 0.033 for each spaxel, half of what that gas shows, so part of it is no light of the gas. With it taken off, 0.30 dex remain, with an error of 0.29 (`summed_without_a_line_cut`; exploratory).
- **10215-1902 shows no rise of the width with the ratio.** None of its 314 four-line spaxels is star-forming, and 52 percent lie beyond the starburst curve. Its approaching gas is wider (128 km/s on 84 spaxels against 82, exploratory), as a steep velocity gradient inside a beam or a stream would make it. A
  displaced disk and a one-sided flow both stay open.
- **The errors.** Beam-smoothed noise leaves one independent point per beam for the correlation of two maps and one per two beams for the comparison of two regions; a test sums both over the spaxel grid. The first assumes that the noise of the width and of the ratio are independent, though both use H-alpha. With two beams per point for the correlation as well, no galaxy of the five would change and 4 control galaxies would rise. The regions of a galaxy also differ by radius, which these errors leave out.
- **The control.** The width rises with the ratio on 7 of the 29 control galaxies with enough beams, so that reading alone proves no shock. Only 2 of the 35 have enough gas against the stars for the second reading, and neither shows it: its false-alarm rate is hardly measured.

| Item | Result | Verdict |
| --- | --- | --- |
| R-1, at most 12 of 35 rise and at most 2 read wider and higher | 7 and 0, the second on 2 galaxies | holds, the second part almost untested |
| R-2, 10213-6102 keeps under half and gives no reading | 61 of 148, none | holds |
| R-3, 10217-1902 and 10214-12704 have too few beams | 0 spaxels each | holds |
| R-4, 10215-6101 has the beams for the split and does not read wider and higher | not both, as registered; with the amended errors no separation could pass | holds as registered, and the test cannot be made |
| R-5, 10215-6101 below 3 Å and mostly outside the star-forming curve | 9.9 Å (5.0 Å over all), 62 percent of 170 inside | fails |
| R-6, 10215-1902 does not rise | -0.26 | holds |

## Limits

- The axis of `kinematic_axis.py` belongs to any field that changes sign across the center. A straight velocity gradient without rotation passes every check,
  so T would mean that the two gradients point apart, whatever drives them.
- A smooth warp evenly spread about the stars' angle is called D by its agreeing axis; the twist check
  finds 7 of 40. A warp to one side is called T on 6 of 40 disks of MaNGA's size.
- The on-sky axes are read as east and north from SPX_SKYCOO; the stellar and gas fields share those axes, so D cannot detect a mirrored axis convention. It is equally blind to a sign flip of both velocities: D shows that stars and
  gas turn the same way, and says nothing about the absolute sign.
- In 15 of the 40 galaxies a free fit stops at a bound of the inclination, speed or turnover radius, as the solver reports it.
  Of those, 10 agree; of the other 25, 22 agree. Every fit converged. The inclination is fitted, and the value from the
  axis ratio is only recorded beside it.
- The fit starts from four position angles, where `PREDICTION.md` names eight.
- The real beam is assumed as a 2.5 arcsec Gaussian; the PSF is not read from the file.
- The local files are SPX, not the HYB10 files the brief names; no HYB10 file is held.

## Reproduce

```
OMP_NUM_THREADS=1 $PYTHON docs/evidence/signed-field-control/signed_field.py --out docs/evidence/signed-field-control/synthetic_record.json
MANGA_MAPS_ROOT=<held MaNGA directory> OMP_NUM_THREADS=1 $PYTHON docs/evidence/signed-field-control/signed_field.py --real --out docs/evidence/signed-field-control/real_record.json
MANGA_MAPS_ROOT=<held MaNGA directory> OMP_NUM_THREADS=1 $PYTHON docs/evidence/signed-field-control/held_inclination.py --out docs/evidence/signed-field-control/held_record.json
MANGA_MAPS_ROOT=<held MaNGA directory> OMP_NUM_THREADS=1 $PYTHON docs/evidence/signed-field-control/kinematic_axis.py --check docs/evidence/signed-field-control/axis-calibration.json
MANGA_MAPS_ROOT=<held MaNGA directory> OMP_NUM_THREADS=1 $PYTHON docs/evidence/signed-field-control/kinematic_axis.py --unseal --check docs/evidence/signed-field-control/disagreeing-disks.json
MANGA_MAPS_ROOT=<held MaNGA directory> OMP_NUM_THREADS=1 $PYTHON docs/evidence/signed-field-control/line_cut.py open --out <record>
MANGA_MAPS_ROOT=<held MaNGA directory> OMP_NUM_THREADS=1 $PYTHON docs/evidence/signed-field-control/line_cut.py short --out <record>
MANGA_MAPS_ROOT=<held MaNGA directory> $PYTHON docs/evidence/signed-field-control/side_spectra.py <controls|short> --tracer <halpha|oiii> --cubes <DAP cubes> --out <record>
MANGA_MAPS_ROOT=<held MaNGA directory> OMP_NUM_THREADS=1 $PYTHON docs/evidence/signed-field-control/line_ratios.py <open|five> --check <record>
$PYTHON docs/evidence/signed-field-control/archive_search.py --drpall <drpall-v3_1_1.fits> --out <record>
sh ci/pr_checks.sh tests tests/gororoba_quantum/test_signed_field.py tests/gororoba_quantum/test_kinematic_axis.py tests/gororoba_quantum/test_line_cut.py tests/gororoba_quantum/test_side_spectra.py tests/gororoba_quantum/test_line_ratios.py
```
