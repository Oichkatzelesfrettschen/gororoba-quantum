# ED138 remote-template calibration

**Design only. Target recovery and the blind search stay closed.**
This protocol succeeds the [ED138 calibration protocol](ed138-calibration.md)
for prospective field calibration. The [parameters](remote-template-calibration.toml)
freeze before any Gaia query on the new fields. The predecessor keeps
its bytes and its digest.

## Why the template changes

[Gaia calibration support](gaia-calibration.md) finds zero isolated
template stars in all 20 selected fields. The second nearest source
lies within 1.816 pixels of every candidate, against an 11-pixel veto.
Density-matched fields in these sectors share that crowding, so an
isolated-star template cannot exist there.

The vendored star model already fits every Gaia star jointly in each
exposure. One shared ePSF grid is fitted per exposure, with positions
and flux ratios fixed by Gaia. A simultaneous fit alone therefore
repeats the model that failed the control. This protocol changes only
where the injected shape comes from. Each field takes its template
from an ePSF fitted on a disjoint crop of the same CCD and exposure.
The injected shape then stays independent of the field fit under test,
and no isolated star is required.

## Response decomposition

The common-support amplitude is linear in the data. Its centered
template h sums to zero on the masked pixels. A noiseless injection of
a unit-sum kernel k therefore returns sum(h k) / sum(h h) per unit
flux, whatever the intercept. `cross_response` in
gororoba_quantum/tess/remote_template.py computes this value from the
two kernels alone, before any flux is read. It isolates template
mismatch from processing loss. The measured injection response divided
by this prediction estimates the loss from temporal background
subtraction, masks and star residuals.

## Fields

Use the other three CCDs of camera 1. The target CCD is 2 in sectors
12, 39, 66 and 93 and 3 in sector 104. Keep the predecessor's
180-pixel grid, crop widths, illumination rule and Gaia G 10 to 18 density
count. Keep positive densities within a factor of two of the target
field. Before any flux, require the registration catalog ceilings of
[registration support](registration-support.md) to reach 30 training,
30 check and five check stars per quadrant. Rank by absolute log density
ratio, then CCD, column and row. Select the first four disjoint eligible
fields per sector. Commit the candidate table, queries, counts and hashes
before opening light curves. Never replace a failed field.

The ceiling requirement favors the sparser end of the density window.
Report the selected density ratios beside the target values.

## Remote templates

For each field choose two crops with `remote_crops`: same width,
mutually disjoint and at least 11 pixels from the field and each other
in Chebyshev distance. Candidates come from the same 180-pixel grid on
the same CCD, fully illuminated and outside every prior tile and selected
field. Fit each crop with the frozen star model in every accepted exposure.
Crop 1 supplies the injected kernel and crop 2 the stability check.

Sample each grid at the injected source's subpixel phase with the fit's
own convention, node 11 + 2 (d - phase). Floor negative samples at zero
and normalize to unit sum. Before any injection, require the median
cross responses between crops 1 and 2, in both directions over common
valid exposures, to lie in [0.95, 1.05]. A failed check fails the field.
This leaves half of the response band for processing loss.

## Calibration and decision

Keep the predecessor's timing, registration, support, factorial arms,
offsets, null contrasts and injection levels. Replace only the template
rule with `inject_remote_template`. Record for each track the predicted
cross response of the field's B1 grid to the injected kernel beside the
measured response. Require in each sector four stable fields, every
null contrast below three in absolute value, and the predecessor's
injection gates at every level. A failed or missing gate withholds
the method.

## Predictions and falsifiers

These forecasts precede every Gaia query and flux read on the new fields.

1. Remote stability passes in at least 18 of the 20 fields. Fewer
   refutes slow ePSF variation across a CCD at the 180-pixel scale.
2. The median predicted cross response lies in [0.95, 1.05] in every
   sector. A sector outside refutes template transfer from crop to field.
3. The primary arm satisfies every null and injection gate in all five
   sectors. Any failed gate refutes the joint prediction.
4. The ratio of measured to predicted response stays at or above 0.90
   per sector. A lower median places the loss in processing, not template
   shape.

## Scope

Target recovery stays withheld. The five target fields fall below the
registration catalog ceiling of 30 check stars, so the predecessor's
five-sector recovery gate fails before any score. A prospective pass
qualifies the remote template for a separately registered recovery
design with its own registration rule. Sector 19 stays closed.
