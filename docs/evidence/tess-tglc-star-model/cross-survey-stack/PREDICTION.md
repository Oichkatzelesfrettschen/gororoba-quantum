# Predictions: the cross-survey stack statistic on a synthetic world

This record fixes the synthetic world, the predictions and their tolerances before the first run of the
controls in cross_survey_stack.py. Every number below is a prediction or a fixed input; none is a
measurement.

## Statistics under test

Survey s gathers N_s = sum w d / v and D_s = sum w^2 / v along one track. With flux scales c_s the joint
statistic is z_J = sum c_s N_s / sqrt(sum c_s^2 D_s), and Q = sum z_s^2 - z_J^2 is chi-square with S - 1
degrees of freedom for a common source of any flux.

## Synthetic world

A body moves linearly at 3 arcsec per hour along the tangent-plane direction (0.8, 0.6). Each frame is a
window that follows the track: the body sits at pixel (8, 8) of a 16 by 16 px window in survey A and at
(32, 32) of a 64 by 64 px window in survey B, plus the sub-pixel phase of its tangent-plane position. A
fixed window cannot hold the body, which crosses about 86 px of survey A and 21,600 px of survey B.

- Survey A: 21 arcsec pixels, Gaussian PSF sigma 0.75 px, 1,200 frames at 30 minute spacing, unit noise
  variance, scale c_A = 1.
- Survey B: 1 arcsec pixels, Gaussian PSF sigma 1.0 px, 200 frames at times uniform over 300 days, sorted,
  scale c_B = 0.4.
- Weights are the PSF value at each pixel center within 3 sigma of the track position.

Unit noise in both surveys, c_B = 0.4 and an expected z of 3.5 in each cannot hold together: unit noise
gives D_A near ten times D_B per unit flux, so z_B = 3.5 at unit noise needs c_B above 1. The world keeps
c_B = 0.4 and the two expected z values, and releases the noise variance of survey B:
v_B = c_B^2 D_B(v = 1) / D_A. The reference flux is F = 3.5 / sqrt(D_A). Every prediction depends on the
expected z values and on the direction u_s = c_s sqrt(D_s) / sqrt(sum c^2 D), and on neither v_B nor c_B
alone.

The seed is blind_search_ccd.CCD3_NULL_TRACK_SEED. numpy SeedSequence(seed).spawn(4) gives four child
streams in this order: the times of survey B, 400 realizations with the source in both surveys, 400
source-free realizations, and 400 realizations with the source in survey B alone at expected z 6. Noise is
drawn on the stamp pixels only, since every other pixel carries zero weight.

## Predictions

- P1: with the source in both surveys, the mean of z_J is 4.950 (sqrt(3.5^2 + 3.5^2)) within 0.15, and its
  standard deviation is 1.0 within 0.1.
- P2: without the source, the mean of z_J is 0 within 0.15, its standard deviation is 1.0 within 0.1, and
  the mean of Q is 1.0 within 0.2.
- P3: with the source in both surveys, the share of realizations with Q above 6.635 is under 0.04.
- P4: with the source in survey B alone at expected z 6, the share with Q above 6.635 lies between 0.920 and
  0.984. Derivation: Q is noncentral chi-square with one degree of freedom and noncentrality
  36 (1 - u_B^2). Equal expected z at one flux gives u_B^2 = 1/2, so the noncentrality is 18 and the share is
  Phi(sqrt(18) - sqrt(6.635)) + Phi(-sqrt(18) - sqrt(6.635)) = 0.952. The interval is that value within
  three binomial standard errors of 400 realizations. An interval of 0.55 to 0.90, proposed before this
  derivation, lies below the derived value and is not used.
- P5: the share of source realizations above 4.5 is larger for z_J than for either survey's own z by at
  least 0.4 (derived: 0.67 against 0.16).
- P6: for an observed z_J of 4.0 and the 400 x 400 pairings of the source-free controls, the level lies
  within a factor 3 of 3.2e-5, or equals the floor 1 / (m + 1); the returned bound is 401.

P1 or P2 outside tolerance counts against the mechanism. No threshold moves after its outcome is seen.

## Application to retained numbers

The AB309 combination in tables/ab309-inputs.tsv is not blind: every per-survey value is read before this
record. The combination is arithmetic on known numbers and decides nothing.

## Amendment: a seed of its own, and the level

Written 2026-12-27T00:25:01Z, before any run on the new seed.

The seed above is reused from the CCD 3 null. The synthetic world answers a new question, so it takes a seed of
its own: STACK_WORLD_SEED = 18748, value index 700 of
docs/evidence/anu_qrng/draw-2026-12-25T193050Z.json, allocated in
docs/evidence/qrng_seeds/allocations.json. P1 to P6 stand unchanged, thresholds included, and are read a second
time on the new seed. The first read, on the reused seed, stays in RESULT.md under that label and in
tables/controls-reused-seed.tsv.

The level is redefined. Pairing every control of one survey with every control of the others reuses draws, so
(b + 1) / (m + 1) over the m pairings is not a level when the observed value is random. With K the smallest
control count, the level joins the i-th control of every survey for i < K and is (b + 1) / (K + 1), b of the K
joint values at or above the observed one; the order of the controls must not depend on their values. The share
of all pairings at or above the observed value remains as an estimate of the null tail at a fixed value. P6 is
read on that tail estimate in the form it is registered in, (b + 1) / (m + 1). P6 has no lower falsifier: every
b from 0 to 14 meets it. It is weak, and P7 is the test of the level.

P7: two surveys with D = 1 each, every N drawn Normal(0, 1), 20,000 trials, K = 10 controls a survey and one
observed draw a survey in each trial. numpy SeedSequence(seed).spawn(5) gives the four child streams above,
unchanged and in the same order, and a fifth for P7. That stream draws one array of standard normals of shape
(20000, 2, 11): trial, survey, and then the observed value at position 0 and the controls at 1 to 10. Both
pairs of scales read the same normals.

- P7a: with scales (1, 1) the share of trials whose level is at most 1/11 lies between 0.0848 and 0.0970 (1/11
  within three binomial standard errors). A share outside counts against the matched level.
- P7b: with scales (1, 1) the share of trials whose all-pairings value (b_all + 1) / 101 is at most 1/101 lies
  between 0.020 and 0.045 (nominal 0.0099). A share under 0.015 counts against the claim that the pairing is
  anticonservative.
- P7c: with scales (1, 0.1) the same share lies between 0.05 and 0.09.

Before this amendment the code of P7 runs on the fifth child stream of the reused seed, to time it and to
compare it with the level function trial by trial; no share from those runs is read.
