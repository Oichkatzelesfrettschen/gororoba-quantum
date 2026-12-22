# Supplementary prediction for the full T4 set: 2-adic lag distortion (written 2026-12-22T03:47:27.592Z, before any t4-full score is read)

This record adds a mechanism prediction beside AMENDMENT-T4-full.md and ERRATUM-T4-full.md. It changes none of their thresholds or verdict rules.

Mechanism (exact): for an XOR shuffle, |(p XOR q) - (p XOR q')|_2 = |q - q'|_2. A unit shuffle preserves the 2-adic distance between bins, not their time lag. Time reversal (unit 127 at 140 bins, lag-preserving up to the dead bins) is the exception in the family.

Model (computed before this record, separable noise covariance from the measured autocorrelation; scratch run R3 of the design agent):
- Unsigned realization null widths on moving tracks are 0.87 to 0.93 of the forward width for units 9 to 121.
- They are 0.999 for unit 127.

Prediction:
- With narrower unit nulls than the reversed pass, a unit's core maximum falls below the reversed maximum more often than not.
- So the unsigned family mean of k_c/4 over the 56 fresh cores is above 0.5.
- A mean of 0.594 or more fails AMENDMENT-T4-full.md's hold band on the high side, and this mechanism is the named cause.
- The same direction holds per unit, with no unit's fraction across cores below 0.5 by more than 2 sd (sd sqrt(0.25/56) = 0.067).

Against: an unsigned family mean at or below 0.5, or a unit whose cross-core fraction is below 0.366.
The signed family is not predicted here. Its pilot prediction failed (0.562 against 0.75), and its width model (0.18 to 0.43) shares the autocorrelation input with the measured cancellation, so it is not an independent line.
