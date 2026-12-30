# TESS TNO-2 forced recovery along the orbit of 2010 WD81

Han et al. 2026 (arXiv:2611.18452v1, Table 2) report TESS TNO-2 at S/N 10.3, 10.6 and 9.5 in sectors 19, 59 and 73.
The record identifies the object with a designated minor planet, measures its path in the TESS frames with
the matched-cleaner estimator of paired_fields.py, and scores the outcome against PREDICTIONS-tno2-forced.md,
whose first version (sha256 f79fa760dac535012ef6ac560e7779c635b541f2ce7c98ee32f373e9b2d806b2, commit 58d7c016f)
precedes every pixel fetch. The owner authorized the forced recovery by the known orbit on 2026-12-19; the blind
sector 19 search stays closed.

## Identification

| Han object | Designation | Evidence | Rejected candidate |
|---|---|---|---|
| TNO-2 | 2010 WD81 | JPL SBDB orbit_id 1, solution 2026-12-10, 29 observations 2010-11-17 to 2023-12-30, H 3.62, a 63.1 au, e 0.4507, i 16.395 deg, q 34.66 au. Horizons with observer TESS (code -95) gives r/Delta 57.81/56.86, 56.66/55.72 and 56.27/55.32 au in sectors 19, 59 and 73, Dec +38.9 deg and V 21.27, equal to Table 2; TESScut places the path on camera-CCD 1-4, 1-4 and 1-3. The 3-sigma position uncertainty in 2019 is 2.4 by 0.7 arcsec. | none |
| TNO-5 | 2026 XZ5 | Horizons r/Delta and camera-CCD equal Table 2 in sectors 19, 60 and 73 | 2025 MS442 |
| TNO-7 | 2025 LK15 | Horizons r/Delta and camera-CCD equal Table 2 in sectors 13, 67 and 105. The JPL solution is dated 2026-12-18 and its 13 observations (2025-06-09 to 2026-07-07) exclude the 2018 and 2021 DECam nights of Han et al., so their statement of 2026-11-10 that the object had no designation stands. | 2014 FV71 (TNO-3; r 43.8 against 39.5 au, path off the science pixels) |

## Footprint census

tess_footprint_census.py projects daily Horizons positions from TESS (2018-07-18 to 2026-12-31) through tess-point
0.9.5.post1 and TESS_orbit_times.csv for sectors 1 to 113 and keeps the days on science pixels
(tess-footprint-census.tsv). It reproduces the sector lists of Han et al. for all four objects, the ED138 control
included, and finds no further science-pixel sector. Sector 86 places 2010 WD81 on CCD 4 only from 2024-12-11 to
2024-12-18 (whole days; the code bound is 2024-12-19 00:00 UTC) at physical columns 2102 to 2126, beyond science column 2092, so F4 holds without a science-square fetch (only the 12-pixel probe cutout). tno2-identification.tsv lists the Horizons and Table 2 distances.

## Why an earlier TESS search missed TNO-2

Rice and Laughlin (arXiv:2010.13791v4) shifted and stacked TESS sectors 18 and 19 for objects at 70 to 800 au. Their search covered every sector 19 FFI, camera 1 CCD 4 included (their section 4.3.1 discards only the Polaris-affected frames of camera 3 CCD 3). Its sector 19 window spans 5 to 58 pixels of motion over about 23 days, matched to circular orbits at 70 to 800 au, and recovers objects reliably only to V 21. The path of 2010 WD81 at 57 au spans 72.8 pixels over sector 19 (about 67 pixels per 23 days) at V 21.27, outside both the rate and the magnitude limits.

## Forced recovery (F1 to F4)

tno2_forced_recovery.py fetches four 140-pixel tiles per sector, fits the TGLC star model and measures the matched
cleaner along the Horizons path with 84 offset tracks (tno2-forced-scores.tsv; retained outputs and their sha256
in tno2-forced-outputs.tsv, inputs in tno2-forced-inputs.tsv).

| Prediction | Sector 19 | Sector 59 | Sector 73 | Outcome |
|---|---:|---:|---:|---|
| F1: at least 50 complete-support target bins | 0 | 19 | 12 | fails in every sector |
| F2: complete forward score in [0.5, 1.5] times Han | none | none | none | fails; partial-support forward scores 1.42, 1.16 and 2.42 lie below 3 |
| F3: absolute reversed score below 3 | partial 0.62 | partial -0.28 | partial -1.05 | holds on partial support only |
| F4: sector 86 unavailable | | | | holds |

The forced recovery yields neither a detection nor an exclusion of 2010 WD81.

## Complete support is a function of the path (G1, G2)

matched_patch blanks a radius-3 pixel disk about the path at each background bin 1.5 to 3 days away and needs every
pixel of the 11-pixel patch to keep a finite background on both sides. A pixel at along-track distance d ahead of
the source loses every later background bin when |d - r dt| <= 3 for all dt in [1.5, 3], which holds for
3r - 3 <= d <= 1.5r + 3, where r is the rate in pixels per day. The patch reaches d = L(theta) = 5 / max(|cos theta|,
|sin theta|) along a track at angle theta, so the complete patch fails at every bin once 3r - 3 <= L(theta): below r = 2.67 pixels per day on a row-aligned track and below 3.12 on the 38-degree track of ED138 sector 104. The condition is sufficient: pixels off the track line, out to the corner reach 5 (|cos theta| + |sin theta|), can also lose every background, and support_geometry.py evaluates the exact lattice condition.

support_geometry.py applies the rule to the bin times and the projected path alone (support-geometry.tsv; its measured columns come from refit-contrasts.tsv and tno2-forced-scores.tsv). The G1
and G2 addendum was written after the sector 19 and 59 scores and before the count, so G2 restates outcomes already
seen for sector 19 and ED138 sector 104; sector 73 was its blind row.

| Field | Rate (px/day) | Angle (deg) | Geometry complete / partial | Geometry with pixel mask | Measured |
|---|---:|---:|---:|---:|---:|
| ED138 12 | 3.245 | 177.6 | 70 / 103 | 70 / 103 | 70 / 103 |
| ED138 39 | 3.133 | 178.4 | 115 / 143 | 107 / 143 | 107 / 143 |
| ED138 66 | 3.055 | 177.8 | 84 / 118 | 84 / 118 | 84 / 118 |
| ED138 93 | 3.108 | 177.2 | 118 / 162 | 118 / 162 | 118 / 162 |
| ED138 104 | 2.777 | -38.3 | 0 / 148 | 0 / 148 | 0 / 148 |
| TNO-2 19 | 2.649 | -179.4 | 0 / 163 | 0 / 163 | 0 / 163 |
| TNO-2 59 | 2.736 | 179.6 | 19 / 175 | 19 / 175 | 19 / 175 |
| TNO-2 73 | 2.728 | -179.6 | 12 / 112 | 12 / 112 | 12 / 112 |

G1 as registered covers the complete counts of seven named fields: six match from the geometry alone, and ED138 sector 39 differs by 8 bins. Post hoc, the pixel mask (2520 bleed pixels in that field) accounts for all 8, and with the mask the complete and partial counts of all eight fields match (16 of 16). G2 holds. The deficit of F1 and the zero complete bins of
ED138 sector 104 follow from the slow rate and the track angle; the pixel mask adds only the 8 bins of sector 39. The geometry explains F1 only: ED138
sector 93 keeps 118 complete bins and still scores -0.74.

support_geometry.py omits the energy rule of patch_amplitude (a partial patch whose centered template keeps less
than half the full energy returns NaN), so its partial count bounds the estimator's from above; on these eight
fields the two agree.

At opposition a body on a circular orbit at heliocentric distance R moves retrograde at 3548 (1 - R^-1/2) / Delta
arcsec per day, Delta = R - 1 in au, which is 169 (1 - R^-1/2) / Delta pixels per day at 21 arcsec per pixel. The
row-aligned limit r = 2.67 falls at Delta near 55 au (inference). 2010 WD81 at Delta 56.9 gives 2.58 by the formula and 2.65 measured; sector 19 straddles its opposition (RA 79 deg against solar RA 259 deg near December 10), and on its eccentric orbit the tangential speed at r 57.8 au is 0.93 of circular (a(1 - e^2) = 50.3 au), which raises the computed rate to 2.61; the remaining 1.5 percent lies within the plate-scale variation across the camera (inference). The complete-support projection therefore loses
objects beyond roughly 55 au, the regime the blind search targets.

## Flux sensitivity (P1)

The star model weights each Gaia star's ePSF by tess_flux_ratio, its TESS flux over that of the brightest in-frame
star (star_source.py), and the matched cleaner fits the median fitted ePSF, so a track amplitude of 1 equals that
star. A source of TESS magnitude T has amplitude 10^(-0.4 (T - T_min)), and the paired contrast shifts every
target-minus-offset mean by that amplitude, so its expected score is the amplitude over 1.4826 times the MAD of the partial-support forward offset means (84 offsets; 69 in ED138 sector 93). flux_sensitivity.py takes V from Horizons (observer TESS) at the median
bin time and T = V - 0.6, with 0.4 and 0.8 as the color bounds (flux-sensitivity.tsv). The P1 addendum states the
amplitude as 0.81 e-/s; the retained offset means (about 6e-5) showed before the computation that the amplitude unit
is the flux ratio, so flux_sensitivity.py applies the addendum's formula and decision rule in that unit.

| Field | V | Expected score (T = V - 0.6) | Range | Measured partial forward / reverse | Published S/N |
|---|---:|---:|---:|---:|---:|
| ED138 12 | 19.59 | 2.54 | 2.11 to 3.05 | 16.07 / 9.70 | 9.9 |
| ED138 39 | 19.60 | 2.46 | 2.05 to 2.96 | 4.42 / -0.85 | 5.1 |
| ED138 66 | 19.62 | 3.04 | 2.53 to 3.65 | 5.29 / 1.36 | 14.6 |
| ED138 93 | 19.63 | 2.33 | 1.94 to 2.80 | 1.07 / -0.82 | 20.0 |
| ED138 104 | 19.67 | 2.64 | 2.20 to 3.18 | 1.72 / -0.48 | 20.7 |
| TNO-2 19 | 21.27 | 1.67 | 1.39 to 2.01 | 1.42 / 0.62 | 10.3 |
| TNO-2 59 | 21.19 | 0.80 | 0.67 to 0.96 | 1.16 / -0.28 | 10.6 |
| TNO-2 73 | 21.15 | 1.12 | 0.93 to 1.35 | 2.42 / -1.05 | 9.5 |

The calibration rule of P1 holds: the measured partial scores of ED138 sectors 39 and 66 are 1.80 and 1.74 times the
expectation, inside the factor of two. P1 holds: the expected TNO-2 score lies below 3 in all three sectors. Scaled by the calibration ratios (1.74 to 1.80) the expectations become 2.9 to 3.0, 1.4 and 2.0, so sector 19 reaches the threshold. Inference: the F2 band, set from the published S/N, lay beyond the reach of this estimator. The measured TNO-2 scores lie within 1.3 score units of the expected depth, sector 73 the farthest (2.42 against 1.12). The published
S/N exceeds the expected score of this estimator by 2.1 (ED138 39) to 13 (TNO-2 59).

## Path-stack diagnostic (D1 to D3)

ed138_stack_diagnostic.py stacks a 21-pixel box of the cleaned frames along the forward and reversed paths
(ed138-stack-diagnostic.tsv). Sectors 66 and 104 ran from the revision before the All-NaN warning filter, whose
numeric path is unchanged; sectors 12 and 93 ran after it.

| Sector | Forward peak (dx, dy) | Peak / scatter | Center / scatter | Reversed center / scatter |
|---|---|---:|---:|---:|
| 12 | (9, 3) | 22.6 | 4.08 | 6.17 |
| 66 | (5, 0) | 16.7 | 4.03 | 0.71 |
| 93 | (4, -5) | 16.6 | 0.81 | -0.24 |
| 104 | (1, 10) | 6.9 | 3.58 | -0.18 |

D1 fails: neither control peaks within 1 pixel. D2 fails, and D3 holds in 66, 93 and 104 and fails in 12, the sector
whose paired contrast also fails its reversal. In the row-aligned sectors 12, 66 and 93 the peaks sit on streaks along the track present in the forward and reversed stacks alike (visual reading of the stack images): static-star residuals smear along the track in a comoving stack. The sector 104 peak at (1, 10) lies off its -38-degree track. The diagnostic fails on its
known-good controls, so D2 carries no information on sectors 93 and 104, and the 5-pixel offset of sector 66 reads as
streak structure (inference from the stack images), with no bearing on the path, clock or WCS. The TNO-2 stacks of tno2_forced_recovery.py average the
star-subtracted residual without the temporal cleaner, so their peaks at (4, -2), (9, -10) and (8, 10) carry the
static-residual streaks in full and compare with neither the ED138 stacks nor the predicted position.

## Open items

- Sensitivity gap: the published on-orbit S/N exceeds the expected score of this estimator 6.2, 13 and 8.5 times in TNO-2 sectors 19, 59 and 73 (3.5, 7.5 and 4.8 at the ED138 calibration ratio 1.77), and exceeds the measured partial forward score of ED138 1.15 times in sector 39 and 2.8 times in sector 66. Hypothesis: star-subtraction residual structure (the comoving-stack streaks of D1 to D3) dominates the offset scatter.
  Falsifier: the propagated per-bin photometric error of the same fields reaches the offset MAD.
- Flux scale (derived): at 15,000 e-/s for T = 10 the expected TNO-2 amplitudes are 0.81, 0.88 and 0.90 e-/s against
  the measured 0.81, 0.88 and 1.02 of Han et al. Table 2. On ED138 the estimator recovers 1.74 to 1.80 times the
  V-derived amplitude in its own unit, so its template normalization carries an unexplained factor near 1.75; the
  check that separates it is the median ePSF kernel sum in e-/s against 15,000 x 10^(-0.4 (T_min - 10)) per field.
- Conjectures for the gap, each with its cheapest test: equal weighting over patches of 60 to 121 pixels inflates
  the MAD (reweight the retained offset means by paired bins); the offset MAD measures smooth spatial structure
  across offsets (compare the MAD of adjacent differences with the level MAD); a common mode at the target position
  (score displaced blank tracks); and the published number is an inverse-variance statistic on TICA images (an
  inverse-variance path S/N on the same residual cube).
- Rate-scaled background window (proposal): a window starting at (L(theta) + 3) / r days restores complete support
  for slow tracks. It needs its own forecast and fresh sectors (2026 XZ5 in 19, 60 and 73; 2025 LK15 in 13, 67 and
  105), since sectors 19, 59 and 73 are spent on 2010 WD81.

## Reproduction

On the compute workstation, from this directory, with the remote-epsf environment:

    tno2_forced_recovery.py horizons OUT; tno2_forced_recovery.py plan OUT
    tno2_forced_recovery.py fetch OUT; tno2_forced_recovery.py cone OUT
    tno2_forced_recovery.py run OUT 19   (and 59, 73)
    support_geometry.py tno2 OUT 19      (and 59, 73; support_geometry.py ed138 N from a retained ED138 sector)
    flux_sensitivity.py OUT CONTROLS
    ed138_stack_diagnostic.py N OUT      (from a retained ED138 sector)
    tess_footprint_census.py OUT "2026 ED138" "2010 WD81" "2026 XZ5" "2025 LK15"

The reader findings on the TNO-2 forced recovery and their dispositions live in [the review record](../../archive/reviews/tno2-forced-recovery/record.md).
