# ED138 remote-template calibration

**Design only. Target recovery and the blind search stay closed.**
This protocol succeeds the [ED138 calibration protocol](ed138-calibration.md)
for prospective field calibration. The [parameters](remote-template-calibration.toml)
freeze before any Gaia query on the new fields. The predecessor keeps
its bytes and its digest.

## Why the template changes

[Gaia calibration support](gaia-calibration.md) finds zero isolated
template stars at the reference projections of the 20 selected fields.
The second nearest source lies within 1.816 pixels of every candidate,
against an 11-pixel veto. The density-matching rule selects fields
with that crowding, so an isolated-star template rarely exists there.

The vendored star model fits every Gaia star jointly in each three-hour
bin: one shared ePSF grid and three background terms, with positions
and flux ratios fixed by Gaia. A simultaneous fit under the same Gaia
constraints repeats that model, whose five-sector control failed in
[the bounded refit](support-refit.md). A fit with free per-star fluxes
is a different design and stays outside this protocol. This protocol
changes the source of the injected shape. Each field takes its kernel
from an ePSF fitted on pixels disjoint from it in the same bin.

## Response decomposition

The common-support amplitude is linear in the data. Its centered
template h sums to zero on the admitted pixels. A noiseless injection
of a unit-sum kernel k returns sum(h k) / sum(h h) per unit flux,
whatever the constant sky. `cross_responses` in
gororoba_quantum/tess/remote_template.py evaluates it with the fit's own
support cuts: at least 60 pixels and half the full-aperture centered
energy. Unadmitted support returns NaN.

The injection adds per-exposure kernels along a moving track, and the
fit reads three-hour bins. Three references separate the losses:

1. Template term: `cross_responses` of the field's signed B1 kernel
   against the floored lower-crop kernel, the shape actually injected,
   at the bin-mean phase of the track, on the bin's B1 mask.
2. Injection-only response: bin the injected-minus-original images and
   fit them through the unchanged B1 pipeline with the original masks
   and weights. This adds intrabin motion and binning to the template term.
3. Measured response: the predecessor's injected-minus-original B1
   amplitudes on the full images.

The ratio of measured to injection-only response isolates temporal
background subtraction, masks and star residuals. The injected kernel
and the fit template come from the same ePSF estimator, so the injection
response measures loss relative to that estimator, not fidelity to the
true PSF. The template term
needs the field's fitted grid, so it is computed after the field's star
fit and before any track is scored.

## Fields

Use the other three CCDs of camera 1. The target CCD is 2 in sectors
12, 39, 66 and 93 and 3 in sector 104. Anchor the 180-pixel grid at the
first science pixel of each CCD. Keep the predecessor's crop widths,
illumination rule and Gaia G 10 to 18 density count. Keep positive
densities within a factor of two of the target field.

Exclude every prior tile, every projection in [the grid record](gaia-fields.tsv),
and every earlier selection in sector order, by sky footprint as well as
detector position. In sector 104 the eligible CCDs include CCD 2, the
target CCD of the other four sectors; the sky-footprint test, never the
CCD label, decides overlap.

Before any flux, require a bracketing crop pair from `remote_crops` among
eligible grid squares, and the registration catalog ceilings of
[registration support](registration-support.md), physical-edge convention,
to reach 30 training, 30 check and five check stars per quadrant. Rank by
absolute log density ratio, then CCD, column and row. Select the first
four disjoint eligible fields per sector. Commit the candidate table,
queries with their UTC times, counts and hashes before opening light
curves. Never replace a
failed field. Fewer than four eligible fields withhold the sector.

The ceiling selects for isolated G 10 to 14 stars and so favors the
sparse end of the density window. The [retained support table](gaia-support.tsv)
shows the cost: of the four earlier fields per sector, zero met it in
sectors 12, 39 and 93, one in sector 66 and three in sector 104. Rank the same candidates with and without the ceiling and commit
both. Withhold a sector whose selected median density ratio falls below
0.75, or whose G 10 to 14 count ratio leaves a factor of two.

## Remote templates

For each field `remote_crops` chooses two crops of the field's width at
field - v and field + v on the same grid and CCD. Each crop lies at
least width + 11 pixels from the field and from the other crop in
Chebyshev distance, which leaves an 11-pixel unused gap. Shorter v comes
first, then the column axis before the row axis. Each crop is fully
illuminated and outside every exclusion above. Fit each crop with the
frozen star model, per three-hour bin, on the WCS without a separate
translation. Record the pixel and contributing source-ID intersections
between field and crops; both must be empty. The lower crop supplies
the injected kernel: each exposure takes the crop grid of its bin,
sampled at the exposure's own phase, and joins its image on the cadence
number.

Hypothesis: to first order in a smooth PSF gradient, the field's PSF is
the mean of a bracketing pair, so disagreement between the crops
measures the gradient across the field. A pair on one side cannot: in a
gradient along column plus row, the lower-left pair agrees while both
crops miss the field (tests/test_tess_remote_template.py).

Two gates call `stability` per bin with signed kernels at the bin-mean
phase of the center track. Every bin needs finite kernels and admitted
support; one gap fails the field.

1. Crop gate, before field flux: the two crops against each other on
   the full 11 by 11 aperture.
2. Field gate, after the field's star fit and before any score: the
   field B1 kernel against the lower-crop kernel on each bin's B1
   common-support mask.

Each gate requires both direction medians in [0.95, 1.05] and records
the 10th and 90th percentiles. The field gate catches what the crop gate
cannot, including a relative centroid offset between grids. Crop
agreement alone bounds nothing: identical one-pixel crop kernels agree
exactly while a field kernel at another pixel returns -1/120.

## Calibration and decision

Keep the predecessor's timing, registration, support, factorial arms,
offsets, null contrasts and injection levels. Replace only the template
rule with `inject_remote_template`. In each sector require four fields
passing both gates, every null contrast below three in absolute value,
the predecessor's injection gates at every level, and a median measured
to injection-only response of at least 0.90. A failed or missing gate
withholds the method.

## Predictions and falsifiers

These forecasts precede every Gaia query and flux read on the new fields.

0. At least four of five sectors yield four eligible fields that pass
   the density-balance rule. Hypothesis: one in five earlier fields met
   the ceiling, and three CCDs offer about 360 grid squares per sector.
   Fewer sectors refute the feasibility of the ceiling under density
   matching, and the design then withholds without measuring the method.

1. All 20 fields pass both remote gates. A failure refutes slow ePSF
   variation across a CCD at the 180-pixel scale for that sector.
2. The median template term lies in [0.95, 1.05] in every sector.
3. The primary arm satisfies every null and injection gate in all five
   sectors. Any failed gate refutes the joint prediction.
4. The median measured to injection-only ratio is at least 0.90 in
   every sector. A lower value places the loss in processing.

## Scope

A pass qualifies the remote template on non-target CCDs only. Transfer
to a target CCD needs its own prespecified check. Target recovery stays
withheld: the five target fields fall below the registration catalog
ceiling of 30 check stars, so the predecessor's five-sector recovery
gate fails before any score. A recovery design needs its own
registration rule. Sector 19 stays closed.
