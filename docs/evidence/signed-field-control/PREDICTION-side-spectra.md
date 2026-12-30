# Prediction: the gas axis from summed spectra on the sides of a galaxy

Written before any spectrum of the three galaxies was read. The maps keep a spaxel only when H-alpha reaches three times its error, so most of the light of 10217-1902 and much of
10213-6102 never enters. A cut on each spaxel throws away signal that a sum over many spaxels would show. Lowering the cut on the maps ([PREDICTION-line-cut.md](PREDICTION-line-cut.md)) does not recover it, since
the fitted velocity of a faint spaxel is noise with a small quoted error. Summing the spectra before the fit does. Script: [side_spectra.py](side_spectra.py).

## Method

The public DAP cubes (DR17, SPX-MILESHC-MASTARSSP) give flux, inverse variance and the starlight model of every spaxel. The starlight is taken off, and the rest is summed with inverse-variance weights in eight wedges of
45 degrees, the central 1.25 arcsec left out. One model fits the eight spectra around H-alpha and [N II] together: line center v0 + K cos(angle - axis), a shared width, and free line fluxes and continuum in each
wedge. The noise of a wedge is scaled to its line-free channels, because neighboring spaxels share light.

- **Detection.** The rotation must lower chi-square by 25 or more against K = 0.
- **Axis.** Its interval holds the axes within 3.84 of the least chi-square.
- **Verdict.** The stellar axis, its spread and the 30 degrees are those of kinematic_axis.py. With d the angle between the axes and m the root sum of squares of the interval and the stellar spread: T when d - m is 30 or
  more, D when d + m is below 30, undecided otherwise.

T means what it means there: the gas carries a velocity gradient along another axis than the stars. An inflow or two unequal streams give one as well.

## Controls

The first eight open galaxies of the list whose maps give both axes and a D for agreement: 10001-12705, 10001-3703, 10001-6102, 10001-6104, 10213-12701, 10213-1902, 10213-6104 and 10213-9101.

| ID | Predicted | Against it |
|---|---|---|
| W-1 | the spectra give a gas axis within 15 degrees of the map gas axis on 7 or 8 of 8 controls, and no T | 6 or fewer, or a T; the verdicts below are then not used |
| W-2 | 10215-6101: rotation detected, D | T, or no detection |
| W-3 | 10213-6102: rotation detected, axes 10 to 60 degrees apart, undecided | outside |
| W-4 | 10217-1902: no rotation detected, undecided | detected |

This is a second method with its own rule. It does not replace the verdict by the rule of [PREDICTION-disagreeing-disks.md](PREDICTION-disagreeing-disks.md), which asks for deeper H-alpha maps.

## Amendment after the first control run, before any spectrum of the three galaxies was read

- **Two controls miss the stated condition.** The maps of 10213-12701 and 10213-6104 give no gas axis, so nothing can be compared. The code chose them because their stellar field alone settles the map verdict. The next
  two galaxies of the list that give both axes take their place.
- **What the first run read.** On the six valid controls the spectra give the map gas axis within 8 degrees (0 to 8), and no T.
- **A fit at the end of its speed range is no detection.** 10213-12701 gains 45 in chi-square with K = 400 km/s, the largest speed tried. Such a fit now reads undecided. The gain of 25 stays the bar.
- **The interval is at least one step of the axis grid,** 5 degrees; bright controls read 0 before.

W-1 is counted on the eight valid controls. W-2 to W-4 stay.

## Amendment: a fault in the first run of the three galaxies

The first run gave T for 10215-6101 and 10217-1902 and no rotation for 10213-6102. All three verdicts are void. The DAP flags the channels of the emission lines in STELLAR_MASK, since its starlight fit
leaves them out, while its model holds there. The script read the flag as "no model" and left the starlight in just those channels. The fits showed it: chi-square 23 to 53 per channel, and for two galaxies
a systemic velocity of -240 km/s. The eight controls agreed all the same, because their lines outshine the step, so W-1 did not test the faint case.

- **Repair.** The model is taken off in every channel. The controls run again.
- **Two checks are added, and both can only turn a verdict into undecided.** The fit must reach a chi-square of 2 or less per channel. Emission must be detected (chi-square 9) within 60 degrees of both ends of the axis:
  gas on one side leaves v0 and K cos(angle - axis) with the same effect.
- **No longer blind.** The faulty verdicts and a plot of the wedge spectra of the three were seen before this amendment. In the plot the gas of 10215-6101 fills the wedges at 90, 135 and 180 degrees and hardly any other.

| ID | Predicted for the repaired run | Against it |
|---|---|---|
| W-5 | the eight controls stay within 15 degrees of the map gas axis | any outside |
| W-6 | none of the three gives a T | any T |

## Amendment: night-sky lines, and [O III] as a second line

Seen before this amendment: the repaired H-alpha run (W-5 and W-6 hold), and the spectra of the three around H-alpha summed over inner and outer spaxels. In 10213-6102 the excess lies at 6973 and 6981 Å, where the noise is raised 1.4 and
1.7 times, and is as strong in the outer spaxels as in the inner ones. That is residual night-sky emission. No [O III] spectrum of the three was read; the count of spaxels with [O III] at three times its error is known
(50 in 10217-1902).

The script now counts, for each galaxy, the spaxels above the H-alpha cut whose velocity falls on a channel with noise raised by 15 percent or more. It also runs the same fit on [O III] 5008 and 4960.

| ID | Predicted | Against it |
|---|---|---|
| W-7 | 40 percent or more of the H-alpha spaxels of 10213-6102 lie on sky lines, against the share of raised channels | less than 40 percent, or no more than twice the share of raised channels |
| W-8 | [O III] gives the map gas axis within 15 degrees on 6 or more of 8 controls | fewer; the [O III] verdicts are then not used |
| W-9 | [O III] leaves all three undecided | a T or a D |

## Amendment: the noise of each channel

Written after all readings above. The weight of a spaxel is one number, the median of its inverse variance, and the error of a wedge was taken from the weights alone. It therefore missed the higher noise under the sky lines. The error is now the
root of the sum of weight squared times the variance of each channel. The spectra stay the same.

| ID | Predicted | Against it |
|---|---|---|
| W-10 | the axes of the eight controls stay within 15 degrees of the map gas axis in both lines | any outside |
| W-11 | no verdict of the three changes: undecided three times in H-alpha, and the T of 10215-6101 in [O III] | any change |
