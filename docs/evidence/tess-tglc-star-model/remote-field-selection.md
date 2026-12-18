# Remote-template field selection

[The remote-template design](remote-template-calibration.md) fixes the
selection rules. The computation choices it leaves open were frozen at
commit 1d18102d2, before the first Gaia query on a new CCD; the candidate
table, its score and the decision follow.

**Consequences for the decision.** The design requires four fields
passing both gates in each sector, and "a failed or missing gate
withholds the method". Sector 93 yields three eligible fields, so its
gates are missing and five-sector qualification is unattainable under the
frozen design. The 16 fields keep their power to refute: a failed gate
or template term in any of them refutes predictions 1, 2 or 4 as stated,
while a pass in all of them leaves the five-sector predicates unmet.
Whether to spend the photometry stage on that refutation test is the
owner's decision.

## Computation

[remote_field_selection.py](remote_field_selection.py) runs in three steps,
and an audit, each from one working directory that keeps every raw
response beside an atomic receipt of its query digest, response digest and
UTC time:

1. `headers` reads the first 20160 bytes of the 20 camera 1 frames at the
   cadence of each retained target frame in [the frame record](gaia-frames.tsv),
   the same file name with the CCD changed, and fails when a retained header
   changes digest. Each header supplies the WCS and the observer epoch,
   mid-exposure minus BARYCORR, with the clock and quality checks of
   [gaia_support.py](gaia_support.py).
2. `validate` compares the density count below with the retained
   projection counts of [the grid record](gaia-fields.tsv).
3. `select` runs the ranking of the design and prints the candidate table.
   It refuses to start until `validate` has passed on the same selector
   and grid record.
4. `audit` names the exclusion behind every sky overlap and replays the
   walk with the hulls of withheld sectors removed.

**Density count.** The design keeps the predecessor's quantity, the number
of Gaia DR3 sources with G from 10 to 18 whose catalog positions fall
inside the half-open square through the frame WCS. The predecessor
computed it by projecting every row of a cone; this record computes it as
one ADQL `COUNT` over a sky polygon with eight vertices per square edge,
traced through the same WCS (a straight-segment polygon in place of the
WCS edge, so the two can differ by a star on the boundary). Reference and candidates use the polygon
count alike. The change saves about 1800 full row downloads.

**Validation, before any candidate query.** The polygon count runs on the
five target squares and on every density cone of the grid record whose
index is a multiple of 25 (22 squares), all spent. The method stands if
the largest relative difference from the recorded count is at most 0.005.
Prediction: at most 0.001, since a 17-pixel polygon segment departs from
the WCS edge by far less than a pixel. A failure returns the selection to
the predecessor's cone rows and `detector_count`, with no other change.
All 27 squares lie on the target CCDs; agreement on the other CCDs rests on
the same code path, not on a measurement there.

**Exclusions.** Every exclusion is a convex hull on the predecessor's common
tangent plane: the 551 projections and 20 prior tiles of the grid record in
each sector's target frame, every selected field, and both crops of every
selected field. Crops of one field may not overlap any field or crop
selected before it, in any sector. A square that leaves the tangent plane
stops the run.

**Registration ceilings.** A G at most 14 cone, 0.1 degree wider than the
square's farthest corner, supplies the stars; its `COUNT` must equal its
rows. The margin, about 17 pixels at 21 arcseconds per pixel, covers the
4-pixel neighbor search and the motion of any star slower than about 26
arcseconds per year over the 10.4 years from J2016 to sector 104.
`registration_counts` runs on positions propagated to the frame
epoch, with the physical edge (`edge = 3.5`, coordinates 3.5 through width
minus 4.5). The same computation on the five target squares gives a
consistency check against the physical-edge check ceilings of
[registration support](registration-support.md) (20, 28, 29, 15, 25),
which used crop WCS and the median exposure epoch; a difference above two
stars is reported and changes nothing.

**Order.** Candidates in the density window rank by the exact ratio
max(n, ref) / min(n, ref), then CCD, column and row. A walk takes each
candidate in order: sky overlap, a bracketing crop pair from
`remote_crops` among clear grid squares of its CCD, then the ceiling. The
first four fields that pass are selected. A second walk without the ceiling
runs on its own exclusion set and records its decisions beside the first.
The archive sees at most four concurrent queries (`GOROROBA_WORKERS=4`).

Three readings of the design hold in the code as frozen. Crops come from
every clear, illuminated square of the field's CCD, inside or outside the
density window. The balance rule applies to the sector medians, so a single
field may sit outside a factor of two (sector 66 field 4/765/721 has a
G 10 to 14 ratio of 0.470) while its sector passes. The rank column numbers
the whole density window, and the bracket test runs in walk order. A
bracket filter applied before ranking would pass the same candidates to
the walk, which applies the crop exclusions against earlier picks in
either reading, so both select the same fields.

## Outcome

Measured on 2026-12-18 UTC with the selector of commit 1d18102d2 (the
freeze; `headers` and `validate` ran from a main checkout holding the
selector's frozen bytes, sha256 ecff3d0909c4249f331dcc7d1d69c0939185e7ef99a47273323ee84f52cbf3f7), Gaia DR3
through the ESA synchronous TAP service, on the compute workstation with
Python 3.14.7 and four archive workers. No light curve or pixel flux was
read. The tables in this directory carry every number below:
[frames](remote-field-frames.tsv) (20 header digests),
[validation](remote-field-validation.tsv), [summary](remote-field-summary.tsv),
[candidates](remote-field-candidates.tsv) (1013 ranked squares with both
walks' decisions) and [queries](remote-field-queries.tsv) (2033 queries with
UTC time and the SHA-256 of the ADQL and of the response). The ADQL text
follows from the script and the frame headers. The raw responses, 41 MB,
sit in one 7.9 MB archive (sha256
450e3c149c1990db678457a1e82485528404885d506cee0de2383528e3b2ee81) outside
the repository; Gaia DR3 is a fixed release, so a rerun of the recorded
queries regenerates them, and the response digests verify the rerun.

**Validation.** The largest relative difference over the 27 spent squares
is 0.000050: three squares differ by one star, the rest agree exactly. The
prediction (at most 0.001) holds and the polygon count stands.

**Ceiling consistency.** The selector writes the five target-square
counts to [the summary](remote-field-summary.tsv), and the comparison with
[registration support](registration-support.md) is read from it; they
agree exactly, so no difference arises to report:
training 16, 31, 29, 22, 43 and check 20, 28, 29, 15, 25.

| Sector | Window | Selected | Without ceiling | Median density ratio | Median G 10 to 14 ratio | Verdict |
|---|---:|---:|---:|---:|---:|---|
| 12 | 132 | 4 | 4 | 0.978 | 0.590 | selected |
| 39 | 212 | 4 | 4 | 0.967 | 0.715 | selected |
| 66 | 274 | 4 | 4 | 1.000 | 0.846 | selected |
| 93 | 249 | 3 | 4 | 0.671 | 0.605 | withheld, incomplete |
| 104 | 146 | 4 | 4 | 0.755 | 0.773 | selected |

The 16 selected fields, as CCD/column/row with their crop pairs:

| Sector | Field | Low crop | High crop | Train | Check | Check per quadrant |
|---|---|---|---|---:|---:|---|
| 12 | 3/45/1441 | 45/1261 | 45/1621 | 38 | 36 | 9, 11, 10, 6 |
| 12 | 3/765/541 | 585/541 | 945/541 | 53 | 55 | 15, 10, 11, 19 |
| 12 | 3/405/181 | 225/181 | 585/181 | 44 | 50 | 11, 10, 16, 13 |
| 12 | 3/1665/1801 | 1485/1801 | 1845/1801 | 32 | 37 | 6, 8, 13, 10 |
| 39 | 4/585/1621 | 405/1621 | 765/1621 | 41 | 48 | 10, 11, 15, 12 |
| 39 | 1/945/1261 | 765/1261 | 1125/1261 | 42 | 43 | 16, 8, 13, 6 |
| 39 | 4/405/1261 | 225/1261 | 585/1261 | 41 | 54 | 13, 12, 11, 18 |
| 39 | 4/45/1261 | 45/1081 | 45/1441 | 56 | 41 | 9, 11, 12, 9 |
| 66 | 4/765/721 | 765/541 | 765/901 | 53 | 66 | 16, 13, 21, 16 |
| 66 | 1/1305/1 | 1125/1 | 1485/1 | 30 | 34 | 9, 8, 8, 9 |
| 66 | 1/45/901 | 45/721 | 45/1081 | 36 | 35 | 10, 10, 8, 7 |
| 66 | 4/1485/1 | 1305/1 | 1665/1 | 44 | 39 | 12, 10, 5, 12 |
| 104 | 4/1665/1801 | 1485/1801 | 1845/1801 | 39 | 53 | 18, 11, 9, 15 |
| 104 | 1/225/1801 | 45/1801 | 405/1801 | 44 | 41 | 9, 11, 7, 14 |
| 104 | 1/225/1621 | 45/1621 | 405/1621 | 48 | 56 | 11, 16, 11, 18 |
| 104 | 1/585/1621 | 585/1441 | 585/1801 | 46 | 44 | 6, 13, 9, 16 |

**Prediction 0 holds**, at its threshold: four of five sectors yield four
eligible fields that pass the density balance. Sector 104 passes the
median density floor of 0.75 by 0.0046 (123/163 = 0.754601).

**Sector 93 withholds.** Its walk exhausts all 249 window squares: 166
overlap an exclusion, 62 fail the ceiling, 18 lack a bracketing pair and
3 pass. Its target square is the sparsest (12976 sources at G 10 to 18,
562 at G 10 to 14), so squares near its density hold few isolated bright
stars; the three that pass sit at density ratios 0.79, 0.67 and 0.61.
[The density table](remote-field-density.tsv) holds the count of every
one of the 1815 new squares, inside and outside the windows.
Overlaps run 1, 2, 12, 166 and 81 in sectors 12, 39, 66, 93 and 104.
[The overlap census](remote-field-overlaps.tsv) names, for every overlap
square, each source whose hull met it at its turn. In sector 93 other
sectors' sky accounts for 164 of 166: retained
projections of sector 12 alone (47), of sectors 12 and 39 (31), of sector
104 (39) and of sector 39 (1), and the fields and crops selected earlier
in sectors 12, 39 and 66 (46); two hit sector 93's own picks. Sector 93
revisits sky the other four sectors already spent. The 118 overlaps with
retained grids hold in any sector order; the 46 with earlier sectors'
picks follow from the frozen order 12, 39, 66, 93, 104, so with three
fields found, the withhold depends on that order. [The replay](remote-field-replay.tsv)
removes the hulls of sector 93's three withheld picks before sector 104
and selects the same four sector 104 fields with the same verdict.

**Ceiling bias, measured.** The ceiling selects fields with fewer bright
stars than the target: the median G 10 to 14 ratio runs from 0.59 to 0.85
in the four selected sectors, inside the frozen factor of two. The walk
without the ceiling shares 2, 3, 3 and 3 of its four fields with the
ceiling walk in sectors 12, 39, 66 and 104. Of the five fields it adds,
four fail the ceiling (sector 12 ranks 1 and 4, sector 39 rank 6, sector 66
rank 1), as the target squares themselves do; the fifth (sector 104 rank
100) falls below the cut of the ceiling walk and has no ceiling count.

**Replay.** After review, the selector gained the receipts, the validation
gate, the audit, a check that the archive honors the header byte range,
masked-cell, pole and right-ascension guards, and process-pool hull
construction. From the retained responses, with no new query, it
reproduces the frame, validation, summary and candidate tables byte for
byte.

## Gate forecast from the mission PRF models

Exploratory, computed after the selection and before any flux read.
[prf_gate_forecast.py](prf_gate_forecast.py) reads the SPOC pixel response
function models valid from sector 4 ([files](remote-field-prf-files.tsv)):
a 5 by 5 grid per CCD with nodes about 512 pixels apart, fit to
micro-dithered commissioning data of 2018 July. The MAST README states
that bilinear interpolation between nodes is accurate to 1 to 5 percent.
Each node image, sampled for a star at a pixel center and cropped to 11 by
11, enters `cross_responses` against its row and column neighbors in both
directions ([pairs](remote-field-prf-forecast.tsv), 160 on the four
camera 1 CCDs).

| Quantity | Value |
|---|---:|
| Cross-response range, single direction | 0.857 to 1.148 |
| Worse direction's departure from 1: 10th, 50th, 90th percentile | 0.008, 0.042, 0.103 |
| Pairs inside [0.95, 1.05] both ways at 512 pixels | 0.556 |
| Same, departure scaled linearly to 360 pixels (crop gate, crops 2v apart) | 0.719 |
| Same, scaled linearly to 180 pixels (field gate, v = 180 for all 16 fields) | 0.988 |

Every selected field has v = 180, so its crops sit 360 pixels apart. Under
the linear scaling, about 28 percent of crop gates would fail, and the
chance that all 16 pass is about 0.72 to the 16th, under one percent, if
fields fail independently. Prediction 1 is therefore forecast to fail at
the crop gate, while the field gate, which spans half the distance, is
forecast to pass in nearly every field. The forecast rests on four
assumptions a measurement could break: the field gate runs on the full
aperture, where the design uses the B1 common-support mask; the commissioning models describe
the PSF of sectors 12 to 104; the departure grows linearly with separation;
and a star at a pixel center represents the bin-mean phase. It scores no
prediction and changes no rule.

## Prior work

The design rests on a smooth PSF across a CCD. Four published pipelines
assume or measure that, three by interpolation and TGLC by independent
fits per cutout (documented; the
preprints are in gororoba-documents-private and -public under
`physics/astrophysics-and-cosmology/`):

| Work | PSF model across the detector | Bearing on the design |
|---|---|---|
| Han and Brandt 2023, TGLC (arXiv:2301.03704v1, sha256 b0d9d1769e969f667bae5dab8010253d59d4ee44bd83a37521a0a65fe4bc576d) | one ePSF per 150 by 150 pixel cutout, 14 by 14 per CCD; Figure 5 shows the ePSF narrowing gradually toward the camera boresight corner | the vendored star model; supports a smooth gradient, qualitatively, in sector 1 |
| Nardiello et al. 2019, PATHOS I (arXiv:1910.03592v1, sha256 a4721f8662e465078b07f64759e1e2fdf6ba07ce1677c04958d1b9a8d3e8c19c) | 9 by 9 regions per TESS image, an empirical PSF in each from bright isolated stars, bilinear interpolation of the four nearest | a TESS precedent for a PSF taken from stars at a grid pitch near 228 pixels (2048/9) |
| Bryson et al. 2010, Kepler PRF (arXiv:1001.0331v2, sha256 db3ccfa7cb092a6aa8ad8a6212f4929adab1f8f7af456c289629e6f3f4ebabf6) | five PRFs per output channel, at the corners and the center, linear interpolation on triangles | linear interpolation over hundreds of pixels in a flight pipeline |
| Anderson and King 2000 (arXiv:astro-ph/0006325v1, sha256 2476a2db69441ec4086441596d2dbc8970ac4ddc434e712fcd9c69fc531ea775) | ePSF tabulated four times per pixel; nine sections per chip for spatial variation | origin of the ePSF the star model uses |

QLP adopted TGLC photometry from sector 94 (Petitpas et al. 2026,
arXiv:2603.22236v1, sha256 b0e41fabee52686733ea3a3149d2f92d80d022d01df3559a283d8c6f6c7924af,
CC-BY-4.0, in gororoba-documents-public), so sector
104 light curves on MAST already rest on per-section ePSFs.

The design interpolates nothing: it injects the lower crop alone and reads
the pair as a diagnostic. For an ePSF width a + b x + c x squared along
the pair axis, centered on the field, the lower crop departs from the
field by c v squared minus b v, the pair mean by c v squared, and the two
crops differ by 2 b v. The crop gate therefore sees the linear term across
2v; the field gate sees the whole lower-crop departure, linear term
included, as a kernel cross-response that detects a mismatch without
naming its cause. PATHOS and the Kepler pipeline interpolate between
remote PSFs; the contribution here is the calibration protocol, the
response identity, the two gates and the injection-only reference. None of
the four works reports a cross-response between remote and local
templates, so predictions 1 and 2 remain unmeasured.
