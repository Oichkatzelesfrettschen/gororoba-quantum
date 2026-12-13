# Paired track controls for ED138

Run paired_fields.py from each sector directory with the eight inputs
in tess-paired-inputs.tsv. The directory name is the decimal sector
number. Use the repository Python environment and a fixed worker count.
The script checks hashes before reading data. It accepts only the
recorded cutouts. A new acquisition needs its own input register.

## Inputs and statistic

Four MAST Tesscut 84-pixel tiles supply the 140-pixel field. Their
physical origins fix the overlaps. A rectangular array can include
overscan, so the driver checks the science area before fitting.
Gaia DR3 positions come from a 0.67-degree cone. The separate row
count must equal the number of distinct designations. The Horizons
track uses the TESS observer and hourly ICRF coordinates. The ePSF fit
and the time-symmetric cleaner follow the sector 39 implementation.
Each offset has its own exclusion tube.

On bins valid for both target and offset j, take the mean amplitude
difference d_j. Require 50 such bins per offset and 40 usable offsets.
Divide median(d) by 1.4826 times median(abs(d - median(d))). The
denominator must be positive. Require a forward score above three and
an absolute time-reversed score below three. Overlapping paths share
pixels and target flux. These are descriptive cutoffs.

## Measurements

| Sector | Bins | Forward | Reverse | Decision |
|---|---:|---:|---:|---|
| 12 | 149 | 13.90416 | 8.25065 | Reanalysis fails reversal |
| 39 | 168 | 3.52109 | -0.18006 | Exploratory ICRF calibration |
| 66 | 167 | 8.51007 | 1.25471 | Both directions pass |
| 93 | 187 | excluded | excluded | Field extends past active rows |
| 104 | 189 | unavailable | unavailable | Zero paired bins |

Sector 39 uses the original driver inputs. The common-bin apparent
comparison gives 2.48877 and -0.28176. The switch in threshold outcome
keeps the blind stage closed. The table of differences contains both
conventions for sector 39 and the admitted ICRF comparisons for sectors
12 and 66. Use the forward and reverse rows separately.

The initial sector 93 reduction reveals ten persistent zero rows and
twenty more edge rows. The replay rejects this field before binning.
The sector 104 residuals are finite. Of 189 bins, 148 have temporal
neighbors on both sides. Every such forward patch has at least five
pixels without background support on one side. The reverse minimum is
six. The complete-patch rule rejects them all. A score of zero would
incorrectly imply a measurement.

The historical predictions remain unavailable. The paired comparison
cannot recover their verdict or support an exclusion of TNO-2.

Insufficient counts yield an unavailable score. A nonpositive dispersion
invalidates the statistic and stops the replay. The offsets share a
target and overlap at spacings near one pixel. Wings of the target PSF
can enter offset patches. Neither the sign nor the size of any resulting
bias follows from the overlap alone. A new calibration would need a
placebo ensemble and injected tracks with known flux.

The physical FITS table coordinates evaluate at pixel one as
CRV5P + (1 - CRP5P) CDL5P per axis. All 16 pinned tiles have reference
pixel one and unit steps on both axes. Sector 93 tile zero starts at
(900, 1937). The minimum row among the four tiles is 1936. The centered
crop starts at 1939 and ends at 2078. The first zero row at array
index 110 therefore maps to physical row 2049. The 187-bin count comes
from the initial diagnostic before footprint rejection.

The support rule counts offsets across both sides. All measured scores
use 42 on each side. A future asymmetric subset could satisfy the
numerical floor and would require a separate interpretation.
