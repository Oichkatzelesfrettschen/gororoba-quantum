# Prediction: the five galaxies that agree under no fit

Five MaNGA galaxies keep their stellar and H-alpha position angles 30 degrees or more apart under each of the eight
tanh-disk fits (`held_record.json`, `agree_under_no_fit`): 10213-6102, 10214-12704, 10215-1902, 10215-6101 and
10217-1902. The question has two answers per galaxy. T: the gas turns about another axis than the stars. D: a velocity
field has no single ordered rotation that a disk model can follow. A third exit, undecided, states that neither holds.

`kinematic_axis.py` asks it without the tanh fit. This file is written before the maps of the five are read by it.

## What is open

Open: the fitted numbers of all 40 galaxies in `real_record.json` and `held_record.json`, the maps of the 35 other
galaxies, and synthetic disks. Sealed: the velocity, error, flux and width maps of the five. The script raises on a
sealed identifier or file name unless `--unseal` is passed.

## Instrument and rule

The axis of each field is the global kinematic position angle of Krajnovic et al. 2006, appendix C: the angle whose
bi-antisymmetrized copy of the field lies closest to the field. Errors have a floor of 10 km/s, a residual past two
errors counts by its size, and the systemic velocity is fitted at each angle. The receding side comes from the sign of
the copy along the axis, so 180 degrees is counter-rotation. Spaxels below a signal of 3 are cut (H-alpha flux over its
error; g-band signal to noise for the stars); the DAP masks do not make that cut.

The spread of an axis is its largest move over three radial annuli, the inner and outer halves and the odd and even
pixels. The spreads of the two fields add in quadrature.

A field passes when all of these hold. The reason for each number is beside its constant in the script.

| Check | Passes | Too few data, so undecided |
| --- | --- | --- |
| field area in 2.5 arcsec beams | | under 8 |
| share of spaxels with all three mirror points | | under 0.3 |
| annuli with an axis | | fewer than two |
| odd share of the velocity variance under point reflection | at least 0.75 | |
| residual scatter over the 90th percentile of the rotation | at most 0.5 | |
| that 90th percentile | at least 20 km/s | |
| share of spaxels past 500 km/s from the systemic velocity | at most 0.05 | |
| largest difference between annulus axes | at most 30 degrees | |

- D: a field with enough data fails a check; or both pass and difference plus spread is under 30 degrees.
- T: both pass, and difference minus spread is at least 30 degrees.
- Undecided: every other case. A deeper or wider field decides a case short of data. A second gas tracer, or a cube of
  higher signal to noise, decides a difference that lies within its spread of 30 degrees.

## Calibration (measured, before this file)

Synthetic disks are `signed_field.make_truth` at draw indices 0 to 39. The native arm keeps its footprint, beam and
5 km/s noise. The MaNGA-like arm cuts each disk to a circle of a MaNGA hexagon's diameter, with a 2.5 arcsec beam and
15 km/s noise. Stars turn at 0.7 of the gas speed. The block covers 15 percent of the footprint. The even warp turns
from 30 degrees on one side of the stars' angle at the center to 30 degrees on the other at the edge; the one-sided warp
starts on the stars' angle and ends 60 degrees from it. Each cell reads T / D / undecided of 40.

| Planted case | Native | MaNGA-like |
| --- | --- | --- |
| aligned | 0 / 40 / 0 | 0 / 40 / 0 |
| gas turned 40 degrees | 40 / 0 / 0 | 27 / 0 / 13 |
| gas turned 90 degrees | 40 / 0 / 0 | 40 / 0 / 0 |
| gas turned 180 degrees | 40 / 0 / 0 | 39 / 1 / 0 |
| block of wild velocities in the gas | 0 / 40 / 0 | 0 / 40 / 0 |
| gas pure noise | 0 / 40 / 0 | 0 / 40 / 0 |
| gas warped by 60 degrees, evenly | 0 / 34 / 6 | 0 / 25 / 15 |
| gas warped by 60 degrees, one-sided | 0 / 12 / 28 | 6 / 6 / 28 |

- False T on aligned disks: 0 of 40 in each arm; the one-sided 95 percent limit is 7.2 percent.
- The block and the noise fail a check on 40 of 40.
- The instrument does not detect a smooth warp reliably. The even warp fails the twist check on 7 of 40 in each arm and
  is never called T, which follows from its symmetry about the stars' angle. The one-sided warp fails the twist check on
  12 native and 6 MaNGA-like disks, and 6 of 40 MaNGA-like disks are called T: a false T of 15 percent on that failure.
  Those 6 have gas twists of 11 to 22 degrees. Planted rigid turns called T have a median twist of 2 degrees, a 90th
  percentile of 6 and a largest of 23. The rule is left as it was; item C4 reads this.
- Median error of the gas axis: 0.4 to 0.5 degrees native, 0.9 to 1.4 degrees MaNGA-like.

On the 32 galaxies that the free tanh fit calls agreeing: 0 T, 27 D, 5 undecided; the 95 percent limit on T is 8.9
percent. Of the 27 D, 19 have agreeing axes and 8 fail a check. The stars fail a check on 7 of the 32, mostly the odd
share where the stellar rotation is weak, so a D that rests on the stars alone is weak evidence. The signal cut leaves
the gas short of data on 5 of the 32. The 3 others outside the five: 2 D, 1 undecided. These 35 carry no independent
truth: "agreeing" is the tanh fit's own label. On the fields of these 35 that pass, the model-free axis lies within 20
degrees of the tanh angle for 25 of 26 stellar and 25 of 26 gas fields (median 1.5, largest 31 and 40, none past 90, so
the receding side matches on real sky coordinates). Without the signal cut, none of 52 passing fields turns by more
than 30 degrees.

Line widths (median dispersion and the share past 250 km/s) are recorded for each field and do not enter the rule: no
planted case calibrates a threshold for them.

Choices fixed after a first look at synthetic disks, before any of the 35 was computed: the weight a mirror point needs
(from 0.5 to 0.25), the share of complete mirror sets (from 0.5 to 0.3), the area an annulus needs (from two beams to
one), and the radius of the native warp (the half width of the field). A note written before the run on the 35 expected
at most 2 T and at least 20 D by agreeing axes. The T part holds (0); the D part fails by one (19).

## Items, from the published fit numbers alone

Angles are the range over the free fit and the seven other arms. Systemic velocities and costs are those of the held arm.

| Item | Galaxy | Stars, degrees | Gas, degrees | Expected | Why |
| --- | --- | --- | --- | --- | --- |
| G1 | 10213-6102 | 345 to 346 | 131 to 160 | D, by the gas | gas systemic velocity 155 km/s from the stars'; gas speed 25 km/s; gas cost 60 times the stars' |
| G2 | 10214-12704 | 102 to 152 | 2 to 48 | D | both angles move by 46 degrees or more; gas turnover radius at its 50 arcsec wall; weak stellar rotation |
| G3 | 10215-1902 | 249 to 253 | 339 to 347 | T, 75 to 105 apart | both angles hold to 8 degrees over eight fits; systemic velocities within 11 km/s; a linear gas gradient still has an axis |
| G4 | 10215-6101 | 8 to 20 | 102 to 221 | D, by the gas | gas angle moves 119 degrees with the fit; gas systemic velocity near 200 km/s from the stars' |
| G5 | 10217-1902 | 209 to 211 | 247 to 273 | undecided | stars hold; the gas angle moves 26 degrees with the loss, and 36 to 63 degrees apart is near 30 plus a spread |

What counts against each item: another verdict. For G1 and G4 a D that rests on the stars alone also counts against it.
For G3 a difference outside 75 to 105 degrees also counts against it.

## Controls on the sealed maps

| Item | Expected | Against it |
| --- | --- | --- |
| C1 | the stellar axis of 10213-6102, 10215-1902 and 10217-1902 lies within 20 degrees of the held fit's 345, 253 and 211 | any one farther; a T for that galaxy is then not trusted |
| C2 | a galaxy called T has an axis difference within 30 degrees of its held-fit difference (147, 100, 93, 91 and 37 degrees in the order of the list above) | a T farther off |
| C3 | the run without the signal cut turns no field's axis by more than 30 degrees where the field passes with the cut | any such turn; the verdict then depends on the cut |
| C4 | a galaxy called T has a gas twist of at most 10 degrees | a larger twist; that T is not told apart from a one-sided warp |

## Run

```
export MANGA_MAPS_ROOT=<held MaNGA directory> OMP_NUM_THREADS=1
$PYTHON docs/evidence/signed-field-control/kinematic_axis.py --out <calibration record>
$PYTHON docs/evidence/signed-field-control/kinematic_axis.py --unseal --out <record of the five>
```
