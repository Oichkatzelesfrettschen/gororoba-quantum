# Predictions: sector 19 blind search for slow moving objects (camera 1, CCD 4)

Status: written 2026-12-20 before any blind-search code exists or any stacked image is formed. The owner opened the
sector 19 blind search on 2026-12-20 after the falsification of the detector
([detector-falsification.md](detector-falsification.md)) and approved the full-CCD fetch through the question tool.
The detector of this search is frozen by the commit that first runs it; a later change of statistic, cleaner, grid
or threshold starts a new prediction record.

## Track model

A trial object sits at distance Delta from TESS at the sector's mid time t0, in the direction of a detector pixel x0,
with a tangential intrinsic velocity V. Its heliocentric position is r_TESS(t0) + Delta n0 + V (t - t0), and its
apparent direction at bin time t is that position minus r_TESS(t), projected through the sector's WCS. The track
offset delta_t(Delta, V) = pixel(t) - pixel(t0) is computed at the field centre and applied to every x0 of the field,
so the stack over x0 is a shift-and-add of per-bin images. r_TESS comes from JPL Horizons (target -95, centre the Sun,
ICRF vectors), a public ephemeris of the spacecraft, not of any small body.

## Grid

- Delta from 30 to 100 au in geometric steps of 10 percent. Over 27 days the reflex curvature at 57 au is about
  4.7 pixels and scales as 1 / Delta, so a 10 percent step moves the curvature by under half a pixel.
- V on a square grid in the tangent plane, spaced so the track at the sector's ends moves at most half a pixel between
  neighbours (1/27 pixel per day at a 27 day span), out to the escape speed 42.1 / sqrt(r) km/s at heliocentric
  distance r = Delta + 1 au. A bound orbit cannot leave that disk.

## Statistic

Each three-hour bin is cleaned per pixel by the median of the same pixel over bins 1.5 to 5.0 days away on both
sides, with variance (1.4826 MAD)^2 over those bins and the 1e-6 relative floor of gls_matched_patch. The matched
filter with the field's ePSF (centre phase, 11 x 11 pixels) gives per pixel and bin F = sum K D / var and
W = sum K^2 / var, the amplitude F / W with standard error 1 / sqrt(W) and z = F / sqrt(W).

- Plain search: T0 = sum_t F_t / sqrt(sum_t W_t) along each track, the matched filter (Gaussian bins).
- Robust search: the Huber score test at zero amplitude, T = sum_t psi(z_t / s_t) sqrt(W_t) / sqrt(kappa sum_t W_t),
  with s_t the 1.4826 MAD of z_t over the bin's frame, psi the Huber function at c = 1.345 and kappa = E[psi(Z)^2] for
  a standard Gaussian Z. The score test is a sum of per-bin images, so it stacks at the cost of the plain search.

A peak is a local maximum of T over x0 (3 x 3 pixels) at its best (Delta, V); peaks within 3 pixels of each other
merge across trials, keeping the largest.

## Null and completeness

- Null: the same search over the same volume with the bin order reversed about t0. A real track moves at the reflex
  rate of its distance plus a bounded intrinsic rate, so its reversal needs a velocity near minus twice the reflex rate,
  outside the escape disk; the reversed search therefore stacks static and time-symmetric residuals and no object on a
  bound orbit. A forward peak is a candidate when it exceeds the largest reversed peak of the same volume.
- Completeness: ePSF sources injected into the star-subtracted cube before cleaning, on a fixed lattice of positions
  and on grid velocities at 30, 45, 60 and 80 au, at 0.5, 1 and 2 times the forced IVW amplitude of 2010 WD81 in
  sector 19 (2.04e-5 in ePSF grid units, gls-walsh/tno2-19.tsv), one injection set per run, no random draw.

## Stage 1 predictions (the retained 140 pixel square centred on the 2010 WD81 path)

- BS-1 (admission): the robust search's highest forward peak in the square lies within 2 pixels and 0.1 pixel per day
  of 2010 WD81's JPL track at t0 and exceeds the largest reversed peak. Against it: rank above 3 among forward peaks,
  or a value below the reversed maximum, which leaves the search without weight; the full-CCD stage then runs only
  as an injection and null characterization, with no candidate list.
- BS-2: the robust search ranks 2010 WD81 at or above its rank in the plain search, and its ratio to the reversed
  maximum is larger.
- BS-3: injections at 2 times the 2010 WD81 amplitude are recovered above the reversed maximum in at least 80 percent
  of cases; at 0.5 times, in at most 50 percent.

The JPL track of 2010 WD81 enters only the BS-1 and BS-2 comparison, after the search has produced its peak list.

## Stage 2 (full CCD), stated before the fetch completes

- BS-4: 2010 WD81 is recovered on the full CCD as in BS-1.
- BS-5: every candidate is cross-matched against JPL's small-body identification service for the sector and against
  Han et al. Tables 1 and 2; an unmatched candidate is reported as a candidate, not a discovery, until a second sector
  recovers it on the track its distance and velocity predict.
