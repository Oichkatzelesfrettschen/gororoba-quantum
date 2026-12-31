# Project Hephaistos Dyson-sphere candidates: contaminant ledger and TESS limits

Tag convention: [P] marks a paper statement, [M] a measurement made here, [I] repository interpretation.

## Question

Project Hephaistos named ten M dwarfs (A to J) whose WISE W3 and W4 fluxes exceed a stellar photosphere. Does
anything in the archive or in TESS still leave room for a circumstellar origin, and which background object
explains each excess? The trigger was a news item of 2026-12-17 on the MNRAS version of Ren et al. 2026. That item
presents D, E, F and I as uncontaminated. It omits the JWST result for D and E.

## Sources

| Key | Paper | Read |
|---|---|---|
| Suazo2024 | Project Hephaistos II, MNRAS 531, 695-707, doi 10.1093/mnras/stae1186 | Crossref record only |
| Ren2024 | arXiv:2405.14921v1, radio counterparts of A, B and G | PDF in full (3 pages): Table 1, Sections 2 and 3 |
| Blain2024 | arXiv:2409.11447v1, WISE galaxy confusion | PDF in full (6 pages): Section 3 and footnote 6 for the densities |
| Ren2025 | MNRAS 538, L56-L61, doi 10.1093/mnrasl/slaf006 (arXiv:2501.05152v4), e-MERLIN and EVN imaging of G | PDF of the arXiv v4 in full (6 pages): Tables 2 and 3, Sections 3 and 4 |
| Ren2026 | MNRAS 554, doi 10.1093/mnras/stag1558 (arXiv:2607.03619v7) | v7 Tables 1, 4-6, 10 and 12, Sections 4 and 5.1; v1 Sections 3-6. v7 corrects the AllWISE epochs of A to F |
| Zackrisson2026 | Project Hephaistos IV, arXiv:2607.09460v1, JWST GO 7199 MIRI imaging and spectroscopy of D and E | PDF in full (13 pages): Tables 1 to 3, Sections 2 to 6 |
| Korn2026 | Project Hephaistos III, arXiv:2607.25701v1, photometry, ALFOSC spectra, TESS | Tables 1, 3 and 4, Discussion |

Crossref resolves all three MNRAS DOIs to the cited titles and lists no retraction or correction notice (2026-12-30).

## Candidate ledger

[candidates.tsv](candidates.tsv) holds one row per candidate: Gaia DR3 and TIC identifiers, Tmag, the distance as
1/parallax, the dust temperature and covering factor of the Suazo2024 fit as tabulated in Korn2026, the Ren2026 v7
class, the named interloper and the status.

- [P] Ren2026 v7 classes: B and C strong; A suggestive; H and J ambiguous; D, E, F and I weak; G excluded as the
  VLBI-confirmed AGN of Ren2025.
- [P] Zackrisson2026: no mid-infrared excess belongs to the stars D and E. Each excess comes from a galaxy about 1
  arcsec away. The star separates from its galaxy in F560W and F1000W for D, with a lower limit in F1500W, and in
  F560W alone for E (Table 2). D's galaxy lies at z = 0.922 +- 0.002 (Section 4.1), is point-like in imaging (Section
  4.2.2) and falls in Spoon class 2A, an obscured AGN (Section 4.3, from the values of Table 3). The authors call it
  consistent with a Hot DOG, on its colors, class and dust temperature of 92 +- 10 K, with mid-infrared fluxes fainter
  than those of the Hot DOGs known at z below 1 (Section 6). E's is a clumpy starburst at z = 0.4104 +- 0.0003 (class
  1C). In W4 the catalog flux of E is brighter than the synthetic MIRI photometry by 1.25 +- 0.31 mag, about 4 sigma,
  which stays unexplained (Table 1).
- [P] Zackrisson2026, Figure 1: the W3 centroids lie 0.75 +- 0.22 arcsec (D) and 1.50 +- 0.24 arcsec (E) from the
  stars, toward the galaxies. Its Section 5.2 counts the centroid method as no evidence of an interloper for D and
  marginal evidence for E.
- [P] Ren2025, Table 3: the VLBI core of G holds 13.69 +- 0.12 mJy at 5 GHz with a fitted brightness temperature of
  (2.30 +- 3.18) x 10^8 K. The flat core spectrum, printed as an index of 0.02 +- 0.06, and the triple structure at
  1.5 GHz support an AGN without it. [I] The fit error exceeds the value, so the bound of 10^8 K that the paper states
  is not significant. [M] The Table 3 fluxes give an index of -0.02 +- 0.06 for S proportional to frequency to the
  index.
- [P] Korn2026: the five ALFOSC spectra (A, D, H, I, J) show no youth; only I has H-alpha emission, EW about
  -2.8 A, read as activity. The authors now take red background galaxies as the leading explanation for all ten.
- [I] Status: six candidates (B, C, D, E, G and, through its flat radio source, A) have a named or resolved
  background object; H has a catalogued galaxy about 3 arcsec from the W3 centroid, and J an uncatalogued red source
  3.35 arcsec from it beside a Legacy galaxy; F and I have none.

## Sensitivity of the WISE centroid test

[M] For a Rayleigh control scale sigma_R, a radial offset r is exceeded by chance with probability S(r) =
exp(-r^2 / (2 sigma_R^2)). The threshold is S = p = 1.35e-3, the upper tail of a normal variable at 3 sigma, so
r = sigma_R sqrt(-2 ln p) = 3.635 sigma_R. The score of an offset is the normal deviate with upper tail S(r): it is 3 at
the threshold and negative when more than half of the chance offsets are larger. With the v7 Table 10 scales
([rayleigh-blind-radius.tsv](rayleigh-blind-radius.tsv), `python hephaistos_tess.py rayleigh`):

| Band | r_3sigma range over A-F and H-J (arcsec) |
|---|---|
| W1, W2 | 0.58 to 2.04 |
| W3 | 5.42 to 12.87 |
| W4 | 8.54 to 12.00 |

A W3 centroid shifted by a full 1 arcsec scores between -1.76 and -0.84 sigma. Every W3 and W4 scale exceeds
0.85 arcsec, so such a shift scores below zero in both bands and passes any positive threshold. [I] The W3/W4 test cannot flag the
~1 arcsec blends that JWST found behind D and E: D and E passed it as weak, as F and I do. A red galaxy faint in
W1/W2 leaves the sensitive bands untouched. The weak class of F and I is therefore no evidence against a
background galaxy within a few arcsec.

## TESS variability of F and I

Korn2026 built eleanor light curves and found no significant periodicity. TESScut now returns sectors 98 and
106-109 for F and sector 72 for I, after that analysis.

Method ([hephaistos_tess.py](hephaistos_tess.py), `fetch` then `planefit`; inputs by sha256 in
[tess-inputs.tsv](tess-inputs.tsv) for the first pass and [tess-inputs-planefit.tsv](tess-inputs-planefit.tsv) for the
plane fit; the estimators of the plane-fit pass are
[tess.aperture_variability](../../../gororoba_quantum/tess/aperture_variability.py)):

1. 11 x 11 TESScut cutouts. `tess.astrometry.propagate_catalog_positions` places the Gaia DR3 position at each
   sector's median epoch, the propagation that Ren2026 applies to the AllWISE epoch.
2. QUALITY = 0 cadences; a 3 x 3 aperture on the star; per cadence a plane in pixel coordinates, fitted to the sky
   pixels more than 3 px from the star outside the control apertures, without bright pixels and with one clip.
3. Up to eight 3 x 3 control apertures 4 px from the star. The dip and periodogram maxima and the noise floor take
   the controls fainter than the target; the flare test takes all of them.
4. 2 h medians with a 26 h running median; the most negative 6 h mean in residual sigma; Lomb-Scargle from 0.1 to
   13 d on the 2 h medians, ahead of the running median, with the Baluev false-alarm probability; flare pairs, two
   cadences in a row above 5 sigma of a 12 h running median, classed as moving, shared or unexplained.

[M] Results ([tess-variability-planefit.tsv](tess-variability-planefit.tsv)):

- F: 2 h fractional rms 0.55 to 2.26 percent; excess over the eligible controls at most 0.43 percent (sector 108).
  Interior Lomb-Scargle peaks fall at 7.65 d (sector 5, false-alarm probability 0.34), 4.82 d, 7.33 d and 9.41 d.
  One flare pair is unexplained (sector 98). The plane raises the 2 h rms of sector 5 from 0.74 to 2.26 percent.
- I: 2 h fractional rms 0.98 to 2.10 percent. The flare pairs are two shared (sector 8), one moving (sector 45), one
  shared (sector 46) and 64 moving (sector 72).
- Periodogram (highest peak of each sector): no sector has a peak that is above every eligible control, below 12.5 d
  and under a false-alarm probability of 1e-3. The peaks of I sectors 8 (0.093 against 0.079) and 46 (0.171 against 0.156) are above every
  eligible control; both sit at the 13 d edge. Sector 46's (false-alarm probability 1.9e-9) is excluded by the 12.5 d
  cutoff alone. Sector 8's has a false-alarm probability of 1.5e-2, and its flank stays above the control maximum down
  to 12.35 d (0.083 against 0.079, false-alarm probability 0.048), where the false-alarm criterion alone excludes it.
  The highest power below 12.5 d meets the criterion in no sector.
- Dips: the deepest 6 h target excursion is deeper, in its own sigma, than that of every eligible control in F
  sector 98 (-82.9 against -74.7), I sector 8 (-4.7 against -3.3) and I sector 46 (-164.5 against -101.1).
- Limits, where the target stays inside its controls: a 6 h dip deeper than the worst control excursion is absent
  above 2.3 to 6.3 percent in F sectors 32 and 106-109 and above 20.3 percent in sector 5; above 4.8 percent (I,
  sector 45), 7.0 percent (sector 35) and 47 percent (sector 72). The 26 h running median removes dips of about
  13 h and longer.

[tess-diagnostics.tsv](tess-diagnostics.tsv) (`diagnose`, the same cutouts) holds the flare-pair counts, the powers
below 12.5 d, the dip windows and the sector 45 cadence fluxes quoted here.

The first pass ([tess-variability.tsv](tess-variability.tsv), `measure`) subtracted a flat sky median, took windows
in samples and compared flare pairs by sector totals. Of its 58 pairs of I in sector 72, 57 follow a source that
moves across the cutout, which its total for one control (141) did not separate from the star. Its six pairs of sector 45
follow a background gradient after the data gap: they are seven cadences, TJD 2539.198-2539.240, at 521 to 610 e/s
per pixel against a sector median of 187. Over the eleven cadences to TJD 2539.268, the target's median rises from
40.8 to 59.1 e/s and that of one control from 0.8 to 11.8, a difference of 7.3 e/s. The plane leaves one of the six, the first, which the track rule classes as moving. The
64 moving pairs of sector 72 lie at TJD 3271.524-3271.670, during the crossing. Its statement on periodogram
peaks omitted I sector 8, 0.064 against a control maximum of 0.062 at a false-alarm probability of 0.35.

Against the first pass, the second pass's sky model, windows and control cut lower the 6 h dip limit in seven sectors
and raise it in F sector 5 (16 to 20 percent) and I sector 35 (2.6 to 7.0 percent). F sector 98 and I sectors 8 and 46,
where the target dips below its controls, support no limit.

[I] Between 0.1 and 12.5 d, TESS shows no rotation period of F or I that meets the periodogram criterion below. The
criterion leaves out the band from 12.5 to 13 d, where I sectors 8 and 46 peak above their controls, and a period
beyond 13 d is outside the search. It does not support the wider reading of no flare
or dip beyond the controls: the predictions below count one flare pair and three dips against it, and the next
section reads them. TESS cannot address a background galaxy: one TESS pixel is 21 arcsec, and an optical
counterpart like G's (r = 24.2 AB) is below 0.1 percent of a G = 16 star in the TESS band.

[M] Synthetic sensitivity check (`tests/test_tess_hephaistos_variability.py` fixture, 16 d, 10 percent semi-amplitude
at 5 d): the periodogram returns 5.03 d at power 0.935 against a control maximum of 0.073. The 26 h running median
cuts the same sinusoid's rms to 10 percent, so the 2 h rms and excess columns see about a tenth of such variability
while the periodogram sees all of it. The remainder still reads as a dip: -5.06 against a worst control of -3.15. In a
sweep of the amplitude the dip criterion is first met between 5 and 6 percent, where the periodogram power is 0.79 to
0.84. So an excess dip alone is no dimming event, and a rotation that causes one also shows in the periodogram.
[I] The dip of I sector 8 stands beside a highest power of 0.093, so a rotation of this kind does not explain it. A rotation signal counts only above the sector's control maximum, 0.05 to 0.75.

## Second pass: predictions

Written 2026-12-30, before the second pass reads a cutout. The second pass changes the method of the table above and
writes a new table. The first table and its command stay.

- Sky: a plane in pixel coordinates replaces the flat median. Each cadence fits it to the sky pixels of the first
  pass, without the pixels whose time median lies more than 5 MAD-scaled deviations above the sky median. The fit
  drops residuals beyond 3 such deviations once and repeats.
- Apertures: a cadence with a missing pixel in an aperture leaves that aperture's series.
- Windows: the 26 h running median of the 2 h bins, the 6 h dip window (three bins inside 4 h) and a 12 h running
  median for single cadences are spans of time.
- Flare pairs: two cadences in a row above 5 sigma. A pair is moving when a source above 5 pixel sigma, followed from
  the target aperture in steps of at most 1.5 px within 6 h, reaches 3 px between two of its positions. A pair that
  is not moving is shared when a control aperture is above its own 5 sigma on either cadence. The rest are
  unexplained.
- Controls: an aperture at least as bright as the target leaves the dip and periodogram maxima and the noise floor.
  Every control stays in the shared-pair test. A dip depth limit above 1 reads "no limit".

The present conclusion is no rotation, flare or dip of F or I beyond the controls. Any of these counts against it:

- an unexplained flare pair in any sector;
- a 6 h dip of the target deeper, in its own sigma, than that of every control left in the maxima;
- a periodogram peak above every such control, below 12.5 d, with a false-alarm probability under 1e-3.

A sector with no control left supports no dip or rotation statement. Known before this run: the first table; the
brightest pixel of I moves across the cutout during the pairs of sector 72; a background gradient follows the data gap
before the pairs of sector 45; and a trial plane fit gives depth limits near 4 percent for I in sectors 8 and 45.

## Second pass: results

[M] The predictions count against the conclusion in three sectors: F sector 98 (flare pair and dip), I sector 8 (dip)
and I sector 46 (dip). The periodogram criterion is met in no sector. The first pass's dips all stayed inside its
controls; the two readings differ in the sky model, the windows and the control cut.

The following reading is exploratory: it was made after the run and changes no threshold.

- F sector 98, TJD 3991.0-3991.3: the sky is 1051 to 1218 e/s per pixel, reaching above the sector's 99th percentile
  (1042).
  The plane-subtracted target stays below zero during the flare pair, and the two controls in the target's column
  fall by 172 and 184 e/s in the dip window. [I] Scattered light that a plane does not fit explains both.
- I sector 46, TJD 2566.30: the excursion is 58 e/s on a star of 33 e/s, so it is not a dimming of the star. The sky
  is 1106 e/s per pixel against a 99th percentile of 950.
- I sector 8, TJD 1535.13: 1.8 e/s, 3.9 percent of the star, under an ordinary sky 0.1 d from the edge of a data
  segment, against three controls. It stays unexplained. An occultation reading needs the same dip in a pixel-level
  model of the star that leaves the sky around it flat.

## Falsifiers and next measurement

- A background galaxy within a few arcsec of F or I predicts a second MIRI source and a galaxy spectrum, as for D
  and E. A stellar-position source with a smooth 100-180 K continuum and no PAH or fine-structure lines would
  survive. JWST GO 7199 observes D and E and includes neither F nor I (Ren2026 v7, Section 5.1.4).
- z and near-infrared imaging deeper than the Legacy DR10, VHS and UHS images that Ren2026 Section 4 inspects, at
  the W3 centroid positions of Table 6, tests H and J: a catalogued galaxy sits about 3 arcsec from the centroid of H,
  and an uncatalogued red source 3.35 arcsec from that of J.
- Chance alignment: within 3.25 arcsec the known Hot DOG density does not account for the candidates. With N = 5e6
  stars, a radius r and a density n, the expected number is N pi r^2 n. At r = 3.25 arcsec it is 0.4 for the 0.032 per
  square degree of Assef et al. (2015) and 1.3 for the 0.1 of Blain2024. The seven candidates of Suazo2024 need 0.55
  per square degree and the ten of the ledger 0.78; at 1 arcsec, seven need 5.8 and ten 8.3. Blain2024 rounds 2220
  sources over 70 per cent of the sky, 0.077 per square degree, up to 0.1, and reaches a handful by taking r = 5 to 6
  arcsec (3.0 to 4.4). A Poisson count of that mean reaches seven with probability 0.035 to 0.15, against 3.7e-4 at
  3.25 arcsec with the same density.
- [P] Zackrisson2026, Section 5.1, derives 6 galaxies within 1 arcsec and 60 within 3.25 arcsec from the 15,000 per
  steradian of Suazo2024 and rejects both as estimates of the contamination rate, since those color cuts admit
  galaxies that other steps of the selection remove. It holds a fainter population of Hot DOG-like galaxies to be
  possible and leaves its counts open. The next measurement is that count about 1 mag below the Assef et al. W3 limit.
- Ren2024 convert 1 per 31 square degrees to 9e-6 per square arcsecond. The value is 2.5e-9 [M]; Blain2024, footnote
  6, marks the figure "(sic)". So their statement that this density suffices for all seven does not follow.

## Limits

- Ren2026 and Korn2026 were read through a fetch tool's account of their HTML, not their PDFs.
  Numbers carried here should be checked against the PDFs before reuse.
- The control apertures sample sky and faint stars, not stars of the target's brightness, so the excess-rms values
  bound intrinsic variability only to the extent that the noise floor scales with sky.
- The running median over single cadences takes 72 ms at 23,824 cadences, the largest sector (Ryzen 5 5600X3D, loaded),
  under the bound of 100 ms for a serial loop.
- A dip depth limit scales the worst control excursion, in that control's sigma, to the target's noise. The table
  reads "no limit" when the target dips below every eligible control or the depth is above 1. The first of these
  conditions was added on 2026-12-30, after the second pass's run; it changes the cells of F sector 98 and I sector 8.
- The flare test follows a moving source in steps of at most 1.5 px a cadence, so it misses a faster one. It follows
  any chain of bright pixels, so a flare under residual scattered light that spreads 3 px reads as moving.
- A flare pair needs two cadences, so a flare inside one 30-minute cadence (sectors 5 and 8) is not counted.
- TESScut writes the time of the request into each archive, so a second fetch has other digests than
  [tess-inputs.tsv](tess-inputs.tsv). The fetch of 2026-12-30 in [tess-inputs-planefit.tsv](tess-inputs-planefit.tsv)
  reproduces [tess-variability.tsv](tess-variability.tsv) and
  [tess-variability-planefit.tsv](tess-variability-planefit.tsv) byte for byte and yields
  [tess-diagnostics.tsv](tess-diagnostics.tsv).
- TESScut returned an additional entry labeled sector 1751 for I and J; it was not fetched.
