# Predictions for the Gram spectrum

For d = 8192 use eight independent pseudorandom streams from NumPy
SeedSequence with the retained ANU draw of 2026-11-30 at 21:45:35 UTC,
index 28. Spawn eight children in order. In each stream normalize the
first d standard normals to unit length. Count eigenvalues strictly
above four, including multiplicity. Report all counts and the mean
fraction with its sample standard error across the eight inputs.
The retained [4096 sample](../cd-left-gram-spectrum/README.md)
suggests a mean between 0.004 and 0.008 inclusive. A mean outside
that interval refutes the prediction. A distance below 1e-8 from four,
a top quartet spread above 1e-8, a gap below 1e-8 to the next block,
or a top residual above 1e-8 invalidates the numerical classification.

Test localization separately. In dimension d = 2h take the two
subspaces (x, ±i x) with x perpendicular to 1 and the newest unit i
in dimension h. Their nonzero elements are zero divisors by Biss et al.,
Corollary 6.5. Score the largest squared projection onto either
subspace of any unit vector in the leading real four-plane. A score s
means the closest distance to the union is sqrt(1-s).
Compare with 199 Haar complex two-planes in the same stream after
the input, drawing real then imaginary h by 2 normal arrays and
orthonormalizing by complex QR. Use the complex structure given by
(x, conjugate y) represented by x + i y. Count ties against enrichment.
Predict at least four of eight scores with (1 + exceedances)/200
at most 0.05. Fewer refute this criterion. The reference calibrates
geometry, without assuming that actual eigenspaces follow Haar measure.
Check a contained plane and a perpendicular plane at dimension 32.

For the extremum, test the formula (d²+32)/12 on the recursive
witness and d on the identity. A larger value refutes the bound.
The preceding exploratory checks through 256 motivated this replay.
For the limiting measure, check the seventh-order support obstruction
independently against the first five published moments. A nonpositive
integral invalidates that witness.
