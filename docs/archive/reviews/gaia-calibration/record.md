# Gaia calibration review

The T3 review covers the numerical image path and the catalog replay at
a73004157. The acting review precedes the independent reads. The brief
includes the protocol, changed Python, support rows and samples of
the query and grid tables. Check the full tables by replay.

The first synthetic Gaussian test expects an unbiased shift. The finite
window gives (0.23736, -0.17096) for (0.35, -0.25). The corrected test
evaluates the discrete moment and checks a separate integer shift.
Mutual matches reject ties. The batch centroid calculation shares the
same ring and nonnegative weights across registration and injection.

Neon Medium and DeepSeek identify the conditional residual sample,
trial-center omissions, clock convention and footprint checks.
Require control centers, form all five translated trials internally
and verify the header clock before subtracting BARYCORR. The table
labels observer TJD. The replay reconstructs the grid and tests every
selected hull against all 20 original 84-square tiles. The other
20 excluded translations are candidates that intersect those tiles.
Treating each entire rejected crop as observed would enlarge the veto.
The comparison uses the first science extension after the primary HDU.

Keep the three-pixel matching window and sampled path exclusions.
A new match-fraction gate or segment interpolation would change the
design. Fainter blends can bias a check centroid. Residuals describe
matched stars only. Recompute masks after flux placement. Four surviving
stars fail both the exposure check and the existing empirical template
minimum. Tests cover masked stars, additional trials and nonfinite
placement. Counts refer to complete input patches before normalization.

The broad crop gives an upper bound. Tightening its edges cannot add
stars. The two geometric checks share the catalog and WCS. Missing
motion components default to zero in propagate_catalog_positions.
The second-neighbor bound uses only witnesses with both components.
The primary arm is bin_weighted in ed138-calibration.toml. The earlier
paper citation has no role in the catalog calculation. Neither a
Poisson model of crowding nor the adequacy of the photometric controls
follows from the counts.

The replay rejects a truncated frame header before emitting data.
A fresh density reduction needs the raw responses. The stored ranks
use the recorded original counts. Below-cut rows record a stopping
decision and may also overlap. The sector order resolves overlapping
ranks before field photometry. Neither the ranking nor the calibration
result permits replacing a failed field.

HY identifies an overly broad template exception handler. Invalid
geometry and phase now propagate. Only a lack of usable stars or a
failed normalization withholds the template. Inject on the forward
track once, then evaluate reversal on the same images with the same
normal. Reinjecting on the reversed path would change the control.
Registration consumes projected positions. The separate timing check
and the historical veto remain prerequisites. The rejected sector 66
field at (797, 1858) appears in gaia-fields.tsv only. The smallest
candidate cell count is 16. The larger proposed minimum of 26 fails
in sector 12.

Muse identifies a persistent-zero omission. The regression fails before
the fix. Both registration and injection reject a pixel that stays at
zero throughout the cube. A transient zero passes. Bright-band endpoints,
motion eligibility and the sampled six-pixel exclusion have explicit
controls. Joint matching can change which stars enter training. The
hash split separates fitted values after this selection.

The smallest count per area among the 526 translated candidates times
the area of an 11-pixel disk is 108.26 (index 318). This exploratory
density comparison assumes spatial homogeneity. It gives neither a
probability of isolation nor a veto outside the 20 selected fields.
Savant times out without a report. Each reader receives the same
static source snapshot even as corrections proceed separately.

Nemotron also times out without a report. The five free selectors
cover distinct eligible models in the checked Go and Zen listings.
The direct NVIDIA routes lack verified free high-effort eligibility.
The final focused suite passes 41 tests at both worker limits. Replaying
the selected catalogs produces the same support table byte for byte.
