# Which part of the search changes the verdict?

A search for a deficit needs the sign before the maximum. A mask
changes the fitted temporal background as well as the available pixels.
A two-pixel crossing warrants screening. Its frequency depends on how
many tracks enter the screen.

## Order of selection on the Sector 20 cutout

At each displacement let Z be the array of standardized robust scores
over trajectories, members and their three by three pixel patches.
A low rank of max Z requires *every* path to score low. A high rank
of max(−Z) = −min Z needs just one large deficit. Both use the same
valid entries and repeat selection at every comparison position.
They test different alternatives. Reversing a standardized field also
reverses its fitted mean before division by the positive scale.

| Change in electrons per second | Rule | First group | Remaining draws |
|---|---|---:|---:|
| +0.26 | Upper rank of max Z | 3/3 | 45/45 |
| −0.26 | Lower rank of max Z | 0/3 | 0/45 |
| −0.70 | Lower rank of max Z | 0/3 | 0/45 |
| −0.26 | Upper rank of max(−Z) | 0/9 | 0/39 |
| −0.70 | Upper rank of max(−Z) | 9/9 | 38/39 |

The last miss is draw 39 at 22/1,313. The reflected blank gives
1,238/1,313. At −0.70 draw 36 gives both a positive maximum with
lower rank 1 and a deficit with upper rank 1/1,313. Taking a single
winner discards information about the opposite tail.

[Predictions and amendments](predictions.txt) fix the groups at each
step. The first three are indices 4, 20 and 36. The next pilot adds
0, 8, 16, 24, 32 and 40 after opening the original tail results.
All paths reuse the masked camera 3 CCD 4 target pixels at zero offset.
The remaining indices check the rule within one observed field.
Testing a decrement on top of unknown flux measures sensitivity
conditional on these photons. It gives neither a two-sided detection
threshold nor a source exclusion limit.

## What rescues the three misses at offset (16, 16)?

[The original experiment](../blind-s19-cross-gaps-results.md) loses all
three at 0.70. In [the crossed measurements](effects.jsonl) each binary
key switches four inputs in order from original to masked. The first
is the cleaned residual array including its support, the second the
30 fitted temporal modes, the third the variance map and the last
the pooled null mean and scale. Fill missing masked variances from
the original map for the crossed arms. Project a residual matrix R
to R − U(UᵀR) with orthonormal time columns U, zero filling holes for
the product and restoring them afterward. Each native fit uses the
corresponding planted cube. Compare each score to the same combination
on the unplanted sky to obtain the gain.

| Change from original to masked | Score | Gain |
|---|---:|---:|
| Cleaned pixels | −0.032 | +0.074 |
| Temporal modes | −1.636 | +1.103 |
| Variance | −0.041 | +0.132 |
| Normalization | +4.141 | +0.508 |
| Total before rounding | +2.432 | +1.816 |

Each coefficient averages the marginal change over all 24 switch
orders and three draws. The telescoping sum checks the decomposition.
Changing cleaned pixels alone raises the mean score by 0.136.
Normalization raises the absolute score most. Only switching modes
changes the 1% rank verdict in every combination for all three draws.
The [frozen check](fixed.jsonl) fits modes on unplanted skies and
uses original blank variance and normalization throughout. Applying
either support to the same original residual recovers all three at
1/1,777 with masked modes, zero with original modes. The blank stays
below threshold. These three selected failures identify a mechanism
on one site. Transfer needs new sites and pre-subtraction empirical
stellar profiles.

## Stellar reference on Sector 19 camera 1 CCD 4

Use the [Gaia calibration](../sky-anchors/core.py) on even 64-pixel
tiles. Compare independent 2MASS catalog positions in guarded odd
tiles to the nearest eligible image peak after projection. Count a
missing or invalid nine by nine stamp or wrong tile as infinite error.
Use inverse empirical distribution quantiles. The Gaia coordinates
include linear proper motion. The 2MASS coordinates stay at catalog
epoch. A 0.6 pixel x shift raises every test median above 0.4.

The [central selection](registration.jsonl) uses VizieR II/246/out
within two degrees of (83.677262, 34.850882), J from 7 to 13 for
neighbor checks, 8 ≤ J < 11, AAA and 000 flags and isolation beyond
five pixels. Of 36 positions, 35 have support. One stamp includes
saturation and another source has J−K = 2.871. [The diagnostics](diagnose.txt)
and [nearby Gaia sources](anchors.txt) suggest blending or optical
mismatch. Both failures remain. Full-fit medians span 0.046–0.055 px
and the 95th percentiles span 1.374–1.440 px.

The [separate annulus](annulus.jsonl) uses radii (2.1, 3] degrees,
J < 13 neighbors through 3.1 degrees and −0.2 ≤ J−K ≤ 1.2.
All 46 positions have support in the eight bins. Stars recur.
Freeze the bin 11 affine slopes and harmonic phase correction.
Update only the two intercepts by the coordinate medians of corrected
centroid minus predicted position on the training tiles in each bin.

| Model on the annulus | Median range, px | 95th percentile range, px |
|---|---:|---:|
| Bin 11 frozen | 0.050–0.268 | 0.170–0.380 |
| Translation update | 0.047–0.058 | 0.179–0.223 |
| Per-bin refit | 0.048–0.051 | 0.166–0.216 |

The two parameters restore the median criterion on these selected
stars. Association, epoch, crowding and color still limit transfer to
a faint moving source or an absolute reference frame.

## Mover screening and external coverage

[The coarse survey](../sky-anchors/RESULT.md) gives 9,839 in-chip
tracks. Select the 36 with minimum observer distance below 15 au and
nominal separation at most two pixels from a reference. Use JPL
Horizons observer 500@-95, quantities 1 and 36 at three-hour intervals
from November 27 to December 26, 2019. Convert UTC to TDB, interpolate
unwrapped right ascension and declination and project to detector
pixels. Require active support, maximum quadrature three-sigma
components below five arcseconds and maximum change below 0.25 pixel
on doubling the interpolation step. [Twenty-seven qualify](movers.json).
Nine have large formal errors. Only 2016 FO192 still approaches a
reference within two pixels. At bin 38, direct positions for it and
2010 VE253 give 1.0146 pixels, 1.0542 after adding both local formal
radii. These omit plate systematics and measure sky projection.

[The forward peak screen](veto.txt) over 12,800 retained robust peaks
in 64 cores flags 22 with 11 tracks and 153 with 38. Of the 131
additional flags, 129 have one encounter. Each of the other two has
one bin per body. [Eight translations](shifted.txt) of the new tracks
by ten pixels along one or both axes flag 140–162 after the original
exclusions. Edge support can change. These shared-data controls give
little reason to interpret single crossings as identifications.
The two original leaders follow known tracks in 190/190 bins.
The largest survivor remains 13.0924 versus 13.3091 in reverse.
The retained peak list limits the screen. The catalog remains partial.

[The archive check](geometry.txt) samples the median of the
[eight-season orbit draws](../blind-s19-ccd4/astrometry/orbits-eight.tsv.gz)
every three hours including endpoints. Columns give interval, UTC
Julian dates, sample count, smallest coordinate margin in degrees and
green/all-filter row counts. IRSA IBE ztf/products/sci returns the
[known green key](held.csv). The autumn, late and winter CSV pairs
cover (94.06, 38.50), (93.35, 38.85), (92.7, 39) degrees with SIZE
1.4, 2.8, 3.0 respectively and upper dates excluded. Each returns
headers only. A grid check of the median orbit leaves uncertainty
and archive completeness open. [SDSS recovery](../survey-transfer/RESULT.md)
uses previously opened images. Fresh green astrometry still requires
a new supported epoch and a separate observatory prediction.

## Recount and scope

Run from the repository root with Python 3.14.7.

~~~sh
PYTHON=${PYTHON:-python3}
cd docs/evidence/tess-tglc-star-model/sky-transfer
sha256sum -c records.sha256
"$PYTHON" -W error check_transfer.py | diff -u summary.txt -
~~~

[The recount](check_transfer.py) uses only json for arrays, math for
finite scores, itertools for grids and permutations, pathlib for
records and statistics for means. It checks the retained measurements.
Image generation requires the separate acquisition and computation
archive. [Cutout](cutouts.sha256) and [external input](inputs.sha256)
digests identify the inputs. The CPU reduction uses the
[registered paths](../blind_s19_cross_gaps.py) at a5e9db48f,
draw-2026-12-28T194132Z.json index 3, [search](../blind_s19_cross_search.py)
with double precision projection and two single precision accumulators
split at the largest gap, and [two workers](../survey-transfer/profile.env).
The search uses an injected Gaussian of width 0.8 pixel and empirical
normalization from the same 24 trial paths per arm.

In even and odd the columns are draw, flux, score, tail fraction and
control count. Reflect and rest0/rest1 pair original and reflected
triples. The fraction includes one for the target in numerator and
denominator and counts ties against the target. The cutoff is 0.01.
The fixed rows give draw, support bit, mode bit and triple.
[Original endpoint rows](endpoints.jsonl) retain arm, draw, offset,
path type and triple before auxiliary diagnostics. Shifted rows give
x and y, flagged peaks, single encounters, peaks with a repeated body
and maximum count per body and peak.

Survey qualification requires empty realizations of the complete
frozen search. Zero flags among n independent trials give one-sided
95% upper probability 1 − 0.05^(1/n), below 1% first at n = 299.
These reuses add zero such trials. Likewise the [two disk poles](../sky-anchors/RESULT.md)
remain indistinguishable by line-of-sight rotation. A foreground tracer
with independently known depth between the candidate planes tests
their sign. More projected velocities leave that symmetry intact.
