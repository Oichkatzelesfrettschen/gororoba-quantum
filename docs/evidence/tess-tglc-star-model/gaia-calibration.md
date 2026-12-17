# Gaia support for ED138 calibration

The [frozen design](ed138-calibration.md) fails a necessary catalog
condition at the five fixed reference frames. Each exposure needs at
least five isolated stars. All 20 selected fields yield zero under the
reference projection. The 300 injected copies lack support in this
model. The 40 null contrasts remain unmeasured. Neither count measures
a recovery rate. The historical veto stands and sector 19 stays closed.

## Field selection

[The grid](gaia-fields.tsv) records the five originals, 20 prior tile
exclusions and 526 candidate projections. The [density queries](gaia-density-queries.tsv)
retain the original count and source requests. Disjoint declination
partitions recover 34 failed full cones. Compare positive counts on
equal areas by max(n/ref, ref/n), a monotone transform of absolute log
ratio. The factor-of-two cut removes 150 fields. Detector column and
row break ties.

Independent sector rankings produce overlapping sky coverage.
Sector 39 at (1802, 1674) shares 4,566 source IDs with sector 66
at (797, 1858). Before inspecting field flux, resolve cross-sector
overlaps in parameter-file sector order. Reject intersections of projected
convex hulls against earlier selections. This implementation choice
skips ranks 1 and 5 in sector 66. Ranks 2, 3, 4 and 6 enter.
The other sectors retain ranks 1 through 4. The remaining 354 fields
fall below the selection cutoff. Keep the selected fields fixed.

## Catalog test

[The motion queries](gaia-motion-queries.tsv) enlarge each cone by
0.1 degree and include brighter neighbors through G = 18. Their
1,149,864 rows include overlapping halos. The replay checks that
each detector count at G = 10 through 18 agrees with its original
projection. It propagates angular positions to the reference time,
using zero for missing motion components. Only four fields can meet
the registration count and quadrant requirements even before paths,
masks and centroids remove matches.

[The support table](gaia-support.tsv) tests 91,219 in-crop sources
with 14 < G <= 16. The farthest second nearest source with both
motions measured lies within 1.816 pixels. At most one of the two
sources can be the candidate. A second geometric check on the same catalog counts
at least 16 finite-motion sources in every occupied candidate cell
of side seven pixels. Its diagonal is less than the forbidden
11 pixels. Either check rules out isolation.

A three-pixel match and a nonnegative 3 by 3 centroid bound the fitted
shift by four pixels per coordinate. A complete 19 by 19 patch must
therefore start with its center inside the crop. A common translation
preserves separations. This argument covers the reference projection
and translations. A different exposure distortion, missing catalog
objects or a different motion model requires a new check. The test
does not measure the sky at every cadence. A candidate with a complete
patch and a clear 11-pixel neighborhood would refute the zero count.
A revised isolation rule requires fresh fields and a new freeze.

## Replay

Fetch bytes 0 through 20159 from https://stpubdata.s3.amazonaws.com/
followed by each [frame key](gaia-frames.tsv). Save as SSSS.hdr with
four sector digits. Submit each motion query to
https://gea.esac.esa.int/tap-server/tap/sync with REQUEST=doQuery,
LANG=ADQL, FORMAT=csv and MAXREC=1000000. Save the exact query without
a trailing newline and the raw response as FIELD-KIND.adql and
FIELD-KIND.csv in that directory. A reordered or revised response
changes its digest. Recover the recorded bytes for exact replay.

Run from this directory with the catalog directory as the argument.

```sh
PYTHON=${PYTHON:-python3}
"$PYTHON" -Werror gaia_support.py "$CATALOG" > replay.tsv
diff -u gaia-support.tsv replay.tsv
```

The replay checks the recorded density query identities and reranks
the recorded counts. It reprojects the selected cones only. Compare
integer outcomes exactly across platforms. WCS floating-point distances
can differ in their last digits. The registration and injection tests
use synthetic images. Prospective photometry remains unopened.

## Scope of the image checks

Registration reports residuals conditional on the three-pixel mutual
match. This truncates the error sample. Keep the unmatched counts and
both maps. Use every sampled exposure center for both directions and
supply all additional trial centers before injection. The exclusion
uses sampled centers and makes no claim about continuous paths.
The finite centroid window shrinks fractional offsets even for an
ideal Gaussian. Unit-sum injection checks flux conservation alone.
Recompute saturation and support after injection and before scoring.
