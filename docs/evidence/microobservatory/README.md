# Differential photometry with MicroObservatory

## Where the measurement belongs

A single image measures spatial structure. A transit needs a time series with a
baseline on both sides. The [survey analysis](../tess-tglc-star-model/survey-response/RESULT.md)
asks whether a source follows a moving track. Here the stars share a moving
detector frame. A stellar flux ratio needs all three stars in the same exposure.
The aperture and local sky calculation in `tess.archive_photometry.aperture`
applies to both. Its finite-pixel check alone admits clipped counts.
`tess.warp_controls.photometry` uses a different radius, mask and variance model
for PS1. A PS1 zero point has no role in a within-frame ratio.

The transit comparison in gororoba-open at 1a2323d7e
(`experiments/identifiability/transit-history.txt`) holds out 182 hosts
among 896 current rows. Its linear and hinge losses are 0.166552 and
0.167467. The reported paired interval spans zero. That test concerns catalog
selection and radius prediction. The rows supply neither a nightly error
model nor a transit recovery rate. A shared FITS extension also says little
about the observable. [SALSA](https://salsa.oso.chalmers.se/about) measures
neutral hydrogen near 1420 MHz. The optical image axes here both measure position.

## Acquisition and limits

The [CfA overview](https://mo-www.cfa.harvard.edu/OWN/pdf/MicroObservatory_Overview.pdf)
describes five six-inch reflectors, sites in Massachusetts, Arizona and Chile,
and 650 by 500 pixel images. The [target menu](https://mo-www.cfa.harvard.edu/cgi-bin/OWN/Own.pl)
sets actual availability. Choose a listed object, camera, recommended exposure
and filter. A submitted email request enters the overnight queue. Weather and
target visibility limit delivery. Save FITS promptly. The overview gives three
weeks and the [directory description](https://mo-www.cfa.harvard.edu/OWN/) gives
30 days. Use GIF for display, and register separate red, green and blue images
on common stars before combining. Color frames do not supply a spectrum.

For an extended object, measure a width of n pixels at calibrated scale s
arcseconds per pixel. The angular width is θ = nsπ/648000 radians since
180 degrees spans π radians. A transverse segment at distance D from its
midpoint spans 2D tan(θ/2), approximately Dθ with relative correction θ²/12.
A nominal horizontal field of 1 degree gives 3600/650 = 5.54 arcseconds
per pixel. Half a degree gives 2.77 under the same assumption.
Check the actual plate solution. The 2017 Cecilia main camera header
IM_SCALE gives 5.21, or 0.941 degrees across 650 columns.

[NASA checkout](https://science.nasa.gov/citizen-science/exoplanet-watch/how-to-contribute/data-checkout/)
describes ten years of DIY Planet Search data and requires an email with a
waiting period. The [EXOTIC release data](https://github.com/rzellem/EXOTIC_sampledata/releases/tag/1.0.0)
allow offline analysis directly. Fowler et al. ([2007.13381v2](https://arxiv.org/abs/2007.13381v2))
report 43 complete transits and a pulsating field star. That finding motivates
a comparison check. It does not identify either selected comparison as variable.
