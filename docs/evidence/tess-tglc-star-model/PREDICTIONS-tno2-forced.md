# Predictions: forced-path recovery of TESS TNO-2 (2010 WD81) in TESS sectors 19, 59, 73 and 86

Status: written 2026-12-19 before any TESS pixel data of this object is fetched. The JPL Horizons
and TESScut sector-list queries below precede it; they read positions and footprints, never pixels.

## Identification

Han et al. (arXiv:2611.18452v1, Table 1) name TESS TNO-2 with a = 62.645 au, e = 0.45106,
i = 16.40040 deg, q = 34.388 au, H_V = 3.6, Pan-STARRS1 nights from 2010 Nov 17. The JPL
Small-Body Database holds 2010 WD81 (orbit solution 2026-12-10, 29 observations 2010 to 2023,
H 3.62, a 63.1 au, e 0.4507, i 16.395 deg, q 34.66 au). Horizons from TESS (500@-95) puts 2010
WD81 at r / Delta = 57.81 / 56.86 au (2019-12-10), 56.66 / 55.72 au (2022-12-10) and 56.27 /
55.32 au (2023-12-21), against Han et al. Table 2 values of 57.8 / 56.9, 56.7 / 55.7 and
56.3 / 55.3 au, at declination +38.9 deg. TESScut places those positions on camera 1 CCD 4,
camera 1 CCD 4 and camera 1 CCD 3, the camera and CCD of each sector in Table 2. The Horizons
3-sigma position uncertainty in 2019 is 2.4 by 0.7 arcsec, against a 21 arcsec pixel.

TESScut also lists sector 86 camera 1 CCD 4 at these positions. Horizons with TESScut puts the
object on that CCD from 2024-12-11 to 2024-12-18 (with 2024-12-16 outside), seven of the 27 days of
sector 86. Han et al. list no sector 86 detection of TESS TNO-2.

## Inputs

- Orbit: JPL Horizons, target `DES=2010 WD81;`, observer TESS (500@-95), hourly ICRF positions
  over each sector.
- Images: four MAST TESScut 84-pixel tiles per sector, assembled into a 140-pixel square centered
  on the path midpoint (`gororoba_quantum/tess/field_reader.read_field`, three-hour bins).
- Star model: Gaia DR3 cone of 0.67 deg about the square's center, TGLC ePSF fit
  (`get_psf`, `fit_cube`, `subtract_star_model`), as `paired_fields.py` runs it.
- Photometry and statistic: `track_amplitudes` with the matched time-symmetric cleaner and
  `paired_contrast` over 84 offset tracks 8 to 48 pixels to each side, as `paired_fields.py`
  scores ED138; complete support first, partial support (at least 60 pixels and half the template
  energy) as the second arm. A sector counts as recovered when its forward score exceeds 3 and its
  time-reversed score lies within (-3, 3).

## Baseline

- Han et al. Table 2, local S/N (blind) and S/N on the orbit: sector 19 10.1 and 10.3; sector 59
  9.7 and 10.6; sector 73 8.8 and 9.5; flux 0.81, 0.88 and 1.02 e-/s.
- The same estimator on ED138 (support-refit.md, complete support) gives forward over published
  ratios 1.40 (sector 12), 0.69 (sector 39) and 0.58 (sector 66); sectors 93 and 104 lose the
  comparison to support geometry (edge rows, missing background support), and sector 12 fails the
  reversal.

## Predictions

- F1 (support): sectors 19, 59 and 73 each keep at least 50 paired bins on at least 40 offsets
  under complete support.
- F2 (forward): each of sectors 19, 59 and 73 gives a forward score in [0.5, 1.5] times the Han
  S/N on the orbit: [5.2, 15.5], [5.3, 15.9] and [4.8, 14.3]; all three exceed 3.
- F3 (reversal): the time-reversed score lies within (-3, 3) in each of sectors 19, 59 and 73.
- F4 (sector 86): the seven-day window on the CCD edge leaves the square outside the science
  pixels or short of support, and the sector scores unavailable.

## Counts against

- F2 below 0.5 times the baseline in a sector that passes F1: a pipeline deficit at TNO-2's
  brightness and crowding (5 deg from the Galactic plane); it is localized before any blind run.
- F3 failure: the offset ensemble does not calibrate that sector, as for ED138 in sector 12, and
  its forward score supports no detection.
- F4 failure in the other direction (a sector 86 forward score above 3 with a reversed score within
  (-3, 3)) is an exploratory TESS detection outside Han et al.'s list and needs its own
  confirmation on fresh controls.

## Exploratory, outside the predictions

A residual stack along the forward path (mean of the cleaned residual in a 21-pixel box about each
bin's predicted position) reports the peak offset from the predicted position in each sector.

## Budget

Twelve tiles for sectors 19, 59 and 73 and four for sector 86, each under 2 GB, on the compute
workstation; the run stops below 100 GiB free.

## Addendum: ED138 path-stack diagnostic (written 2026-12-19, before its first run)

`ed138_stack_diagnostic.py` stacks the cleaned residual of the retained ED138 inputs along the forward and
time-reversed paths in sectors 12, 66, 93 and 104 (sector 93 on the 108-pixel square with row offset 4).

- D1 (controls): in sectors 12 and 66 the forward stack peaks within 1 pixel of the predicted position, with a
  peak at least 5 times the stack's robust scatter outside 4 pixels.
- D2 (deficit sectors): in sectors 93 and 104 the forward stack also peaks within 1 pixel, at least 5 times the
  scatter (ED138 at V 19.6, published S/N 20.0 and 20.7), which places the deficit of support-refit.md in the
  estimator's support rules and masks, not in the path, clock or WCS.
- D3 (reversal): every reversed-path stack stays below 5 times the scatter at its center.

Counts against: a forward peak offset by more than 2 pixels in sector 93 or 104 places the deficit in the path,
clock or WCS; a peak below 5 times the scatter there places it in the photometry itself (star model or cleaning).

## Addendum: complete-support geometry (written 2026-12-19 after the sector 19 and 59 TNO-2 scores, before the count)

`path_photometry.matched_patch` sets to NaN, at each background bin 1.5 to 3 days from the current bin, a disk of
radius 3 pixels about the path position at that bin, and a pixel of the 11-pixel patch needs a finite background
on both sides. For a rate r (pixels per day) along a straight track, the pixels at along-track distance d with
3r - 3 <= d <= 1.5r + 3 fall inside the disk at every later background bin. The complete-patch rule therefore
fails whenever that band reaches the patch, independent of the image.

- G1: a count of complete-support target bins computed from the bin times and the projected path alone, with
  the pixel mask ignored, equals the measured count wherever the mask leaves every patch whole (ED138 sectors 12,
  39, 66 and 104; TNO-2 sectors 19, 59 and 73), within the bins at the square's edge.
- G2: the geometry count is zero in ED138 sector 104 and TNO-2 sector 19.

Counts against: a geometry count of zero where the measured count is positive, or a geometry count far above the
measured count where the mask leaves every patch whole, refutes the band as the cause.

## Addendum: flux sensitivity on partial support (written 2026-12-19 after the forced-recovery scores, before the computation)

The scored forced recovery fails F1 (0, 19 and 12 complete target bins in sectors 19, 59 and 73) and F2 (partial
forward scores 1.42, 1.16 and 2.42); F3 holds on partial support only. The geometry check accounts for F1 and leaves
F2 open, since ED138 sector 93 kept 118 complete bins and still scored -0.74.

The paired contrast is linear in the target amplitude: a source of flux A on the forward track adds c·A to every
target-minus-offset mean, where c is the recovered coefficient (0.997 to 1.000 on partial support in the sector 93
injection of support-refit.md), and leaves the offset scatter unchanged. The expected score of TNO-2 is therefore
S = c·A / (1.4826·MAD), with MAD the median absolute deviation of the 84 partial-support forward offset means in
offsets.tsv. A uses V 21.27 from Horizons, T = V - 0.6 (0.4 to 0.8 for solar to red colors), and 15,000 e-/s at
T = 10, so A = 0.81 e-/s (0.68 to 0.98).

- P1: S < 3 in at least two of the three sectors, on the evidence of the ED138 partial ratios (0.87, 0.36, 0.05 and
  0.08 of the published S/N in sectors 39, 66, 93 and 104).
- Reading: S >= 5 in every sector means the estimator had the depth and the non-recovery counts against the path,
  the identification or the flux scale; S < 3 means the F2 band lay beyond this estimator's reach; between the two
  the outcome is undecided.
- Calibration of the scale: the same formula applied to ED138 sectors 39 and 66 with that object's Horizons V must
  land within a factor of two of their measured partial scores (4.42 and 5.29) before the TNO-2 number counts.
