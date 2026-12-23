# Joint fit of a slow body and a constant per pixel: prediction for twelve fresh cores

## Mechanism

A body at 100 to 440 au stays on a pixel for days, so the V4 background, a median over the bins 1.5 to 3 days away,
subtracts part of it. The joint fit keeps every bin and treats the background of a pixel as an unknown constant:
data = a K(x - x_t) + b(x) + noise, noise covariance = pixel variance times one 189 x 189 matrix C shared by the core.
With G = C^-1 projected off the constant, the score of a track is sum_t (G u)_t(x_t) / sqrt(sum_tu G_tu rho(x_t - x_u)),
u the matched-filter image in units of its noise and rho the autocorrelation of the ePSF. This is generalized least
squares; TRAP (arXiv:2011.12311) fits a moving planet and its systematics together in the same way.

## Exploratory results behind this record (sector 19, camera 1, CCD 3)

- Cores 1,2 3,6 6,1 2,2 5,5 7,3, bodies at rest, V4 against the joint fit, bodies above the own reversed maximum:
  150 au 97 against 77 of 144, 400 au 31 against 99 of 144.
- The reversed maximum of the joint fit is 1.04 to 1.54 times that of V4. On cores 3,6 and 6,1 its largest false maxima
  lie on two variable stars, CSS_J042527.4+363121 and UY Aur; on core 1,2 no cause was found.
- Zeroing the pixels within 2 px of a star of G <= 12.5 or a cataloged variable of 16 mag or brighter lowered the ratio
  from 1.04 1.23 1.26 to 0.97 1.02 1.09. The mask was chosen on the same data.

## Test

Cores 0,1 0,4 1,3 1,6 2,0 2,5 3,3 4,2 4,6 5,1 6,4 7,6, unused above. Trial bank 110 to 440 au, forward and reversed.
24 bodies per core and distance at 150, 250 and 400 au with 0.6, 0.8 and 1.2 e/s, moving at up to 0.6 of the escape speed.
Primary comparison: star mask on both scores, null mean and scale from 24 trial tracks as in the pipeline, bodies above
the own reversed maximum of the core, out of 288 per distance. Secondary: no mask; one scale per trial track.

Predictions:
1. 400 au: the joint fit recovers at least 1.8 times as many bodies as V4.
2. 250 au: at least 1.15 times as many.
3. 150 au: 0.85 to 1.25 times as many.
4. The median over cores of reversed maximum, joint over V4, is 0.95 to 1.12 with the mask and larger without it.
5. Read at the rounded track, the joint fit returns 0.50 to 0.75 of the injected flux at 400 au (median), V4 0.25 to
   0.40. The first draft said 0.80 to 1.00 and 0.30 to 0.45; the check below showed that it left out the rounding to
   whole pixels.

Check of the tool before this record was fixed, on the used core 3,6: reversed maximum of the joint fit 8.43 (8.3 in the
exploratory run, which took other null tracks), 6.64 with the mask; V4 6.18 and 6.21; bodies above the own reversed
maximum with the mask, V4 against joint, 15 23, 13 23, 9 22 of 24 at 150, 250, 400 au. The core does not enter the score.

The mask table comes from the Gaia DR3 cones of the star model, B/vsx/vsx and I/358/varisum of VizieR (cone of 9 degrees
at RA 68.693, Dec +33.758, magnitudes below 16, read 2026-12-22): 34605 entries, sha256 2a59f01ff1b1f9349b9f150b0f411349c2f585953b3211929042d3e28c79d6d7.

Against the joint fit as a second statistic: fewer than 1.3 times V4's bodies at 400 au. Against the mask: no fall of the
median ratio in 4, or a loss of more than 5 percent of the joint fit's bodies.
