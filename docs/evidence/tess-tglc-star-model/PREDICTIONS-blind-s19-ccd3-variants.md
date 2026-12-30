# Prediction record: background variants on a fresh CCD (sector 19 camera 1 CCD 3)

Written before any pass on camera 1 CCD 3 and before the code that runs it. The CCD 4 records keep their bytes. The
CCD 4 stage 3 results ([blind-s19-ccd-stage3-results.md](blind-s19-ccd-stage3-results.md)) leave three questions this
record tests on data no pass has seen: whether a background with fewer temporal modes keeps slow bodies, whether
per-distance-shell thresholds admit them at the same false-alarm rate, and whether a shape step rejects the null tail.

## Data

Sector 19 camera 1 CCD 3, 30-minute FFIs from MAST, binned, star-modelled and mosaicked by the CCD 4 commands of
`blind_search_ccd.py` (`bin`, `tiles`, `residual --gpu`, `mosaic`) with the same constants, 64 cores. The GPU
star fit logs the minimum rank margin over its tile-bins; a tile-bin under the rank verdict's limit is reported, not
dropped silently.

## Variants

Four backgrounds through `stage3_background`, everything else the stage 3 detector:

- V2k30: the CCD 4 stage 3 background (window residual less 30 temporal modes), the incumbent.
- V4: window residual with a 3-day window, less the column median and a 15-pixel box median
  ([background-selection-results.md](background-selection-results.md)).
- V4k3 and V4k10: V4 less its top 3 or 10 temporal modes.

## Shells and thresholds

The track grid keeps its 14 distances, 30 times 1.1^k au for k = 0 to 13. Four shells: S1 = 30 and 33 au; S2 = 36.3
to 48.3 au; S3 = 53.1 to 70.7 au; S4 = 77.8 to 103.6 au. The fused kernel keeps, for each pixel, the best normalized
score within each shell. A variant's shell threshold R_s is the largest reversed per-shell maximum over the 64 cores;
its single threshold R is the largest of its four R_s. The empirical null draws its tracks with a new seed taken from
the QRNG ledger at launch and cited by draw file and index.

## Flux grid

Factors 1, 1.5, 2 and 3 of the photometric unit 0.91 e/s (2010 WD81's median amplitude on its own track in the CCD 4
cube) crossed with 33, 45, 60 and 80 au, 16 tracks per cell on the `FLUX_OFFSETS` positions, zero velocity about the
reflex track. A track is recovered when a forward snr peak within 2 px of its t0 position clears the threshold of the
shell that holds its distance.

## Selection rule

A challenger replaces V2k30 when its recovered count over the factor 1, 1.5 and 2 cells (192 tracks), each under its own
shell thresholds, exceeds V2k30's by at least 10 tracks. Otherwise V2k30 stays.

## Shape step

The width fit of [blind_s19_shape.py](blind_s19_shape.py) runs on every reversed per-core maximum and every recovered
grid track of each variant. A peak with sigma above 0.69 px is marked null-like. The step is reported here and admits
or rejects nothing under this record.

## Predictions

- V-1 (shells): for every variant R_S4 lies at least 0.5 below R_S1 (CCD 4 under V2k30: 7.01 against 5.3 to 6.3).
  Against it: R_S4 within 0.5 of R_S1 for V2k30, which means the CCD 4 fall came from that CCD's structure.
- V-2 (slow bodies): V4k3 or V4k10 recovers more factor-1 tracks at 80 au than V2k30. Against it: V2k30 at or above
  both, which means temporal modes do not cost slow bodies at this flux.
- V-3 (mechanism): the median forced amplitude of 80 au copies divided by that of 33 au copies is at least 0.1 higher
  under V4 than under V2k30, which places the completeness fall in the temporal modes; within 0.1 places it in the window
  median, which both share.
- V-4 (per-shell gain): under V2k30, shell thresholds recover at least 3 more of the 80 au factor-1 tracks than the
  single threshold R.
- V-5 (shape): for every variant the shape step marks 35 to 65 percent of reversed maxima and at most 15 percent of
  recovered grid tracks null-like (CCD 4: 52 and 11 percent).
- Discovery standard: an uncatalogued forward peak above its shell threshold stays a candidate; a claim needs a second
  sector, as for CCD 4.
