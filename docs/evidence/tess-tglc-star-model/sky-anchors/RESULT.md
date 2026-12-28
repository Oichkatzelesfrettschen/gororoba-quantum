# What independent sky coordinates and later visits constrain

A held-out Gaia star and a later moving target answer different questions.
The former measures the plate and the image model. The latter tests a trajectory
without fitting it to those images. [Design and amendments](PREDICTIONS.md)
separate the predictions from the checks added after opening the data.

## Stellar calibration on TESS Sector 19, camera 1, CCD 4

[Gaia DR3 residuals](core.json) give radial errors in detector pixels.
Each row fits its own plate and phase correction. Stars recur across time.

| Bin | Matched / eligible | Train / test | Raw median | Affine median | Corrected median / 95th | Shifted median |
|---|---:|---:|---:|---:|---:|---:|
| 11 | 476 / 483 | 163 / 189 | 0.103 | 0.061 | 0.0546 / 0.1644 | 0.993 |
| 177 | 476 / 483 | 163 / 191 | 0.168 | 0.059 | 0.0543 / 0.1689 | 0.994 |

[The fit](core.py) propagates proper motions from 2016.0, with the
cosine correction for right ascension. Of 9,758 entries, 9,622 have
finite required fields including color. Isolation uses this finite G = 8–14
list and a five-pixel radius. Require G in [9,13), RUWE below 1.4
and absolute parallax below 10 milliarcseconds. Parallax displacement
is omitted. Match within 1.25 pixels to a local maximum above the
frame median. Require a positive excess above the stamp median and
a valid unsaturated 9 by 9 stamp. The reference therefore conditions
both the sample and the initial match.

Fit a Gaussian of width 0.8 pixel over a tilted plane on the inner
5 by 5 pixels. Six updates solve for amplitude, background and two
derivatives together. Alternate 64-pixel cells with a five-pixel
margin on each side. Fit the affine offsets on even cells with
a 0.4-pixel training residual cut, then fit one sine and cosine per
measured coordinate. Score odd cells without rejecting their outliers.
The shift adds one pixel to the final horizontal residual. It checks
the error scale, leaving the matching procedure untested.

An additional paired test on the opened bins uses positive light
above the outer-ring median. Refit the same plate and phase model
separately for each centroid. The inner 5 by 5 centroid retains 156
and 154 training stars and gives median errors of 0.129 and 0.125
pixel. The core fit comes closer on 162/189 and 161/191 held-out
stars. The full stamp centroid retains just 57 and 60 training
stars and gives 0.480 and 0.453 pixel. The core comes closer on
185/189 and 184/191. Each estimator therefore faces the same test
stars, though its training cut can retain a different subset.

The plate supplies most of the improvement. The phase term actually
raises the 68th percentile in bin 177 from 0.0766 to 0.0787 pixel.
At registered Gaia coordinates relative to the observed peak, the
median normalized stamp squared loss falls from 0.01563 to 0.01129
and from 0.01545 to 0.01394 using the median of 16 training neighbors
in position and offset space instead of the Gaussian. A free plate intercept absorbs a constant error common to the training
and test coordinates. The corrected numbers measure registration
relative to a trained Gaia plate. Only the raw column tests the
original absolute world coordinate system (WCS).

A separate check after review freezes the fitted plate and phase model.
Select all 192 guarded odd-cell Gaia positions per bin in catalog space
before looking for a peak. Match the nearest peak with a full stamp
inside a withheld tile, without a radius cut. Count a cross-tile
match or invalid stamp as infinite error. Both bins have 190 supported
positions. These are positional associations, with possible mismatches.
Use empirical order statistics over all 192 positions.

| Bin | Original WCS median / 95th | Frozen plate median / 95th | Median after shifting test coordinates by 0.6 pixel |
|---|---:|---:|---:|
| 11 | 0.107 / 0.191 | 0.0555 / 0.1765 | 0.6093 |
| 177 | 0.163 / 0.335 | 0.0561 / 0.1772 | 0.6088 |

The original WCS misses the 0.1-pixel median goal in both bins.
The trained calibration transfers to held-out positions in this
field. It leaves the Gaia zero point itself, detector edges, faint
movers, blends and exposure smearing untested.

## Which movers can veto a candidate?

[The census](census.py) parses 1,604,103 MPCORB entries with zero
skips or failed Kepler solutions. It projects nominal two-body positions
at 190 actual bins, uses a 12-degree cone about the field center and
one light-time update, and counts 9,839 trajectories inside the active
pixels at least once. The TT element dates and TDB bin dates share the
same Julian origin, neglecting their millisecond difference. The output
tracks.tsv lists packed designation, label, element date, on-chip count,
minimum observer distance in the cone in au, uncertainty flag, nearest
reference and closest simultaneous separation in pixels.

Sixteen have minimum distance at least 15 au at the recorded precision.
All ten [prior tracks](../detector-controls/RESULT.md) occur. Even the
closest nominal match for each misses its Horizons track by 2.0951 to
6.4384 pixels. This rules out using those coarse positions for the
two-pixel veto. [Refinement](refine.py) requires all six remaining
designations, TESS-centered Horizons support with steps below 0.126 day
and a maximum quadrature sum of the two formal three-sigma components
below five arcseconds. [The six checks](refine.txt) report that bound
and the in-frame count. The CSV header fixes the order of the two
uncertainty columns and the response specifies arcseconds. Values
larger than a full circle indicate an unusable formal extrapolation.
Only 2025 BD4 qualifies at 0.233 arcsecond and
67 bins. Its own trajectory triggers the expanded eleven-track bank.
The other five stay uncertain. The self-match tests wiring only.
Neither the cone nor a catalog snapshot bounds missed bodies, and
the other 9,823 tracks still require refinement for precise vetoes.

## Does an orbit require the catalog state?

[The fit](arcs.py) uses measured directions, times and observatory
coordinates for already linked objects. The first measurement sets
the epoch and direction. Start at 35 and 50 au as in the
[circular-start test](../detector-controls/RESULT.md). At position p,
parameterize velocity as sqrt(2 GM / ‖p‖) w / sqrt(1 + w·w).
This enforces a bound trajectory throughout optimization. Unit w
starts at circular speed. Keep the later positions fixed even as
training shrinks. Require successful optimization and rank six.

| Object and test sample | Training span in days | Median angular error in arcseconds, 35 au start |
|---|---|---|
| 2007 XV50, 17 outside F51 since 2016 | 357, 705, 1048, 2178 | 23.833, 3.245, 0.190, 0.250 |
| 2018 PO175, 9 at I41 since 2023 | 88, 713, 981, 1581 | 12.755, 1.678, 0.771, 0.476 |

[Both starts](arcs.json) agree within 0.006 arcsecond even when
the forecast misses by over ten arcseconds. The first 180 days of
XV50 give only two observations. Both cuts carry an explicit
insufficient-observations status and yield no fit. The rise from 0.190
to 0.250 outside F51 also rules out monotonic improvement here. The full fits use 84 and 37 positions
respectively and preserve the earlier rounded medians, including 0.158
for the 28 later F51 positions. Constant and linear fits to unit sky
vectors, normalized again after extrapolation, give 23,356 and 2,139
arcseconds outside F51 and 19,515 and 2,842 at I41. Those weak controls
omit annual parallax. The long arcs constrain forecasts under the chosen
dynamics. Convergence, duration and rank alone cannot certify accuracy,
a unique orbit or covariance coverage. PO175 lacks another station here.

## An additional season for the CCD 4 target

[The archive test](visits.py) fixes the componentwise median eight-season
orbit before scoring any new image. Exclude previous astrometry exposure
keys, require the predicted footprint and require infobits below 33554432 as in the
[existing quality cut](../blind_s19_ccd3_ztf_stack.py).
[The inventory and scores](visits.json) give rows, in-footprint rows,
new rows and accepted rows for each window. Twelve distinct red images
survive on nine nights from August 8 through September 2, 2026.
The central matched-filter score is 3.977 against 4.243 expected at
r = 22.08. Divide each night's summed numerator and weight by at least
one times the nominal variance, using the measured spatial spread squared
when larger. Combine by dividing the total numerator by the square root
of the total weight.

The prediction ranks first among 292 positions supported every night on
a 21 by 21 grid spaced ten arcseconds apart, including the center.
It also ranks first among 273 supported in every exposure. Omitting
one night gives 3.149 to 4.145. The local maximum over ±2 arcseconds
at one-arcsecond spacing is central. Reversing time leaves only one
footprint, so it supplies no matched control. These images support
temporal recovery. They share an observatory, may reuse references
and lack a mover mask. Spatial ranks do not give independent false-alarm
trials. The red stack supplies neither a green-band chromatic test nor
a precise independent position for submission.

### What changes when the position is free?

After opening the stack, keep weights fixed and multiply each of the
[nine nightly contributions](night_blocks.json) by ±1 simultaneously
over the 273 complete positions. Each entry is the nightly adjusted
numerator divided by the square root of that column's total adjusted
weight. Columns follow row-major grid order after the exposure cut.
The center index starts at zero. Include ties and the original signs.

Only 3 of 512 sums at the fixed prediction reach the observed value.
For the maximum over all translations, 13 of 512 reach the observed
maximum. Thus the two conditional ranks straddle 1%. An interpretation
as a randomization test requires invariance under independent night
sign changes. Shared references or persistent residuals can break it.
The counts probe sensitivity to choosing a location after seeing the
images. They cannot qualify the detector search.

## Which way does the disk point?

For receding position angle θ east of north and inclination i, both
unit poles in east, north, away coordinates have sky components
sin i (cos θ, −sin θ) and their depths are ±cos i. For a point in
the disk, z = −(sₓ x + sᵧ y)/s_z. Reversing both depths preserves
radius and (s × r)_z = sin i (x sin θ + y cos θ).
[The projection](depth.py) reproduces identical normalized line-of-sight
velocities on all three grids, conditional on the fitted gas axes.
The third galaxy has weak spectral support.

[The depth checks](depth.json) compare diametrically opposite points
more than 1.5 arcseconds from the major axis, positive projected pole
side minus the other. Require sky reflection closure within 0.05
arcsecond. For 10213-1902 the median 2.5 log10 red-to-blue ratio
contrast is −0.0173 mag over 112 pairs. The H-alpha to H-beta contrast
is +0.0200 over 115 pairs. The other two galaxies supply only one
and zero usable Balmer pairs. Stellar populations, line contamination
and patchy dust can change these signs. Spatial pairs share the beam.
A depth measurement such as resolved foreground absorption with
independent geometry would distinguish the poles. The available
proxies do not select an absolute three-dimensional spin.

[Execution, input receipts and import register](PERFORMANCE.md)
give the replay. The [full-detector sign test](../detector-controls/RESULT.md)
still has zero independent empty fields. Its 512 assignments reuse one
field. A one-sided 95% upper bound below 1% with zero flags requires
299 independent trials of the frozen search.
