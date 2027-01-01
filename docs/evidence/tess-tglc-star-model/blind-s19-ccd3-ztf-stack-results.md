# Results: the CCD 3 core 5,7 peak is the trans-Neptunian object 2018 PO175

Record: [PREDICTIONS-blind-s19-ccd3-ztf-stack.md](PREDICTIONS-blind-s19-ccd3-ztf-stack.md), committed before any ZTF pixel was fetched. Code:
[blind_s19_ccd3_ztf_stack.py](blind_s19_ccd3_ztf_stack.py). The nulls, the injections and the control were committed with the target cell withheld
(6eb10d8e7); the cell was then opened once (1be5d56a7). Seed of the injections: `qrng:docs/evidence/anu_qrng/draw-2026-12-25T234530Z.json#0` (value 48950).

The blind search of TESS sector 19 found a real body, at JPL magnitude V 22.0 and 39.4 au. The registered noise prediction Z-2 is wrong.

## Outcome

| Item | Prediction | Measured | Verdict |
|---|---|---|---|
| Z-3 (control) | 2007 XV50 exceeds its largest null cell within 3 arcsec of its JPL position at T0 | S = 28.55 against 12.61, 0.08 arcsec away; 46.00 au against 45.94 in JPL | holds |
| Z-1 (power) | at least 58 of 64 at r = 21.4 and 32 of 64 at r = 21.8 | 64 of 64 at 21.0, 21.4 and 21.8; 30 of 64 at 22.2 | holds |
| Z-2 (the peak) | the target cell stays at or below the largest offset-null cell | S = 12.29 against 8.29 (80 offset cells) and 8.02 (81 reversed cells) | fails |
| Discovery standard | above both nulls, tail p at or below 0.001, both halves at 2.5, point source | p = 2.8e-8 extrapolated from a fitted tail, at most 1 in 81 by rank alone; halves 10.51 and 4.15; width 1.01 of a point source, which about half of the CCD 4 null cells also pass | met |

- The largest null cell of the control's field, 12.61, lies on 2007 XV50 itself: its best track runs within 3 arcsec of that body on 12 nights. The next is
  8.16.
- The target's null cells show no trend with their offset (correlation 0.08).
- The best orbit lies 1 arcsec at T0 from where the fitted TESS track puts the body as seen from Palomar, at 39.5 au.
- Recovery does not rest on neighboring injections, whose tracks can cross a cell. Read on their own orbits, without the nights when another injected body
  or the target passes within 8 arcsec, 64, 64, 64 and 52 of 64 exceed the bar at the four magnitudes ([calibrate.txt](blind-s19-ccd3/ztf-stack/calibrate.txt)). The search
  recovers fewer at 22.2 because its rounding to whole pixels and rate steps costs about 15 percent of S.
- **The code changed after the opening, in the readings made beside S.** The halves and the stacked width used linear resampling; with cubic resampling, as
  the filter uses, and each image's own weight in the comparison they are 11.14, 4.29 and 1.01 ([verdict.txt](blind-s19-ccd3/ztf-stack/verdict.txt)). [opened.txt](blind-s19-ccd3/ztf-stack/opened.txt)
  keeps the first reading, and all four tests pass in both. Later guards cover an image without data, a cell no image covers and a stamp
  without images. None of them acts on a search map or a verdict here, and every offset and reversed cell is covered. A guard for a reversed null that was not run changes
  the control's reading to "above every offset cell; discovery standard not evaluated", since only the target's reversed null was run. The search, its cells and S are those of the opening.
- The wording of the amendments was corrected after the opening as well: the control's filter maps had been built and their noise read when they were written.

## Checks after the cell was opened

No prediction precedes these ([blind_s19_ccd3_ztf_identity.py](blind_s19_ccd3_ztf_identity.py)).

- **Steady.** The 89 images on the path fit one flux with chi-square 103.5 for 88 degrees of freedom. 37 of 40 nights are positive, and S is 7.12
  without the 8 strongest ([profile.txt](blind-s19-ccd3/ztf-stack/profile.txt), [nights.tsv](blind-s19-ccd3/ztf-stack/nights.tsv)).
- **In both filters.** S is 11.21 in r and 4.75 in g.
- **Brightness.** The flux on the path gives r = 21.96 +- 0.10 and g = 22.99 +- 0.22. Injected bodies return 90 to 94 percent of their flux (medians at
  the four magnitudes), which puts the source at r = 21.9 +- 0.1, with g - r = 1.0 +- 0.2.

## Identity

JPL sb_ident returns 2018 PO175 at 0.46, 1.71 and 1.00 arcsec from the stack's track on 2019-10-22, 2019-12-11 and 2020-01-29, at V 22.0 to 22.1
([known.txt](blind-s19-ccd3/ztf-stack/known.txt)). JPL Horizons tracks of that body compare as follows ([compare.txt](blind-s19-ccd3/ztf-stack/compare.txt)):

| Track | At T0 | Median | Largest |
|---|---:|---:|---:|
| TESS peak, blind search, 25 days | 2.82 arcsec | 2.88 | 6.09 |
| ZTF stack, 100 days | 1.71 arcsec | 1.21 | 1.80 |

A TESS pixel is 21 arcsec. The search put the peak at a trial distance of 36.3 au; the body was 39.41 au from Earth, 40.35 au from the Sun.

- **It is no new object.** The Minor Planet Center lists 46 observations of 2018 PO175, all from ZTF, the first from 2018-08-12
  ([mpc-observations.tsv](blind-s19-ccd3/ztf-stack/mpc-observations.tsv)).
- **The search did not use it.** The sb_ident answers retained from 2026-12-21 cover this position to V 24 at eight epochs and do not hold the name
  ([sb-ident.json.gz](blind-s19-ccd3/vetting/sb-ident.json.gz)). JPL's orbit of today cites MPEC 2026-Y106, dated 2026-12-22
  ([catalogs.txt](blind-s19-ccd3/ztf-stack/catalogs.txt)).
- **The two detections differ in independence.** The TESS peak is independent of the catalog. The ZTF stack reads the survey that supplied every
  published observation of the body, so it confirms the peak and adds no independent evidence for the body.
- IMCCE SkyBoT does not list the body at any of the three epochs ([skybot.txt](blind-s19-ccd3/ztf-stack/skybot.txt)), so the identity rests on JPL and the Minor Planet
  Center.

### Against the bodies of Han et al.

Comparison of 2026-12-31 with Tables 1 to 3 of arXiv 2611.18452v1, for this peak and for the body of
[CCD 4](blind-s19-ccd4-seasons-results.md) (a 39.39 au, e 0.108, i 16.79 degrees, perihelion 35.14 au). Neither is among
the eleven TNOs or the eight candidates.

- Two of the TNOs were seen in sector 19. TESS TNO-2 (camera 1 CCD 4, 56.9 au, a 62.6 au, i 16.40 degrees) is
  2010 WD81, which the search of CCD 4 recovers as a catalogued body. TESS TNO-5 (i 24.30 degrees) stood on camera 1
  CCD 1, which has not been searched here.
- Of the nine others only TESS TNO-9 (i 16.70 degrees, a 39.22 au) has an inclination within 1 degree of either body. It
  lies near the body of CCD 4 in both elements and differs in eccentricity (0.239 +- 0.003 against 0.108) and in distance
  from the Sun: 31.2 au, inside that body's perihelion.
- No candidate was seen in sector 19. 2018 PO175 (i 17.77 degrees) and the body of CCD 4 never come nearer than 36.8 and
  35.1 au. Candidates 1, 2, 3 and 7 stood at 26.5 to 34.7 au. Candidates 4, 5, 6 and 8 have inclinations of 37.2, 24.0,
  12.1 and 23.6 degrees.

The paper names no body at either place, and the comparison does not say whether its search passed over them.

## What changes

- The reading "consistent with noise" in [the cross-sector results](blind-s19-ccd3-cross-sector-results.md) is superseded. That test had no power at this flux, as
  its own recovery table says, and its orbit family spans 34.65 to 38.115 au, while the body was 39.4 au away: the family did not hold it.
- The peak passed the search's threshold as a true positive at JPL V 22.0, about 0.6 magnitudes fainter than 2007 XV50, the control (V 21.4).
- The TESS flux of 0.60 to 0.75 e/s reads V 21.8 to 21.56 on the record's scale, 0.2 to 0.4 magnitudes brighter than JPL's V. A selected peak is biased
  high, and a red body is brighter in the TESS band; these data do not separate the two.
- A catalog check is dated: JPL's service did not list the body here on 2026-12-21 and listed it five days later. A peak that survives vetting needs the check
  repeated before it is closed. The vetting code holds that rule since 2026-12-31: `blind_s19_ccd3_vet.py known DEST --closing DATE` stops on
  an answer older than the closing day or without a day, as the retained answers of 2026-12-21 are.

## Limits

Some numbers were read in the session and have no retained file: in the prediction record the 20.3 arcsec of 28 recovered bodies and the 98 images, and in its
amendments the ten images and the 21 times. No verdict rests on them. The record's 10.6 arcsec for 2007 XV50 compares the shape of its TESS track alone; with its position the
peak lies up to 15.70 arcsec from JPL over the sector, median 8.09 ([control.txt](blind-s19-ccd3/ztf-stack/control.txt)), inside the search radius of 24.

The stack holds for bodies on the peak's track; it is no survey of the field. The S of each image scatters by 1.14 where independent noise gives 1.00, which the
null cells carry too. The injected bodies come from the same orbit family the search covers; the control is the independent check of the code.

## Retained files

[ztf-stack/](blind-s19-ccd3/ztf-stack/) holds the frame lists, the manifests (URL, size and sha256 of 580 archive files; the images are not kept
here), every cell table, the injected bodies, and the printed verdicts before and after opening.
