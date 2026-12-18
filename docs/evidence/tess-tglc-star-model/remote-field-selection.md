# Remote-template field selection

[The remote-template design](remote-template-calibration.md) fixes the
selection rules. This record freezes the computation choices the design
leaves open, before the first Gaia query on a new CCD. The candidate table,
its queries and the scores follow in this record once they exist.

## Computation

[remote_field_selection.py](remote_field_selection.py) runs in three steps,
each from one working directory that keeps every raw response:

1. `headers` reads the first 20160 bytes of the 20 camera 1 frames at the
   cadence of each retained target frame in [the frame record](gaia-frames.tsv),
   the same file name with the CCD changed, and fails when a retained header
   changes digest. Each header supplies the WCS and the observer epoch,
   mid-exposure minus BARYCORR, with the clock and quality checks of
   [gaia_support.py](gaia_support.py).
2. `validate` compares the density count below with the retained
   projection counts of [the grid record](gaia-fields.tsv).
3. `select` runs the ranking of the design and prints the candidate table.

**Density count.** The design keeps the predecessor's quantity, the number
of Gaia DR3 sources with G from 10 to 18 whose catalog positions fall
inside the half-open square through the frame WCS. The predecessor
computed it by projecting every row of a cone; this record computes it as
one ADQL `COUNT` over a sky polygon with eight vertices per square edge,
traced through the same WCS. Reference and candidates use the polygon
count alike. The change saves about 1800 full row downloads.

**Validation, before any candidate query.** The polygon count runs on the
five target squares and on every density cone of the grid record whose
index is a multiple of 25 (22 squares), all spent. The method stands if
the largest relative difference from the recorded count is at most 0.005.
Prediction: at most 0.001, since a 17-pixel polygon segment departs from
the WCS edge by far less than a pixel. A failure returns the selection to
the predecessor's cone rows and `detector_count`, with no other change.

**Exclusions.** Every exclusion is a convex hull on the predecessor's common
tangent plane: the 551 projections and 20 prior tiles of the grid record in
each sector's target frame, every selected field, and both crops of every
selected field. Crops of one field may not overlap any field or crop
selected before it, in any sector. A square that leaves the tangent plane
stops the run.

**Registration ceilings.** A G at most 14 cone, 0.1 degree wider than the
square's farthest corner, supplies the stars; its `COUNT` must equal its
rows. `registration_counts` runs on positions propagated to the frame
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

## Prior work

The design rests on a smooth PSF across a CCD. Four published pipelines
assume or measure that, each with its own interpolation (documented; the
preprints are in gororoba-documents-private and -public under
`physics/astrophysics-and-cosmology/`):

| Work | PSF model across the detector | Bearing on the design |
|---|---|---|
| Han and Brandt 2023, TGLC (arXiv:2301.03704v1, sha256 b0d9d1769e969f667bae5dab8010253d59d4ee44bd83a37521a0a65fe4bc576d) | one ePSF per 150 by 150 pixel cutout, 14 by 14 per CCD; Figure 5 shows the ePSF narrowing gradually toward the camera boresight corner | the vendored star model; supports a smooth gradient, qualitatively, in sector 1 |
| Nardiello et al. 2019, PATHOS I (arXiv:1910.03592v1, sha256 a4721f8662e465078b07f64759e1e2fdf6ba07ce1677c04958d1b9a8d3e8c19c) | 9 by 9 regions per TESS image, an empirical PSF in each from bright isolated stars, bilinear interpolation of the four nearest | a TESS precedent for a PSF taken from stars about 228 pixels away |
| Bryson et al. 2010, Kepler PRF (arXiv:1001.0331v2, sha256 db3ccfa7cb092a6aa8ad8a6212f4929adab1f8f7af456c289629e6f3f4ebabf6) | five PRFs per output channel, at the corners and the center, linear interpolation on triangles | linear interpolation over hundreds of pixels in a flight pipeline |
| Anderson and King 2000 (arXiv:astro-ph/0006325v1, sha256 2476a2db69441ec4086441596d2dbc8970ac4ddc434e712fcd9c69fc531ea775) | ePSF tabulated four times per pixel; nine sections per chip for spatial variation | origin of the ePSF the star model uses |

QLP adopted TGLC photometry from sector 94 (Petitpas et al. 2026,
arXiv:2603.22236v1, CC-BY-4.0, in gororoba-documents-public), so sector
104 light curves on MAST already rest on per-section ePSFs.

The bracketing pair is a two-point linear interpolation along one axis,
a special case of the PATHOS and Kepler schemes. Its contribution is the
calibration protocol around it: the response identity, the two gates and
the injection-only reference. A linear term cancels in the pair mean;
curvature does not. A PSF width that varies with the square of the
distance from the boresight leaves a residual proportional to v squared,
which the field gate measures and the crop gate cannot. None of these
works reports a cross-response between remote and local templates, so
predictions 1 and 2 remain unmeasured.
