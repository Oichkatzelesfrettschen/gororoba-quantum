# Remote-template field photometry

[The field selection](remote-field-selection.md) fixes 16 fields with
bracketing crops in sectors 12, 39, 66 and 104. Sector 93 yields three,
so five-sector qualification under [the design](remote-template-calibration.md)
is unattainable. The owner chose on 2026-12-18 to run the photometry on
the 16 fields as a refutation test of predictions 1, 2 and 4 and of the
mission PRF forecast. These rules freeze before any pixel of a field or
crop is read; every rule the design and [its predecessor](ed138-calibration.md)
state stays in force where this record is silent.

## Stages

Each stage commits its tables before the next stage reads new pixels.

1. **Crops.** For each of the 32 crops, four TESScut tiles cover the crop
   square and no pixel of its field; `read_field` bins them into
   three-hour bins with the predecessor's quality, saturation and
   persistent-zero rules. A Gaia DR3 cone for the crop with a matching
   `COUNT` supplies the catalog. `fit_cube` fits the frozen star model
   per bin on the exposure WCS, and the per-bin ePSF grids are retained.
   The field's catalog, read without its pixels, gives the source-ID
   intersection with each crop; it and the pixel intersection must be
   empty.
2. **Crop gate.** `stability` compares the lower and upper crop kernels
   per bin on the full 11 by 11 aperture, each sampled by `epsf_patches`
   at the bin-mean phase of the field's center track. The crop-gate
   table commits before any field tile is fetched.
3. **Field.** The field's tiles, star fit, B1 masks, field gate and
   template term follow the design, before any track is scored.
4. **Calibration.** Null contrasts on the unmodified fields, injections
   with `inject_remote_template` at the design's offsets and levels, the
   injection-only reference and the measured response, as the design and
   predecessor state.

**Track on a non-target CCD.** The center track of a field is the
predecessor's synthetic detector track: the target sector's uncorrected
detector path of ED138, translated by the field origin minus the target
crop origin in (column, row), with only the field's own registration
shift applied. It exists for the phase of the gates and the injections,
not as a sky ephemeris.

**Bin-mean phase.** The mean over a bin's accepted exposures of the
center track's position, reduced to its fractional pixel part.

**Failure rule.** No field is replaced, and every field runs through all
four stages whatever its gates show, since the method is already
withheld and each measured gate scores a prediction. A field whose crop
gate fails still reads its pixels in stage 3.

**Seeds.** The design draws nothing at random: offsets, levels, arms and
null contrasts are fixed lists. A stage that needs a random draw first
takes it from a QRNG file under the repository's seed rule.

## Runner shakedown

[remote_field_photometry.py](remote_field_photometry.py) holds the stage
1 and 2 functions: `fit_grids` (per-bin ePSF grids of the frozen star
model), `track_at` and `bin_phases` (bin phase of a track), and
`crop_gate`. Its `shakedown` command runs them on the spent sector 12
target crop, read from the retained raw inputs, and reads no pixel of a
selected field or crop ([shakedown table](remote-field-shakedown.tsv)):
149 bins, all usable, fit in 87 s on the compute workstation (Python
3.14.7, eight workers), and its largest single process peaked at 909 MB
resident; the eight-worker total is unmeasured. The gate
calibrates: the grids against themselves pass with both medians 1, and
against the same grids moved one pixel they fail at 0.610. Each crop's four tiles are planned from its committed frame header
([tile plan](remote-field-tiles.tsv), 128 crop tiles, 192 with the
field squares added below): corners on a mosaic
three pixels wider than the crop on every side, each requested at its
corner plus 40.5 pixels. On the retained target tiles of sectors 12, 66
and 104, `tiles-check` finds every tile corner within one pixel of its
plan and rejects a crop moved by two pixels
([check table](remote-field-tiles-check.tsv)); the three-pixel margin
absorbs that pixel, and `read_field` places the crop at its planned
origin (`crop_origin`) in place of the mosaic center. `fetch`
downloaded one retained sector 12 tile again in 18 s, with flux and
times equal to the retained archive. A mosaic step above 82 pixels
would let opposite one-pixel displacements open a gap, and
`tile_corners` refuses it; crop widths of 108 and 140 pixels step 30
and 62. Six squares of sector 66 sit on detector row 1. Their tiles
are planned at row -2; TESScut returns one at row -3, within the
allowance, padded with NaN on rows -3 to 0, while row 1 holds data in
every accepted exposure. That request also returned a second cutout,
from camera 2 CCD 4, in the same zip, so `fetch` and `read_field`
select the member of the planned CCD and refuse a zip without exactly
one. On a tile planned at column 20, sky begins at column 45 (array
index 25), which confirms the one-based convention of `tile_corner`.
`field_stage` runs stage 3: the field's star fit, Gaia registration on
the hash split, the translated track, per-bin B1 masks from the
common-support fit's own admission rule, the field gate, the template
term and both null directions. Its `field-shakedown` on the spent
sector 12 target crop, with the crop's own grids standing in for the
lower crop ([stage 3 table](remote-field-stage3-shakedown.tsv); 379 s
wall time for its three rows, with the table's seconds column counted from the start):

- The field gate as written requires admitted B1 support in every bin,
  and only 98 of 149 bins have it, because bins within 1.5 days of an
  orbit edge lack background samples on one side. The literal gate
  therefore fails every field, own grids included.
- Over the 98 admitted bins the gate calibrates. An admitted bin is one
  the B1 fit itself admits on the center track (at least 60 valid
  pixels, half the template energy, finite kernels and noise); a
  nonfinite lower-crop kernel there still fails the gate, and fewer
  than 50 admitted bins fail it: own grids pass at
  1.000000 in both directions and grids moved one pixel fail at 0.6089
  and 0.6096. The template term reads 0.99996 and 0.6089.
- A bin the fit drops leaves the gate's verdict alone: masking an 11 by
  7 block at the track in bin 37 leaves 97 admitted bins, and own grids
  still pass at 1.000000, where B1 support alone would have kept the
  bin and failed the field.
- Registration fails on this crop (too few training, check and quadrant
  stars), as the [retained support table](gaia-support.tsv) records for
  the sector 12 target; the selected fields met the registration
  ceiling at selection.
- A failed registration shifts nothing: the design withholds acceptance
  on any failed gate and still records the rest, so the table's
  translation column is the measured, unapplied shift.
- The forward null keeps 5 offset pairs, short of the 20 required; the
  reverse keeps 23 and scores -0.97. The target crop carries ED138, so
  neither is a null.

The gate's bin set is a defect of the frozen rule, found before any
field pixel. The admitted-bin rule above and its 50-bin minimum were
fixed in cd4d77b10, before any field pixel was read. Owner decision of
2026-12-18: the gate over admitted bins scores the field gate and
prediction 6, and the literal gate is reported beside it. The runner reports both the literal gate and the gate over
admitted bins. The
tile plan now holds the field squares as well (192 tiles, role `low`,
`high` or `field`), since stage 3 reads the field's own tiles.

`catalogs` queries the Gaia DR3 cone of 0.67 degrees about each square
and its row count. The synchronous ESA service truncates a large
response without an error: one request for the sector 12 target cone
returned 517,027 of 668,392 rows, and one quadrant returned 106,497 to
114,689 of 156,517 rows on three requests. The runner therefore checks
every RA/Dec box against its own count and splits a short box into
four, to depth three. `catalog-check` repeats the retained target cone
this way and reproduces it exactly: 668,392 rows with the same
designations, in 272 s over five row requests
([check table](remote-field-catalog-check.tsv)).

`injection_stage` runs stage 4 for one copy. `read_field` takes an
exposure hook (`inject`) that adds the lower-crop kernel, sampled at
each exposure's own phase from its bin's grid, before binning. The copy
replays the star fit, and B1 is read at the track and at minus and plus
eight pixels. The injection-only response fits the binned
injected-minus-original images with the original pixel admission and
noise scale, since the difference holds no sky noise of its own. Two
findings shaped it:

- TESScut sets `CADENCENO` to 0 on every sector 12 exposure, so the
  design's cadence-number join is undefined for this product. Each
  exposure takes the lower-crop grid of the bin with its three-hour
  label, both crops' bin times labeled from the field's first accepted
  exposure; a field bin without a lower-crop bin stops the copy, and
  the tile row names each exposure inside the field.
- Fitting the difference cube with its own noise admits no pixel; the
  design's "original masks and weights" settles the choice.
- The original and injected copies are fitted on their common valid
  pixels at each bin and track (`paired_fit`), as the design requires
  before fitting; on this crop the values equal those of separate fits
  to five decimals, since the injection changes no pixel's finiteness.
- The injected kernel is sampled at the phase of the offset track, where
  the injected source lies; the gates sample the bin-mean phase of the
  track that the field kernel describes.

On the spent sector 12 crop with its own grids, one injection at +24
pixels and 2 electrons/s ([stage 4 table](remote-field-stage4-shakedown.tsv))
returns a measured response of 0.989, leakage 0.0013, an injection-only
response of 0.994 and their ratio 0.995, in 170 s from star fit to
response (180 s wall time) per copy on 98 common
bins. The design's 15 copies per field take about 45 minutes, so the 16
fields take about 12 hours of stage 4.

`run_field` drives stages 2 to 4 of one selected field from the
fetched tiles (`WORKDIR/tiles`) and cones (`WORKDIR/cones`): the pixel
disjointness of field and crops, both crop fits and the crop gate over
every bin before any field flux, the contributing-source intersection,
the field stage on the target's own detector path, and five offsets at
each requested level. Crops on one CCD share their accepted exposures,
so crop grids join the field's bins on equal bin times, and a missing
bin stops the run. Its `driver-shakedown` on the spent sector
12 crop ([driver table](remote-field-driver-shakedown.tsv)) gives grids
identical to the retained reader's through the planned layout, refuses
a lower crop with one bin dropped and ignores one extra bin. `square_source` keeps the reader's cone check: the cone recorded in
the square's query must reach every corner five pixels beyond the
square.

An exploratory end-to-end run on three sector 104 support squares of
CCD 3, outside every selected field ([fields](remote-field-driver-fields.tsv),
[output](remote-field-driver-run.tsv)), fetched 12 tiles in 1,496 s,
queried three cones of 282,974 to 303,287 rows in 230 s, and ran every
stage with five offsets at 1 electron/s in 914 s:

- The crop pair, chosen by hand and not bracketing, fails the crop gate
  at 0.910 and 1.080. The verdict prints before any field flux, and the
  field is still measured, since the design measures the nulls of every
  unmodified field.
- No contributing source is shared between the field and either crop.
- Over 137 admitted bins the field gate passes at 1.026 and 0.973; the
  template term reads 1.025, and the B1 nulls -0.68 and -0.71.
- Responses read 1.004 to 1.013, leakage at most 0.014, and the
  injection-only response 1.017 to 1.020 across the five offsets.
- Registration fails with 27 training stars against a minimum of 30,
  where the support table counts 31 for the same square. With the track
  moved 1000 pixels away it counts 30 training and 38 check stars and
  passes ([registration table](remote-field-driver-registration.tsv)):
  the six-pixel path exclusion removes three training and two check
  stars. A selected field whose training count at selection lies within
  a few stars of 30 can therefore fail registration at measurement.

MAST served those tiles at about 125 s each and the stage 1 crop
tiles at about 19 s each. A tile holds every exposure of its sector,
about 1 GB (the 12 tiles of sector 104 took 18 GB), so the 128 crop
tiles need about 190 GB and the full plan about 290 GB. The first stage
1 run filled the shared workstation volume after 121 crop tiles
(2026-12-18T22:33Z); `fetch` now stops while the volume has less than
100 GiB free.

`fetch` keeps eight TESScut requests in flight and streams each tile to
disk, and `catalogs` runs four Gaia cones at once; both print their
rows in plan order. On 2026-12-19 at 01:54 UTC the workstation received
40 MB/s across eight requests, about 5 MB/s each: MAST serves a cutout
at a per-request rate well under the 1 Gb/s link, so concurrent
requests are what raise the total.

`crops WORKDIR RAW_ROOT [FIELDS]` runs stage 2 alone: both crop fits and
the crop gate for every selected field, before any field tile exists.
It skips a sector that has no retained raw directory and records the
reason (sector 39). On the end-to-end sector 104 inputs it reproduces the
recorded crop gate, False at 0.910316/1.079851, in 363 s.

Stage 2 on the selected fields (runner sha256 8e122f96, 2026-12-19
00:32 to 01:26 UTC on the workstation) wrote
`remote-field-crop-gates.tsv` (sha256 146bb209...0f39). Nine of the
twelve runnable crop gates pass and three fail, one in each sector:
12 3 45/1441 (1.151691/0.859005), 66 4 765/721 (1.043044/0.946695) and
104 4 1665/1801 (0.945362/1.042491). The four sector 39 fields are
skipped for want of a retained target crop. Stages 3 and 4 measure all
twelve fields, including those with failed crop gates. A failed crop
gate withholds acceptance of its field, whose nulls are still measured;
prediction 6 counts the field gates, which stage 3 measures on every
field.

Stage 2 settles two scores before any field flux. Design prediction 1
(every field passes both remote gates) is refuted for sectors 12, 66
and 104, each by one failed crop gate: slow ePSF variation at the
180-pixel scale does not hold across camera 1 in those sectors.
Prediction 5's count clause holds whatever sector 39 gives: 9 passes
among 12 runnable gates leave between 9 and 13 of 16, inside 7 to 14.
Its clear-failure clause (sector 39 4/45/1261 and 4/585/1621 fail) and
sector 39's entry under prediction 1 waited on a sector 39 target path.

Sector 39's stage 2 ran on the frame path (below), runner sha256
79feb3e2, from 04:24 to 04:42 UTC on 2026-12-19, before any sector 39
field flux. It wrote [remote-field-crop-gates-39.tsv](remote-field-crop-gates-39.tsv)
(sha256 273e5bf3...15a2):

| Field | Gate | Medians | PRF forecast |
|---|---|---|---|
| 4 585/1621 | fail | 0.856615 / 1.160337 | clear failure |
| 1 945/1261 | pass | 1.031287 / 0.964592 | failure within 0.015 of the band |
| 4 405/1261 | pass | 0.955090 / 1.044673 | pass within 0.015 of the band |
| 4 45/1261 | pass | 1.024760 / 0.972014 | clear failure |

- **Prediction 5: refuted.** 12 of 16 crop gates pass, inside 7 to 14.
  But the clear forecast failure 4/45/1261 passes, which refutes the
  PRF forecast at the 360-pixel crop separation.
- **Prediction 1: refuted in every sector.** Sector 39 fails one crop
  gate (4/585/1621), as sectors 12, 66 and 104 each do. Two paths stay unexercised: a passing registration
with its translation, and sector 39. Sector 39 blocks stages 2 to 4 for
its four fields: its retained target crop is a 146-pixel cutout in its
own layout, so `target_path` has no 140-pixel crop for it, and the
offset between the two frames is unverified.

## Field tables

Each finished field's runner output lands here byte for byte, with its
sha256 checked against the host copy. The lines are, in order:

1. `crop_gate`, then `shared_sources` and `registration`.
2. `field_stage`, with these columns:
   - the literal gate;
   - the admitted bins;
   - the admitted-bin gate and its two medians;
   - the template term;
   - registration;
   - the forward and reverse null contrasts.
3. One `injection` or `injection_gate_failed` line per offset and
   level. An `injection` line holds the measured response at the track,
   at -8 and at +8 px, then the leakage and the injection-only response.

| Field | Runner | Table | sha256 |
|---|---|---|---|
| 12 3 45/1441 | 79feb3e2 | [remote-field-12-3-45-1441.tsv](remote-field-12-3-45-1441.tsv) | a042607c...16cb |
| 12 3 405/181 | 82a188db | [remote-field-12-3-405-181.tsv](remote-field-12-3-405-181.tsv) | 40738f57...79c2 |
| 12 3 765/541 | 79feb3e2 | [remote-field-12-3-765-541.tsv](remote-field-12-3-765-541.tsv) | 194610ed...fe5a |
| 12 3 1665/1801 | 79feb3e2 | [remote-field-12-3-1665-1801.tsv](remote-field-12-3-1665-1801.tsv) | eacaec66...151c |
| 39 1 945/1261 | 79feb3e2 | [remote-field-39-1-945-1261.tsv](remote-field-39-1-945-1261.tsv) | a27881c6...38d8 |
| 39 4 45/1261 | 79feb3e2 | [remote-field-39-4-45-1261.tsv](remote-field-39-4-45-1261.tsv) | 0fe594ea...f132 |
| 39 4 405/1261 | 79feb3e2 | [remote-field-39-4-405-1261.tsv](remote-field-39-4-405-1261.tsv) | c2375cb5...5f74 |
| 39 4 585/1621 | 79feb3e2 | [remote-field-39-4-585-1621.tsv](remote-field-39-4-585-1621.tsv) | e47dbfe4...6aa3 |
| 66 1 45/901 | 79feb3e2 | [remote-field-66-1-45-901.tsv](remote-field-66-1-45-901.tsv) | 991c1356...9bd6 |
| 66 1 1305/1 | 79feb3e2 | [remote-field-66-1-1305-1.tsv](remote-field-66-1-1305-1.tsv) | e445404f...aff1 |
| 66 4 765/721 | 79feb3e2 | [remote-field-66-4-765-721.tsv](remote-field-66-4-765-721.tsv) | aca4ee71...64e9 |
| 66 4 1485/1 | 79feb3e2 | [remote-field-66-4-1485-1.tsv](remote-field-66-4-1485-1.tsv) | e6b5e9c0...6a28 |
| 104 1 225/1621 | 79feb3e2 | [remote-field-104-1-225-1621.tsv](remote-field-104-1-225-1621.tsv) | 5285386b...6f89 |
| 104 1 225/1801 | 79feb3e2 | [remote-field-104-1-225-1801.tsv](remote-field-104-1-225-1801.tsv) | 5edeb25e...c624 |
| 104 1 585/1621 | 79feb3e2 | [remote-field-104-1-585-1621.tsv](remote-field-104-1-585-1621.tsv) | f0ea1dad...ea57 |
| 104 4 1665/1801 | 79feb3e2 | [remote-field-104-4-1665-1801.tsv](remote-field-104-4-1665-1801.tsv) | 939da959...8c13 |

Stages 3 and 4 ran from 02:23 to 14:58 UTC on 2026-12-19 and ended with
`STAGE34-EXIT=0`; every field reached its last copy.
[remote-field-tile-digests.tsv](remote-field-tile-digests.tsv) holds the
sha256 of each of the 192 fetched tiles, so a fetch after the tiles are
released can be checked byte for byte.

## Stage 3 and 4 runner repair (2026-12-19)

The first stage 3 and 4 runner (sha256 82a188db) stopped two fields at
an injected copy that the predecessor's `response` rejects for fewer
than 30 effective bins:

- sector 12 3 45/1441 at its first copy (-24 px, 0.5 e/s);
- sector 12 3 765/541 at 0 px, 0.5 e/s, after two recorded copies.

`run_field` let that rejection end the field, so every later copy went
unmeasured. The design counts the predecessor's injection gates as gates
("a failed or missing gate withholds the method"). The runner now
records a rejected copy as `injection_gate_failed` and goes on to the
next one. The line carries:

- offset and level;
- the reason;
- the kept and effective bin counts;
- the minimum and median center variance.

A rejection by the injection-only response, by the template injector or
by a rank failure is recorded the same way. Structural errors (a bin
join or exposure-label mismatch) still stop the field. Fields already
measured keep their runner digest, and each field's digest is logged
beside its exit.

Field tiles were fetched from 00:48 UTC, before the crop-gate table was
committed at 989186d6a (stage 2 ended 01:26 UTC). The tiles stayed
unread until stage 3, and every crop verdict comes from the crops alone.
This is a procedural deviation from "the crop-gate table commits before
any field tile is fetched". The sector 39 crop gates commit before any
sector 39 field flux is read.

## Sector 39 target path (owner, 2026-12-19)

Sector 39 has no retained 140-pixel target crop, so `target_path`
cannot run there. On the owner's answer of 2026-12-19 (question tool),
sector 39 takes a frame path. Its rule and falsifier are recorded here,
before the sector 39 ephemeris is fetched and before any sector 39 crop
or field pixel is read.

- **Ephemeris.** JPL Horizons, observer 500@-95, hourly from 2021-04-01
  to 2021-08-01, quantities 1 and 2, CSV, sexagesimal ICRF. It is
  converted as `paired_fields.ephemeris` converts sectors 12 to 104.
- **Projection.** The ICRF positions pass through the WCS of the
  committed sector 39 camera 1 CCD 2 frame header (`read_frame`, which
  checks its digest). That gives zero-based image pixels.
- **Crop.** The crop's first pixel is physical (1262, 1494). That is the
  mosaic corner (1259, 1491) of [sector39.py](sector39.py) plus the
  centering offset (146 - 140) // 2 = 3 that `read_field` applies, the
  same 140-pixel crop that `sector39.py` cuts. The crop-relative path is
  the image path less (1261, 1493).
- **Calibration, before sector 39.** The same projection runs on
  sectors 12, 66 and 104. Each uses its own frame header, its retained
  `ephem.json`, and the crop origin that `read_field` derives from its
  retained tile headers. Each result is compared with `target_path`
  over the target window.
  - Prediction: the largest column or row difference is at most 1.0
    pixel in each of the three sectors.
  - Falsifier: any sector above 1.0 pixel leaves sector 39 unscored,
    and its four fields are recorded as not measured.
  - The mean offset and the spread print beside the verdict as
    diagnostics only.
- **Support.** The sector 39 path must stay inside the crop margin that
  `read_source` requires (5 < x, y < 134) over the field bins.
  Otherwise sector 39 is unscored.

The calibration ran on 2026-12-19 from 03:27 to 03:30 UTC on the
workstation. It wrote [remote-field-path-check.tsv](remote-field-path-check.tsv)
(sha256 39e2e50e...3819) and passed in all three sectors:

| Sector | CCD | Points | Largest difference (px) | Mean offset x, y (px) |
|---|---:|---:|---:|---:|
| 12 | 2 | 559 | 0.1038 | -0.0672, -0.0691 |
| 66 | 2 | 579 | 0.0519 | -0.0145, 0.0424 |
| 104 | 3 | 634 | 0.0766 | 0.0035, 0.0616 |

The frame header's WCS therefore places the path within a tenth of a
pixel of the cutout's own WCS, given the same crop origin.

- **Ephemeris.** The sector 39 Horizons table (2,929 hourly rows,
  sha256 bf8d08d6...ceef) names target (2026 ED138) and center TESS (-95).
- **Frame header.** It matches the committed frame table (bb9f8f66...bf66).
- **Support.** Over the sector window (TJD 2360.5 to 2389.5) the path
  spans x 25.45 to 116.05 and y 69.96 to 73.62, inside the support
  margin.

Sector 39's stages 2 to 4 run after the twelve other fields, on this
runner.

One residual risk remains. The crop origin of sector 39 rests on the
committed constants of `sector39.py`, since its tiles are gone. An
error of a few pixels moves the track within each field by that amount
and leaves the gates and the injection-relative measurements defined.

## Forecast from the mission PRF models

[prf_gate_forecast.py](prf_gate_forecast.py) `fields` interpolates the
SPOC sector-4 PRF node images bilinearly at the center of each field and
of its two crops (PRF columns 44 less than FFI columns, nodes clamped at
the grid edge), samples a star at a pixel center, and evaluates
`cross_responses` on the full aperture
([forecast table](remote-field-prf-fields.tsv)).

| Gate | Pass | Fail | Failing fields |
|---|---:|---:|---|
| Crop | 12 | 4 | sector 39: 1/945/1261, 4/45/1261, 4/585/1621; sector 66: 4/765/721 |
| Field (full aperture) | 16 | 0 | none |

**Prediction 5 (crop gate).** Between 7 and 14 of the 16 crop gates
pass, and both clear forecast failures fail: sector 39 4/45/1261 (0.032
outside the band) and 4/585/1621 (0.016 outside). A pass count outside
7 to 14, or a pass by either clear failure, refutes the PRF forecast at
the 360-pixel crop separation.
**Prediction 6 (field gate).** At most two field gates fail. Three or
more refute the forecast at the 180-pixel field-to-crop separation.

The forecast assumes that the PRF column reference equals the FFI column
less 44, the reading of the MAST README; the node files label their
columns RAWX, the node grid spans columns 45 to 2092 as the FFI science
columns do, and the exporter `export_mat2fits.m` copies SPOC's
`ccdColumn` without stating its origin, so the source leaves the reading
open. The `fields` command takes the offset as an argument, and the
forecast at offset 0 ([offset-0 table](remote-field-prf-fields-offset0.tsv),
computed 2026-12-18 on the owner's word, before any crop pixel) moves no
cross-response by more than 0.0051 and flips 0 of the 32 gate
verdicts, so predictions 5 and 6 stand under either reading. It assumes that the
commissioning PRF describes sectors 12 to
104, that bilinear interpolation between nodes 512 pixels apart holds to
the 1 to 5 percent MAST states, and that a star at a pixel center stands
for the bin-mean phase. Seven fields sit within 0.015 of a band edge,
the interval prediction 5 allows for: two forecast failures (sector 39
1/945/1261, sector 66 4/765/721) and five forecast passes (sector 12
3/1665/1801, sector 39 4/405/1261, sector 104 1/225/1621, 1/225/1801 and
4/1665/1801). By prediction 1 itself, any crop
gate failure in a sector refutes slow ePSF variation at the 180-pixel
scale for that sector; the forecast places three such failures in
sector 39.

## Scoring

Predictions 1, 2 and 4 of the design score on the 16 fields, sector by
sector, with sector 93 recorded as missing. Prediction 3 needs all five
sectors and stays undischarged. Predictions 5 and 6 score on the
measured gates.

### Results (2026-12-19)

All 16 fields ran through stages 3 and 4. A field passes when its crop
gate and its field gate over admitted bins both pass. The literal field
gate fails on all 16 fields: orbit-edge bins have no admitted B1 support,
as the stage 3 shakedown found. The ratio column is the measured response
divided by the injection-only response, pooled over every injected copy
the gates kept in the sector.

| Sector | Fields through both gates | Field-gate failures | Median template term | Median ratio | Registration failures | Missing B1 nulls | Rejected copies |
|---|---:|---:|---:|---:|---:|---:|---:|
| 12 | 2 of 4 | 1 | 0.9981 | 0.9970 | 1 | 2 | 9 of 60 |
| 39 | 3 of 4 | 1 | 1.0092 | 0.9965 | 1 | 0 | 0 of 60 |
| 66 | 3 of 4 | 0 | 0.9686 | 0.9966 | 1 | 1 | 9 of 60 |
| 104 | 3 of 4 | 0 | 0.9889 | 0.9948 | 0 | 0 | 0 of 60 |

The design requires four fields passing both gates in each sector, so
the method stays withheld in all four sectors measured. Sectors 12, 39
and 66 also fail registration, null or copy gates; sector 104 fails only
the crop gate of 4 1665/1801. Sector 93 is missing, with three eligible
fields.

- **Prediction 2: holds in sectors 12, 39, 66 and 104; sector 93 is
  unscored.** Every sector
  median lies in [0.95, 1.05]. Two fields lie outside the band: 12 3
  405/181 at 1.0959 and 39 4 585/1621 at 1.1099. In every field the
  template term equals the forward median of the field gate to within
  0.0023, since both compare the field kernel with the lower-crop
  kernel on the B1 masks. Predictions 2 and 6 therefore rest on one
  measurement.
- **Prediction 3: refuted by measurement in sectors 12 and 66.** The
  sentence above, that prediction 3 needs all five sectors, assumed it
  could only be discharged. The design states that any failed gate
  refutes the joint prediction. The predecessor's injection gate counts
  per sector and level: "18 of 20 usable tracks, median response in
  [0.90, 1.10] and median leakage at most 0.05". 18 of 240 copies fall
  below 30 effective bins, all in 12 3 45/1441, 12 3 765/541, 66 1
  45/901 and 66 4 1485/1. That leaves 17 of 20 usable tracks at every
  level in sectors 12 and 66, so the injection gate fails there.
  Sectors 39 and 104 keep 20 of 20, with median responses 0.9890 and
  0.9800 and median leakage 0.0007 and 0.0134 at each level. Sectors 12
  and 66 read 0.9885 and 0.9615 to 0.9619, with leakage near 0.0011. The B1 null is
  also missing (`nan`) in the forward direction of 12 3 45/1441, 12 3
  765/541 and 66 4 1485/1. Under the predecessor's rule ("Missing data
  withhold judgment", [ed138-calibration.md](ed138-calibration.md)) those
  three nulls withhold judgment and do not refute; they still withhold
  the method. Every finite B1 null lies below three in absolute value;
  the largest is 1.888.
- **Prediction 4: holds in sectors 12, 39, 66 and 104; sector 93 is
  unscored.** The pooled
  sector medians run from 0.9948 to 0.9970, the field medians from
  0.9910 to 0.9989, and the lowest single copy reads 0.9753. The
  prediction rests on the 222 copies the gates kept.
- **Prediction 6: holds, at its limit, under the owner's admitted-bin
  rule of 2026-12-18.** Under the literal gate all 16 fail and the
  prediction is refuted. Over admitted bins, 2 of 16
  field gates fail: 12 3 405/181 (1.096294 / 0.909869) and 39 4 585/1621
  (1.109893 / 0.898941). A third failure would have refuted it. The PRF
  forecast placed every field gate inside the band.
- **Registration** fails on 12 3 1665/1801 and 39 1 945/1261 (too few
  quadrant stars) and on 66 1 1305/1 (too few training stars). The
  driver shakedown expected this for a field near the 30-star ceiling.

**Rejected copies come from the unmodified field.** Each rejected
offset repeats its kept count, effective size and variance at 0.5, 1
and 2 electrons/s. The gate's variance is the bin-template fit's center
variance of the unmodified cube (`_paired_bin` returns the original's
variance), so the rejection follows from the original field, not from
the injected flux. At 12 3
45/1441 and -24 pixels, one bin's variance is 0.974 against a median of
109.6, and the inverse-variance weights leave 8.62 effective bins of
98. `contrast` in
[calibration.py](../../../gororoba_quantum/tess/calibration.py) returns
`nan` scores when fewer than 20 offset pairs survive its effective-size
and 50-bin rules. All three missing-null fields also hold rejected
copies.

**The weights concentrate on the edges of the admitted window.** An
exploratory replay of 12 3 45/1441 at 0.5 electrons/s
([remote_field_edge_variance.py](remote_field_edge_variance.py) `replay`,
run 2026-12-19 15:13 to 15:28 UTC on the stored tiles) records the
following ([replay log](remote-field-edge-replay.tsv), sha256
b8b20a9a...6ac3). This replay ran an earlier form of the script (sha256
c30dc9e2...cc15) with the same spies. That form also printed the
smallest pair count and effective size of each null, and it numbered
the two null calls 0 and 5.

- The replay reproduces the field's retained rows exactly: the field
  stage, both rejected copies and the three kept copies.
- The forward null keeps 15 offset pairs and the reverse 28. That
  measures the cause of the missing forward null: 15 is below the 20
  required.
- In every copy, the bin with the smallest center variance is a first
  or last bin of a run of admitted bins, or the bin next to one:
  - bin 133 (time 1650.94), the last bin before the end-of-orbit
    exclusion, at -24, -12 and +24 pixels;
  - bin 95 (1646.19), the first after the mid-sector gap, at +12;
  - bin 96, next to bin 95, at 0.
- Along the -12 pixel track the variance falls from 10.7 to 1.25 over
  the last eight admitted bins, against a median of 21.1.

`pairs` ([pair table](remote-field-edge-pairs.tsv), sha256
5c7ed9e0...87d1) reads the forward null's weights. Of 84 pair sides, 30
fall below 30 effective bins. In 25 of those 30, the heaviest bin is a
first or last bin of an admitted run (22 at bin 133, 3 at bin 95). The
other five are next to an edge (four at bin 96, one at bin 132).

The null weights use the median-template fit's variance and the
injection gate uses the bin-template fit's. Both shrink toward the edges
of the admitted window, where the background samples lie on one side. The
inverse-variance weights then let one edge bin dominate. A one-sided
background estimate should be noisier, not quieter, so this reads as an
underestimated variance, not a real gain in precision. That reading is
an inference.

A second replay, of 66 4 1485/1 (15:29 to 15:48 UTC, with the committed
`replay`), tests the edge reading in another sector. Its prediction was
written on the workstation before launch:
[replay log](remote-field-edge-replay-66-4-1485-1.tsv) (sha256 f7f8d0c2...e5ab),
[pair table](remote-field-edge-pairs-66-4-1485-1.tsv) (sha256 970d2992...9981).

- Its five rows at 0.5 electrons/s equal the retained ones.
- The forward null keeps 5 offset pairs and the reverse 23.
- Both rejected copies, at 0 and +12 pixels, take their smallest variance
  at bin 14, the first admitted bin of the orbit (0.506 and 0.530 against
  medians of 14.75 and 24.35).
- Of 84 forward pair sides, 47 fall below 30 effective bins:
  - 35 have their heaviest bin at bin 14;
  - 8 within one bin of an edge (bins 15, 56 and 150);
  - 4 three bins before the run's end (bin 148).
- The prediction's falsifier is met once, by a kept copy. At -24 pixels
  the smallest variance falls on bin 121, inside the run from 87 to 151,
  at 1.006 against a median of 7.68. The edge reading therefore covers
  the rejections and the failing null pairs, not the minimum of every
  copy.

A third replay, of 104 1 225/1801 (16:13 to 16:32 UTC), tests the
edge effect on a field with no rejected copy. Its prediction, written
first, was an edge variance below half the track median; a ratio of 0.8
or more would refute a universal edge effect.
[replay log](remote-field-edge-replay-104-1-225-1801.tsv) (sha256 0f034866...102c),
[pair table](remote-field-edge-pairs-104-1-225-1801.tsv) (sha256 82f468de...16db).

- Its five rows at 0.5 electrons/s equal the retained ones.
- Both nulls keep all 42 offset pairs.
- No forward pair side falls below 30 effective bins, although 43 of 84
  still have their heaviest bin at a run edge.

`scatter` then compares edge bins with the interior on all three
replays ([12 3 45/1441](remote-field-edge-scatter.tsv),
[66 4 1485/1](remote-field-edge-scatter-66-4-1485-1.tsv),
[104 1 225/1801](remote-field-edge-scatter-104-1-225-1801.tsv)). It
covers the forward null's 84 offset tracks and both fits; edge bins lie
within one bin of a run's first or last bin. The predictions were
appended on the workstation before each run.

| Field | Bins | Stated variance over track median | Raw spread | Signed median | Understatement, edge over interior |
|---|---|---:|---:|---:|---:|
| 12 3 45/1441 | edge (672) | 0.283 | 1.306 | -0.009 | 6.81 |
| 12 3 45/1441 | interior (7560) | 1.113 | 0.992 | 0.001 | |
| 66 4 1485/1 | edge (752) | 0.288 | 1.788 | -0.237 | 12.32 |
| 66 4 1485/1 | interior (8267) | 1.081 | 0.987 | 0.007 | |
| 104 1 225/1801 | edge (1008) | 0.685 | 1.872 | 0.024 | 3.95 |
| 104 1 225/1801 | interior (10500) | 1.029 | 1.155 | 0.000 | |

Column definitions, for the median-template fit, whose variance sets
the null weights:

- **Raw spread:** 1.4826 times the median absolute deviation of each
  amplitude less its track median, in units of the track's median
  standard deviation.
- **Signed median:** the median of the same distances, in the same
  units.
- **Understatement:** the squared raw spread over the median stated
  variance, at edges divided by inside.

The bin-template fit agrees within 0.25 in every cell (the tables print
both, with run starts and run ends apart).

- **The stated variance understates edge bins in all three fields**:
  about 7, 12 and 4 times relative to the interior.
- **It falls well below the track median only in sectors 12 and 66**
  (0.28), against 0.69 in sector 104. The prediction of a ratio below
  0.5 fails for sector 104. The universality falsifier (0.8 or more) is
  not met either.
- **Bias:** in 12 3 45/1441, run starts and run ends shift by -0.11 and
  +0.03 track standard deviations, small beside spreads of 1.35 and
  1.23. In 66 4 1485/1 both shift by about -0.24. In 104 1 225/1801 they
  shift by -0.00 and +0.09.
- **Weights:** a low stated variance at edge bins with a wider real
  spread gives those bins the most weight. Where the stated variance
  sinks to 0.28 of the median (sectors 12 and 66), a few edge bins
  dominate and the 30-bin rule fails. Where it stays at 0.69 (sector
  104), every pair keeps 30 effective bins.

Hypothesis: the shorter admitted windows of sectors 12 and 66 (98 and
109 bins, against 137 and 139) or their higher star density deepen the
edge drop. The three replays do not separate the two. A fourth test
divides, at each bin, the variance of the offset amplitudes across
tracks by the median stated variance. It reads 9 to 28 inside and 20 to
101 at the edges. That ratio mixes the spread of stated variances (1 to
13,000 along one track) with structure shared across bins, so it is not
read as calibration. A repair belongs to a successor design with its own
prediction; this record keeps the frozen rules.

**Exploratory, after the fact: the template term predicts the response.**
Across the 16 fields, the median injection-only response falls below the
template term by 0.0030 to 0.0146 (median 0.0070), with correlation
0.996. The design's decomposition expects near equality, since the
injection-only response adds only intrabin motion and binning to the
template term. The measured offset bounds that loss at 1.5 percent. The
measured response loses a further 0.1 to 0.9 percent (field medians).
The median measured response lies below the template term by 0.0063 to
0.0249, so a field's template term, computed before any flux is
injected, forecasts its response bias to within 3 percent. In the two
fields that fail the field gate, the injection-only response reads
1.0813 and 1.0993.
