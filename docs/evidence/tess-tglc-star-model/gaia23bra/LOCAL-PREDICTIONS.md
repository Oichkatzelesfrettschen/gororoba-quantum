# Frozen follow-up for the Gaia23bra blend

The original scores and weak image match are known. This [follow-up](LOCAL.md)
uses the same retrospective cutout and 0.20 day template. Freeze one
separable noise model from residual pixels more than 1.5 days from both
published centers. Use a pooled lag-one coefficient and a spatial
innovation covariance shrunk 20 percent toward its diagonal. Compare
the two positions with identical pixels, nuisance projection and noise.

Expect a positive nominal target but unstable attribution. For target
assignment require target minus neighbor amplitude above three formal
standard errors, target conditional score above three, absolute neighbor
conditional score below three and best positive single-source fit ahead
of the neighbor and four axial controls. Reject mixtures. Repeat at
both +/-0.005 day timing shifts, offsets of 0.05 pixel on each axis
for either source or both, with and without DR3 motion, a single PRF
grid node versus bilinear interpolation, 20 versus 80 low-background
reference frames and a kernel without the Laplacian. Require stability
also when projecting out the next two brightest field sources. Inspect
the full 21-row fit for ill conditioning. No catalog completeness claim.

Inject target, neighbor and equal mixtures at the exit cadences.
Require signed increments within 10 percent of the injected scale,
correct preference for each pure source and no unique choice for a
mixture. Test a displaced source. Require template-span coordinates
to preserve likelihood differences within 1e-7. Check adjacent-pair
projection against the discarded-norm bound and threshold three.
No probability calibration or encoding follows from these controls.
