# Linking two sectors by one orbit: a test on catalogued bodies

Recorded 2026-12-29T06:44Z, before any pair with errors was linked and before any two-body or false-peak pair was tried.

## Question

A blind search of two sectors gives two lists. Can one bound orbit tell a pair of detections of the same body from a
pair by chance, with the motion errors this search makes? The method is that of Han et al. 2026 (arXiv 2611.18452,
section 2.4): solve Lambert's problem between the two places over both distances and require a chi-square under 4 of the
four motions, eccentricity under 0.9, perihelion beyond 15 au and inclination under 60 degrees.

## What was seen first

- The solver without errors: all 38 catalogued bodies with an allowed orbit give a chi-square under 1e-5 between sector
  19 and each of sectors 20, 59 and 73. The ladder of starts and the 150 arcsec a day limit were set on these.
- The errors of the search on its own 256 planted bodies of sector 19 camera 1 CCD 3: 255 found within 2 pixels,
  0.56 arcsec a day a component (root mean square). The published test uses 0.05 pixel a day, 1.05 arcsec a day.

## Inputs

`tracks.json.gz` (JPL Horizons, from TESS, five times in each of four sectors), `errors.tsv` (the planted bodies) and
`false-peaks.tsv` (the 250 highest reversed peaks of CCD 3 and of CCD 4). The command is
`sector_link_control.py run`.

- **Same body**: each of the 38 bodies with each of the 255 errors in turn, 9,690 pairs a sector pair. The second
  sector takes the error 7 places down the list. An even spread of places inside a pixel is added to both.
- **Two bodies**: every ordered pair of different bodies without errors, 1,406.
- **Two false peaks**: every pair of the two lists of 250, with both lists on the sky of CCD 3, 62,500.

## Predictions

| Id | Statement | Refuted by |
|---|---|---|
| SL-1 | At the published scatter at least 95 percent of the same-body pairs link, in each sector pair | a share below 0.95 in any |
| SL-2 | At the scatter of this search, 0.56, between 75 and 92 percent of them link (86 percent for normal errors) | a share outside that range in any |
| SL-3 | At the published scatter at most 1 in 1,000 pairs of false peaks link, in sectors 59 and 73 | more than 62 of 62,500 in either |
| SL-4 | Between sectors 19 and 20 more pairs of false peaks link than between 19 and 59 | the same number or fewer |

The linker counts as usable for a second sector when SL-1 and SL-3 both hold.

## Limits

- The errors are those of bodies planted at 0.91 e/s and more in one CCD. Fainter bodies have larger errors.
- Planted bodies move without a radial speed, so the errors say nothing about that part.
- Catalogued bodies are the bright ones, and most lie near the ecliptic.
- The places in sectors 20, 59 and 73 are not checked against the pixels of those sectors.
- A link here shows that two motions agree with an orbit. It does not show that either detection is real.
