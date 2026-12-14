# ED138 registration support

The [protocol](ed138-calibration.md) requires 30 distinct check stars
per sector. All five catalog ceilings fall below 30. Unique mutual
matching consumes at most one candidate per match. Image, saturation,
path and quadrant cuts can only remove candidates. The retrospective
registration gate therefore fails before any revised track score.
The joint prediction fails regardless of new-field performance.

| Sector | Physical edge training | Physical edge check | Center edge check | Relaxed check |
|---|---:|---:|---:|---:|
| 12 | 16 | 20 | 20 | 20 |
| 39 | 31 | 28 | 28 | 28 |
| 66 | 29 | 29 | 28 | 29 |
| 93 | 22 | 15 | 15 | 15 |
| 104 | 43 | 25 | 24 | 25 |

Run registration_support.py SECTOR with the same working directories
as [the bounded refit](support-refit.md). The script checks the 38 raw
digests across the five calls. The [counts and split IDs](registration-support.tsv)
use the original zero-based crop WCS before translation. Quadrants
increase first by column and then by row. The low bit of the final
SHA-256 byte assigns each decimal Gaia ID to training (even) or check
(odd). The neighbor search includes finite-motion stars through G 14,
including stars brighter than G 10. Including missing-motion neighbors
could reduce the ceiling further.

The physical edge lies half a pixel beyond the outermost pixel center.
A four-pixel clearance therefore admits coordinates from 3.5 through
width minus 4.5. The center convention takes four pixels from the
outermost center. Both propagate coordinates to the median accepted
exposure epoch. The sensitivity check uses the physical edge, a 3.99
pixel isolation radius and the midpoint of the first and last times.
All three checks share inputs. The catalog calculation uses TIME minus
TIMECORR for epoch propagation. It does not certify direct exposure
ephemerides or supply a registered track.

The [replay](registration-replay.tsv) compares the ten partial scores
from paired_fields.py --refit to the median of finite paired differences
divided by 1.4826 times their median absolute deviation in
refit-contrasts.tsv. Each difference stays within 0.0001. The run uses
Python 3.14.7, Astropy 8.0.3, NumPy 2.5.4 and SciPy 1.18.1, two workers
and one BLAS thread per worker. These scores belong to the previous
estimator. The four-arm fits have synthetic tests only. The new-field
nulls and injection responses remain unmeasured. The original forecast
files remain unavailable. The blind search stays closed.

The bound uses the nominal crop before registration. A translated
footprint changes the candidate set. In particular, sector 66 falls
one check star short. The present counts do not bound a different
footprint. The four-arm routines apply a supplied mask to one cube.
A prospective injection run still needs paired masks, rejection reasons,
direct timing checks and a frozen field inventory. Reserve pair exclusions
for the prespecified Gaia sensitivity analysis. The fifth score measures
sensitivity to bin-specific variances on the primary support.
