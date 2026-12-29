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
