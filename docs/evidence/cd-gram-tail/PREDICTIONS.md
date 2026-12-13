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

## Complex Gaussian block

Use the first 4096 standard normal coordinates of each dimension
16384 operand before normalization as two halves of a complex vector.
This reuses the samples. It gives a diagnostic correlated with the
original estimate. For m = 2048 remove coordinate zero and divide
the remaining vector by √4096. Form the complex left matrix, omit
row and column zero, and count singular values strictly above 15/8,
2 and 17/8, dividing by m. Predict the two outer averages bracket
0.006 and their difference is below 0.02. A crossed threshold or
a wider gap refutes the prediction. For a control at m = 16 compare
two copies of the singular values with the real compressed matrix
at h = 2 after deleting labels divisible by m. Dropping the imaginary
part must fail. Check the sixteenth Wick bound below 1/1000000.

## Dense cross-checks

The 512 dense witness and a-exceptional phase controls agree on
exploration. Test the next level independently. At 1024 predict the
quartic from the Walsh basis columns exactly equals the integer
transfer. At 2048 reuse the first 2048 draws of the first 16384
stream as operand and the next 2048 as probe. Compare the 512-step
tail with the dense binary64 spectral projector on this probe.
Test absolute difference at most 0.0001. Keep the measured difference
even if this threshold fails. At low size 16 and high sizes 2,4,8
predict singular-value agreement within 1e-10 for all blocks after
removing low-zero labels and check both count inequalities with the
discarded part restored. Any discrepancy refutes the control.
