# Results: the CCD 4 core 0,7 peak is a moving body that no list read here holds

Record: [PREDICTIONS-blind-s19-ccd4-ztf-stack.md](PREDICTIONS-blind-s19-ccd4-ztf-stack.md), committed before any ZTF pixel of the field was fetched and amended before any score. Code: [blind_s19_ccd3_ztf_stack.py](blind_s19_ccd3_ztf_stack.py). The nulls and the
injections were committed with the target cell withheld (22ce9a3da); the cell was then opened once (c7136bf6f). Seed of the injections: `qrng:docs/evidence/anu_qrng/draw-2026-12-26T190001Z.json#0` (value 60008).

A second telescope shows a body on the track of the TESS peak, 34.4 au from Earth. The registered noise prediction C-2 is wrong. The body is uncatalogued as far as the lists below reach. It rested on one season here; [two more seasons and Pan-STARRS1](blind-s19-ccd4-seasons-results.md) have since confirmed it.

## Outcome

| Item | Prediction | Measured | Verdict |
|---|---|---|---|
| C-1 (power) | at least 58 of 64 at r = 21.4 and 32 of 64 at r = 21.8 | 64 of 64 at 21.0, 21.4 and 21.8; 27 of 64 at 22.2 | holds |
| C-2 (the peak) | the target cell stays at or below the largest offset-null cell | S = 12.86 against 9.02 (80 offset cells) and 8.77 (81 reversed cells) | fails |
| Discovery standard | above both nulls, tail p at or below 0.001, both halves at 2.5, point source | p = 1.8e-8 extrapolated from a fitted tail, at most 1 in 81 by rank alone; halves 10.57 and 7.20; width 1.08 of a point source, which 55 percent of the null cells also pass | met |

The best orbit lies 3 arcsec from the TESS track at the middle of the sector and 9 arcsec from it at the ends, at 34.4 au where the TESS search gave 33. A TESS pixel is 21 arcsec.

## Checks after the cell was opened

No prediction precedes these ([blind_s19_ccd3_ztf_identity.py](blind_s19_ccd3_ztf_identity.py)).

- **Steady.** The 112 images on the path fit one flux with chi-square 120.8 for 111 degrees of freedom. 46 of 48 nights are positive, and S is 7.84 without the 8 strongest ([profile.txt](blind-s19-ccd4/ztf-stack/profile.txt), [nights.tsv](blind-s19-ccd4/ztf-stack/nights.tsv)).
- **Alone.** Within 60 arcsec of the path, and more than 8 arcsec from it, no point of the stack passes S = 4.25.
- **In both filters.** S is 10.42 in r and 6.75 in g.
- **Brightness.** Injected bodies return 92 to 95 percent of their flux ([calibrate.txt](blind-s19-ccd4/ztf-stack/calibrate.txt)). With 0.94 the source has r = 22.04 +- 0.12, inside the amended expectation of 22.15 to 21.9.
- **Color.** g = 22.61 +- 0.18 and g - r = 0.57 +- 0.22, ordinary for a distant body. The g fluxes of the tables are in units of g = 23.15, since the code carries an assumed color of 0.65 (`G_MINUS_R`). The first version of this record (26d9fb283) left that
  offset out and gave -0.1 as a point against the body; that was an error of the reading and not of the code.

## Identity

| List | Reach | Answer |
|---|---|---|
| JPL sb_ident ([known.txt](blind-s19-ccd4/ztf-stack/known.txt)) | V to 24, 0.1 degree half-width, 2019-10-22, 2019-12-11, 2020-01-29 | two main-belt asteroids at 253 and 411 arcsec with other motions |
| JPL sb_ident, distant bodies ([sb-ident-distant-3deg.json](blind-s19-ccd4/ztf-stack/sb-ident-distant-3deg.json)) | V to 25, 3 degrees half-width, the same dates | five or six Centaurs and trans-Neptunian objects; the nearest, 2019 BX15, stays at least 2,828 arcsec away |
| JPL sb_ident, comets ([sb-ident-comets-3deg.json](blind-s19-ccd4/ztf-stack/sb-ident-comets-3deg.json)) | no magnitude limit, 3 degrees half-width, the same dates | C/1999 N2 alone, at V 31 and at least 6,633 arcsec away |
| IMCCE SkyBoT, answer read and not retained | 600 arcsec, 2019-12-11 and 2020-01-29; no answer for 2019-10-22 | main-belt asteroids alone; it also misses 2018 PO175 in its own field, so this row excludes little |
| Han and others 2026 (arXiv 2611.18452) | their new objects and candidates, tables 1 to 3 | no candidate in sector 19; their object on this CCD, TESS TNO-2, was 56.9 au away |
| Walton 2026, github.com/dawnstrata/tess-tno-search, read 2026-12-27, not retained | 163 candidates, 150 searched tiles | nearest candidate 40 degrees away |

Not read: observations at the Minor Planet Center that no orbit links, and survey lists that are not public. A catalogued body whose orbit is lost can lie degrees from its listed place.

## What it does not settle

- **One season.** The images span 100 days of 2019 and 2020. The same orbit in another season of ZTF, or in Pan-STARRS1, is the test that a chance alignment or a subtraction fault cannot pass. It needs its own prediction record.
- **The V4 pass of CCD 4** ([peaks](blind-s19-ccd4/V4/peaks-shells-forward.tsv.gz)) reads the peak at 5.28, under its shell threshold of 6.376. A real body can fall there.
- **The later-sector test** of this peak read noise with a family of 31.5 to 34.65 au, which holds 34.4 near its edge, and little power.
- **The orbit.** 100 days fix the distance and leave the size and shape of the orbit open. No element is given.

Nothing has been reported to the Minor Planet Center.

## Retained files

[ztf-stack/](blind-s19-ccd4/ztf-stack/) holds the frame list, the manifest (URL, size and sha256 of 336 archive files), every cell table, the injected bodies, the printed readings before and after opening, and the catalog answers.
