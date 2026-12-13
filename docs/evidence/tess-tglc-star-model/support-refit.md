# ED138 reanalysis with a detector-bounded field

The protocol in support-refit.toml at 067e529f6 and its geometry
correction at a76e9f154 precede the measured refits at a40865879.
The correction follows a failed footprint check, before scoring.
The five fields have previous measurements. The historical files
remain unavailable. A rebuilt specification cannot recover either
historical verdict.

## Replay

Run `python3 paired_fields.py --refit SECTOR` using the script path
from this directory and the raw input directory as the working directory.
Use sector 12, 39, 66, 93 or 104. The sector 39 branch checks the six
digests in sector39.py. The other sectors check the eight inputs per
field in tess-paired-inputs.tsv. The measurement uses two workers,
one BLAS thread per worker and warnings as errors. The run rebuilds
the binned flux, Gaia model, effective PSF and residuals from the tiles.
The default invocation retains the original footprint and support rules.

The four sector 93 tile origins span a 146 by 147 mosaic. The
centered 108-pixel square reaches row 2062. Setting the row offset
to four yields rows 1940 through 2047 and columns 919 through 1026.
The sky reference moves by (-19,-3) pixels relative to tile zero.
The target spans x from 15.32 to 93.28 and y from 68.64 to 72.72.
An aperture crossing the edge drops the corresponding exposure.
The original 140-pixel footprint stays excluded.

## Estimator

After the existing saturation and bleed cuts, each pixel needs a
finite current value and a finite background value on each side
between 1.5 and 3 days away. The subtraction uses the pooled median
outside a radius-three disk about the trial path at each background
time. The two sides can contribute unequal sample counts.

On the valid set V, fit image y to b + a k for the shifted median
template k. Put h = k - mean_V(k). Then a = sum_V(h (y - mean_V(y)))
/ sum_V(h^2) and b = mean_V(y) - a mean_V(k). The partial rule needs
at least 60 pixels and at least half the centered template energy
of the complete patch. Each support uses its own mean. This projection
can change with the mask when the template differs from the image.
The complete fit uses all 121 pixels.

Each of 84 offsets contributes the mean target-minus-control amplitude
over their common bins when at least 50 exist. With at least 40 offsets
the score divides their median by 1.4826 times their median absolute
deviation. The controls share pixels and target times. The contrast
has no calibrated Gaussian tail. The symmetric sensitivity retains
an offset only if its opposite also qualifies.

## Results

Han et al. (arXiv 2610.40106v1, pp. 1-2) report signal-to-noise
ratios for TICA images with per-image ePSFs and inverse-variance
weighting. This replay uses SPOC cutouts, three-hour bins, a median
template and equal weighting on paired bins. The columns measure
different quantities. Each pair below gives forward and reversed
physical time. The cut requires forward above three and absolute
reversed below three on the partial projection.

| Sector | Published S/N | Complete | Partial | Partial bins per direction | Usable controls | Outcome |
|---|---:|---:|---:|---:|---:|---|
| 12 | 9.9 | 13.9042 / 8.2507 | 16.0700 / 9.6976 | 103 | 84 | Reversal fails |
| 39 | 5.1 | 3.5211 / -0.1801 | 4.4196 / -0.8462 | 143 | 84 | Pass |
| 66 | 14.6 | 8.5101 / 1.2547 | 5.2941 / 1.3647 | 118 | 84 | Pass |
| 93 | 20.0 | -0.7436 / 1.1742 | 1.0735 / -0.8151 | 162 | 69 | Forward fails |
| 104 | 20.7 | unavailable | 1.7162 / -0.4768 | 148 | 84 | Forward fails |

The 1680 offset rows in refit-contrasts.tsv include failed comparisons.
A NaN marks inadequate support. The complete scores for 12, 39 and 66
agree with the ICRF rows of tess-paired-contrasts.tsv to within 0.0001
in both directions. Sector 104 has zero complete target bins.

Sector 93 contradicts the forecast. Its 27 negative and 42 positive
controls give 54 symmetric controls. The symmetric scores are
-0.5801 / 1.6077 complete and 1.3115 / -1.3100 partial. Both forward
contrasts still fail. The sector 12 reversal invalidates an inference
from its large forward score. The five-sector gate fails. The blind
search stays closed. The data give neither a detection nor an exclusion
of TNO-2.

## Conditional injection

A follow-up uses the sector 93 times, WCS, mask and fitted 23 by 23
templates. Start with zero residuals. At each forward position, add the
unit template on the 11 by 11 pixel aperture using bilinear interpolation
at twice the pixel sampling. Apply the same masks and temporal cleaner.
Fit the median template. Repeat with each bin's template as the injected
source. The median recovered coefficient for complete and partial
support is 1.000006 and 1.000008 for the shared template, 0.996352 and
0.997000 for per-bin templates. The largest median absolute response
of the two nearest controls across the four cases is 0.000496 rounded.
Leakage is measurable. The tests establish conditional response only.
They hold the star fit fixed and omit realistic backgrounds.

A new forecast needs to separate effects of per-bin templates,
variance weighting and calibration against held-out crowded fields.
The hourly TESS Horizons series uses UTC converted to TDB, a static
WCS and bin times as a proxy for the observer clock. The test leaves
timing and interpolation errors uncalibrated.
