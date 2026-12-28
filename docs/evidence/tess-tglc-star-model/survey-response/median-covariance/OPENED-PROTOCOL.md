# Finite source transfer through fixed TESS median subtraction

Freeze before scoring new lanes. The prior covariance experiment
changed the background to a linear mean so it could propagate the
source exactly. Hold the temporal, frame, row and column median
reduction fixed here, including its existing pixel weights, Gaussian
filter and per-exposure Huber normalization. Compare the original
median score against two finite-template GLS scores. The two GLS
lanes have identical observations, templates and covariance diagonals.
They differ only in their off-diagonal covariance.

Use the locally retained 10-minute and 200-second cohorts. Both sets
of validation sectors have been opened in previous experiments.
Treat this test as a matched diagnostic. Use the lowest-numbered
10-minute calibration sector, 27, as a template donor and remove it
from the calibration roster, leaving 19 sectors and six comparison
sectors. For 200-second data use sector 58, the first sector from
the archived validation cohort disjoint from the 26 training and
nine comparison sectors. No discovery or provider acquisition runs.

For every eight-motion phase grid, run four separate 10.4 e-/s
integer-centered synthetic sources through the actual fixed median
reduction on the four donor tiles. Use origins (26,26), (26,37),
(37,26), (37,37), assigned by increasing tile column. Apply the
science sector's sampled trajectory phase to the donor exposures
in order. Form the exact difference between reduced donor images
with and without each finite source. Measure that difference through
the fixed unplanted local matched-aperture weights, divide by flux,
and take the median of the four exposure response vectors. Use this
dimensionless response as a time-dependent factor on the science
template's square-root weight. Keep signed response values. Reference
donors and phases use no knowledge of the evaluated source or sky
pixel values. The response is exact for the donor finite difference
and an empirical template for the evaluated scene.

Use the sealed median Huber score divided by square-root precision as
the observation. Estimate the 48 by 48 covariance on 36 guard tracks
per motion, using the existing diagonal floor, winsorization, and
75% shrinkage toward the diagonal. Share the same matrix diagonals
in the two GLS lanes. Re-fit the median reduction, score maps, and
covariance on every injected cube. Measure the actual finite source
transfer on the target as a diagnostic only, using its unplanted
aperture weights. Verify the aperture transfer via independent
convolution and verify dense versus whitened GLS on synthetic controls.

Use the common 8,192-trial moving bank, finite support and 2-pixel
RMS localization. Use four tiles, 48 exposures, three motions and
fluxes 2.6, 5.2 and 10.4 e-/s. Calibrate each model separately with
the conservative nominal 5% upper sector rank before scoring either
validation set. Use 26 and 100 e-/s bright controls on the first
tile with the (12,12) motion. Record both cutoff and competitor
margins, false flags and sector-paired recoveries. Predict that full
covariance increases 10.4 e-/s recovery relative to finite diagonal
scoring on the 10-minute cohort without adding flags. A tie, lower
recovery, or extra flags refutes that prediction on this diagnostic.
Report the second cohort independently.

Use two ordered scoring processes, one BLAS/OpenMP thread per
process, a 1 GiB scope and a 240-second cap per stage. The previous
record scored its cohorts in seconds. Donor reprocessing adds
bounded same-size cube reductions and uses retained inputs only.
