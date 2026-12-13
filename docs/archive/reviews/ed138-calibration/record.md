# ED138 calibration review

T3 covers numerical design at 2ef8ea62c90847186cd03d7d3d206b1cdc8960a2.
The brief tests selection, registration, photometry, correlated controls,
factorial arithmetic and limits of retrospective evidence. An ambiguous
estimand, mismatched support or signal-dependent choice defeats the design.

The acting check verifies the four reference hashes and 38 acquisition
hashes. A boundary exercise accepts inclusive response and leakage
limits and rejects each strict equality at three, low response, high
leakage and 17 usable tracks. This checks design arithmetic only.

Neon high flags overlapping controls, interpolation, prior selection,
weight calibration and coordinate conventions. Overlap at eight pixels
measures near-track contamination by design. A 16-pixel diagnostic
isolates disjoint patches. Temporal signal loss enters the response.
The new fields carry prospective calibration. The known sectors remain
retrospective vetoes. The strict cuts define empirical requirements.
Shared offsets and weights preclude independent Gaussian trial counts.
The design records variance mismatch, synthetic detector translations
and registration parameters explicitly.

An exploratory 11 by 11 Gaussian of width 0.7 pixel centered on a pixel
has unit response to its own centered fit. Opposite half-pixel linear
shifts on one axis convolve its samples with (1,2,1)/4. Renormalizing
and repeating the fit yields 0.779948. The revised template uses one
interpolation on separate stars. Its real recovery remains unmeasured.

SubQ challenges retrospective selection, stellar contamination,
injection overlap, interpolation and median-only assurance. Separate
reports preserve the prospective boundary. A symmetric bright-star
sensitivity check measures contamination. Injected copies never supply
the null dispersion. Direct samples at every accepted time check the
interpolated target directions. Tail summaries expose outliers.

Muse checks observational assumptions and factorial arithmetic.
The mean absolute reversal effect now has an explicit sign criterion.
Per-exposure centroids, centered energies, saturation dilation and a
variance sensitivity check address the remaining ambiguities.
Flint reaches a free quota limit and supplies no report.
