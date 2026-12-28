# Bright and orbit controls

The 4.0 factor is 3.64 electrons per second. It gives 17 robust path hits
and 10 raw hits for empirical stars among 43 threshold exceedances.
Extend the opened grid to 32 times 0.91. Switch from the robust peak to
the raw location when the raw maximum exceeds 10 in the local bank.
Keep the fixed one-pixel root mean square radius and require 95% of the
192 scheduled bright paths. This exploratory threshold has seen the
lower fluxes. Compare the same unplanted maximum across placements.

Use catalog elements at K2669 as two-body initial conditions. Test Lambert
against the propagated endpoints and Gauss against an intermediate
withheld epoch using the first, middle and last Sector 19 bins. Predict
Lambert errors below 0.001 pixel and a larger Gauss error on a short arc.
Use simultaneous geometric lines of sight throughout this solver control.
Compare the propagated covariance of a 1e-6 au isotropic endpoint
perturbation with central differences, within 1% in Frobenius norm.
These controlled perturbations do not measure catalog errors.

For a spatial control use 16 fixed 64-square cutouts of CCD 4 at
256 + 512 k on each axis. Predict smaller last-day median absolute
deviation after fitting eight smooth spatial modes outside a central
track strip. Reject median stacking unless its injected center beats
the largest of nine reverse shifts more often than mean stacking.
Use a 3.64 e/s source over bins 64 through 95. This tests a different
detector from the original CCD 3 ramp diagnosis.

For an opened-data stress test, forecast the 2025 season from earlier
CCD 4 photometry, removing reference keys that overlap the test fold.
Test both separate band means and a common mean. Compare diagonal
weights with a sensitivity model using 0.1 within-key correlation.
Reject transfer for missing band support or higher held-out squared
error. Keep this photometric test distinct from centroid prediction.
