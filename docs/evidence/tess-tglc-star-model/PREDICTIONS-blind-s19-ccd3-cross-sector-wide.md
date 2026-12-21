# Prediction: the CCD 3 core 5,7 peak in sectors 59 and 73 at any distance the sector 19 arc allows

Status: prediction, committed before any pixel of the strips below is read. The narrow record,
[PREDICTIONS-blind-s19-ccd3-cross-sector.md](PREDICTIONS-blind-s19-ccd3-cross-sector.md), stands unchanged and runs
on the same pixels; this record adds a test whose family the sector 19 data sets, in place of the search grid's
distance band and the bound-orbit speed cut.

## Why

The family census at 6f22026fd ([family-census-wide.tsv](blind-s19-ccd3/cross-sector/family-census-wide.tsv),
[family-samples-wide.tsv](blind-s19-ccd3/cross-sector/family-samples-wide.tsv)) shows the 25-day sector 19 arc
constrains distance weakly: with each distance's tangential velocity scaled to the peak's t0 sky rate, the central
track departs from the 36.3 au track by at most 0.67 px at 30 au, 1.09 px at 55 au, 1.45 px at 25 au and 4.57 px at
15 au. A body on the peak's track could therefore lie anywhere from about 25 to beyond 55 au, bound or unbound, and
the narrow band covers a small part of that range. The owner chose one fetch serving both tests (2026-12-21).

## Data

Calibrated full-frame images of the public archive, read as row strips by HTTP range through
[tess_ffi_strips.py](tess_ffi_strips.py), QUALITY 0 frames binned to 3 hours exactly as the TESScut path of
[blind_s19_cross_data.py](blind_s19_cross_data.py) bins them. The strips (one-based, inclusive) are the wide census's
extent plus 64 px of margin, clipped to the science area:

| Key | Rows | Columns |
|---|---|---|
| 59-1-4 | 1492 to 1739 | 45 to 2092 |
| 59-1-3 | 1519 to 1744 | 852 to 2092 |
| 73-1-3 | 1413 to 1810 | 45 to 2092 |
| 73-1-4 | 1286 to 1678 | 45 to 2092 |

The narrow record's boxes (sector 59 CCD 4 columns 423 to 746, rows 1595 to 1667; sector 73 CCD 3 columns 1165 to
1568, rows 1556 to 1672, each plus 64 px) lie inside the 59-1-4 and 73-1-3 strips. Before the strips are read, the
reader is calibrated against the retained TESScut cube of the CCD 4 candidate's sector 59 box: bins 100 to 103 must
agree within 1e-3 e/s wherever both are finite, and the results report the largest difference.

## Family

- Members: heliocentric two-body orbits through the peak pixel at t0 (column 1433, row 1998 of sector 19 camera 1
  CCD 3), over distances 15 to 80 au, tangential velocity within half a grid step of the peak's t0 sky rate at that
  distance, and radial velocity up to twice the local escape speed.
- Admission, set by the sector 19 data: a member enters when its sector 19 track lies within 1 px of the peak's
  track (the 36.3 au grid trial at the peak's velocity) at every bin with weight in the stage 3 score. The admitted
  distance range is measured and reported, not chosen.
- Density: the lattice rule of the cross-sector tool, every member with another within 1 px at every bin its
  coverage mask holds in each later-sector strip.
- Coverage: members whose later-sector tracks leave the strips are counted and reported as untested.

## Statistic, null and power

As in the narrow record, with its null exclusion: per-member robust scores along each track under V2k30 (S59, S73,
each normalized by the member's own null offsets), J = (S59 + S73) / sqrt(2), the maximum of J over the admitted
family, 1,000 offset realizations drawn without replacement inside each strip with offset pairs that carry a moved
member onto an unmoved member's track in both sectors redrawn, and p = (1 + count of null maxima at or above the
observed) / 1,001. A member present in one sector only scores that sector alone, J = S, and enters the maximum. The
offsets take a new seed from the QRNG ledger at launch. Injections one at a time, each into its own copy of both
strips, at 0.45, 0.68, 0.91 and 1.36 e/s along 16 members spread evenly over the admitted family's distance range.

## Predictions

- W-1 (power): at 0.91 e/s at least 12 of 16 injections reach p at or below 0.01. Against it: fewer; the family's
  larger trial factor then bounds rather than tests, and the recovery curve states the flux it needs.
- W-3 (power at discovery): at 1.36 e/s at least 12 of 16 injections reach p at or below 0.001.
- W-2 (the peak): the observed p exceeds 0.01, the noise prediction, for the reason the narrow record gives.
- Against W-2: the discovery standard of the narrow record (p at or below 0.001, both sectors positive and above
  their 95th null percentiles, point-like by the injection-interval shape rule in both).
- Between: p from 0.001 to 0.01 is a follow-up target.
- Consistency: the narrow test's member set is a subset of this family; a narrow p at or below 0.01 with a wide p
  above 0.01 is the trial factor, and both are reported.

## Limits

Distances below 15 or above 80 au, speeds above twice escape (hyperbolic excess above about 12 km/s at 36 au,
interstellar speeds among them), tangential rates more than half a grid step from the peak's, and tracks outside the
strips stay untested. Sectors 47, 60, 72 and 86, which the wide census also reaches, are left for a later record.
