# Paired path support review

T3 covers hard numerical work and observational interpretation. The
local review checks the time intersection at the 49/50-bin and 39/40-
comparison boundaries. An offset-specific missing exposure changes
the naive difference of means in the test fixture. Pairing removes it.
Disjoint valid halves yield zero usable bins. A constant difference
distribution fails the dispersion check. The raw detector gate rejects
the sector 93 origin before fitting. A separate patch test preserves
the source cube and rejects persistent loss on either side.

Neon high times out without a report on 1e682903a. The Sonnet high
fallback checks the statistic and requests explicit trajectory and
footprint guards, a parsed count check and broader coverage. The driver
checks projected coverage before reducing the coordinate arrays. The
parsed catalog length and number of distinct designations both equal
the independent count. Degenerate dispersion raises an error and
insufficient support returns an unavailable score. The offsets can
share PSF wings and temporal noise. The data do not establish a bias
direction or a Gaussian significance level.

The pinned formatter, linter and type checker pass. The three TESS
test modules pass 317 tests with warnings fatal. The raw replay checks
32 hashes, excludes sector 93 and reproduces every accepted field's
binned times, images, masks and WCS. The contrast replay on saved
amplitude arrays matches both directions in sectors 12 and 66 and
returns unavailable in sector 104. These checks reuse the fitted
amplitudes. The final driver has no independent second full fit.

The subsequent Muse reading raises the tile reference convention,
one-sided support, direction completeness and the excluded bin count.
The final driver evaluates the physical reference, checks both direction
labels in order and rejects an incomplete pair. All sixteen headers give
unit increments and reference pixel one. The retained field decision
agrees with the persistent zero band. The field note identifies the
earlier bin count, source assumptions and actual offsets per side.

The hosted fixes extract the reader and dispatch independent bin slices
in order. The first replay imports a scratch driver, so it cannot test
the new reader. A second run checks the driver's resolved path and
reader module before loading the four sectors. Two workers reproduce
the accepted binned arrays and WCS exactly and exclude sector 93.
The three test modules now pass 318 tests, including transient saturation.
