# Gram tail measurements by matrix-free quadrature

Test the phased Walsh product against every pair of basis elements
through dimension 32 and against integer dense products through 256.
A dropped output phase must fail. Test against the retained eight
dimension 8192 operands with counts 56, 48, 72, 56, 68, 56, 40, 48.
Predict that the average of the probe estimates differs from the
retained mean by less than 0.002. A larger error invalidates the pilot.

For each d in 16384, 32768 and 65536, use eight new sphere operands,
one independent uniform probe per operand, and 512 skew Lanczos steps.
Use ANU draw 2026-11-30T214535Z index 29. Spawn children in order,
eight for the calibration probes and eight per dimension in increasing
order. Draw the operand before the probe on the new streams.
Average the spectral weights corresponding to Gram values strictly
above four. Record the sample standard error across operand-probe
pairs. Compare the nested 256-step estimate. Predict each full mean
in [0.004,0.009] and absolute mean drift below 0.001.
These tests are finite estimates. They cannot certify a limiting decimal.

For the recursive unit witnesses predict the quartic (d²+32)/12
at every power of two from 512 through 131072. Check integer
multiplication and compare the unnormalized fourth powers against
the formula. A discrepancy invalidates the extension.

## Extension beyond 65536

The first three means lie inside the prediction interval. The peak
process RSS at 65536 is 92600 KiB. On new child streams 32 through
63, repeat the unchanged eight-pair procedure at each successive power
of two from 131072 through 1048576. Apply the same interval and drift
tests independently to each dimension. Keep the original streams.
