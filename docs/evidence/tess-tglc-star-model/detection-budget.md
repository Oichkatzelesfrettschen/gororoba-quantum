# Detection budget of the sector 19 shift-and-stack search, from first principles

The record decomposes the robust track score into its terms, measures each term on sector 19 camera 1 CCD 4, and names
the term that limits each known body. Measurements are labeled **measured** (workstation run, stage 2 cube), **exact**
(an identity of the estimator) or **hypothesis**. Stage 2's verdicts stay as its records state them
([blind-s19-ccd-results.md](blind-s19-ccd-results.md)); every remedy below runs under its own prediction record.

## The score, term by term

For a track through pixels p_t over bins t = 1..N, the matched filter gives an amplitude f_t and weight W_t per bin; the
standardized amplitude is z_t = f_t / sqrt(W_t), and the robust score is

  T = sum_t psi_c(z_t) sqrt(W_t) / sqrt(kappa sum_t W_t),   kappa = E[psi_c(Z)^2] for unit normal Z.

1. **Signal.** A body of flux F (e/s) adds F g_t to f_t, where g_t <= 1 is the kernel overlap of the rounded track pixel
   with the body's sub-pixel position, less the flux the window background removes. **Measured:** injected copies
   return 0.66 to 0.90 of their flux as median per-bin amplitude (143991's core 0.66 to 0.77, 2018 RW137's 0.95 to 1.16,
   Chaos's 0.80 to 0.93). Hypothesis for the loss: self-subtraction by the 1.5 to 5 day window, which still overlaps a
   slow body's PSF wings, and integer track rounding.
2. **Ceiling (exact).** psi_c clips at c, so T <= c sum sqrt(W_t) / sqrt(kappa sum W_t), about 18 to 19 for 159 bins. A
   body past about 2 times 2010 WD81's flux gains nothing: Chaos copies at 2 times its catalog flux score 16.3 to 16.7
   while their plain stacks read 49 to 60.
3. **Null width.** The normalization assumes independent bins. **Measured** on core 4,1 (time-reversed cube): the
   per-bin variance of psi(z) over kappa is 1.008, yet a fixed zero-velocity trial has mean 1.03 and standard deviation
   2.2 to 2.5 over 65,536 pixels; multiplying each bin by a fixed Walsh sign leaves mean -0.01 and standard deviation
   0.71. The per-pixel autocorrelation of the matched-filtered psi(z) is 0.60 at one bin (3 h), 0.42 at six and 0.18
   at twelve; the spatial correlation is 0.83 at one pixel. **Exact:** a sum of N terms with lag-one correlation rho and
   geometric decay has variance N (1 + rho) / (1 - rho), which is 4 N at rho = 0.6, a width of 2; on one pixel the
   slower measured decay would give 2.8 to 3.1. The zero-velocity trial still moves with the reflex parallax (about
   0.56 px per bin at 40 au, 0.28 at 80 au), which decorrelates lags beyond a few bins; the measured 2.2 at 40 au and
   2.5 at 80 au follow that order. The positive mean of about 1 is a hypothesis: a positive skew of the residual distribution.
4. **Threshold.** R = 13.31 is the largest reversed peak over 64 cores of about 1.0e9 track-pixel trials each. With
   width 2.3 and mean 1, R sits about 5.3 widths above the null mean. Independent unit bins would put the largest of
   6.4e10 correlated trials near 6.6 (hypothesis: the effective trial count is lower, so the true unit-width maximum
   lies between 5 and 6.6).

## What limits each known body (measured, exploratory ladder beside each body's own track)

Copies carry the body's catalog flux (V converted against 2010 WD81 at 1.43 e/s), injected parallel to the body's
Horizons track at row offsets of 12 to 36 pixels before the background step, and scored on their own tracks. WD81's
own median per-bin amplitude in this cube is 0.91 e/s, so these copies carry about 1.57 times the photometric flux the
V scaling gives; a forced score on a copy's own track is not a blind trial-grid score.

| Body (V) | Core | Catalog flux | Real track T | Copies at 1x | Copies at 2x | Empty controls | Limiting term |
|---|---|---|---|---|---|---|---|
| 19521 Chaos (20.81) | 4,0 | 2.19 e/s | 12.92 | 12.58, 15.50 | 16.32, 16.69 | 0.27 to 2.45 | threshold: 1x copies straddle R = 13.31 |
| 2010 WD81 (21.27) | 1,6 | 1.43 e/s | 14.61 | 12.42, 14.10 | 15.03, 18.44 | -2.79 to 1.71 | reference: the body returns 0.91 e/s |
| 2018 RW137 (21.53) | 5,6 | 1.13 e/s | 4.99 | 11.39, 13.82 | 15.56, -0.44 | -1.23 to 2.86 | flux: the body returns 0.41 e/s, 57 percent of the 0.72 e/s that WD81's 0.91 e/s gives at V 21.53 |
| 143991 (21.65) | 7,1 | 1.01 e/s | 3.07 | 5.28, 6.01 | 11.20, 11.64 | -2.03 to 0.14 | noise and background: plain stacks of -500 to -2100 on every row; copies at catalog flux score 5 to 6 |

- Chaos is findable in principle and lies at the threshold; a narrower null finds it.
- 2018 RW137 returns 0.41 e/s on its predicted track, 57 percent of its V-scaled photometric flux (0.72 e/s from
  WD81's 0.91 e/s). Every 0.79 times-WD81 copy of IN-2 (0.715 e/s) missed R, so RW137 sits at the same noise limit
  as 143991. **Measured:** a forced scan over pixel offsets of -3 to 3 in both axes and rate scales of 0.90 to 1.10
  (245 trials) peaks at the nominal track (4.99 at offset 0, 0 and scale 1.00), and the same scan on six empty rows
  beside it peaks at 1.3 to 6.6, so the image does not confirm the body's position; only the ephemeris (MPC orbit,
  condition code 3, 47 observations, 2018 to 2026) places it. A rate step of 0.05 moves the track ends by about 3 px
  at 33 au, coarser than the 0.5 px trial grid. A color or H difference from WD81 stays a hypothesis that the flux
  alone no longer needs.
- 143991's core carries a large negative background on every row (hypothesis: a bright-star halo or the CCD edge at
  column 1990); copies at its catalog flux score only 5 to 6 there, so the miss is the spot's noise, not the search.
- One 2x copy beside RW137 at row -24 returns -0.06 e/s: a localized loss (hypothesis: a masked or saturated star).

## Speed budget

- Work per core: about 15,930 distinct integer tracks times 65,536 output pixels times 32 run partials times 4 images,
  about 1.3e11 float loads; at the RTX 4090 Laptop's 576 GB/s that is about 1 s of memory traffic.
- Stage 2 spent 76 to 148 s per core in batched PyTorch gathers, which write each track's four summed images to global
  memory and read them back, over the whole padded square (1.9 times the core).
- Implemented: stacks restricted to the core block, and a fused Triton kernel that keeps each pixel's running maxima in
  registers (`fused_search`); gpucheck holds it to the batched route with identical track indices.

## Remedies, each with its falsifier

| Remedy | Term | Prediction record | Falsifier |
|---|---|---|---|
| Decorrelated background (box median, temporal modes) | null width | [PREDICTIONS-decorrelated-background.md](PREDICTIONS-decorrelated-background.md) | no variant reaches width 1.5 while keeping 70 percent of the forced score |
| Fused kernel | speed | gpucheck plus equality with stage 2's core TSVs | a track index or a peak differs from stage 2 on the same inputs |
| Amplitude statistic beside T for bright bodies | ceiling | to be written before use | a plain or clipped-mean score fails to order 1x and 2x copies above the null |
| Sub-pixel track kernels | signal | to be written before use | the median recovered amplitude of copies rises by under 5 percent |
| Ephemeris-offset forced scan for RW137 | signal | exploratory | the best offset score stays under 8 |
| Fast-mover search (asteroids, comets, Centaurs) | scope | to be written before any run | its own reversed null and injections |

## Prior work transferred from the field-meter detector

The associator record of gororoba-infrastructure (`docs/evidence/associator-detector-null-2026-11.md`) tested a
32-dimensional Cayley-Dickson associator on magnetometer records (INTERMAGNET Chambon-la-Foret 2014 and ACE MFI) and
found that a product of two window differences reproduces its signal (rank correlation 0.965 to 0.984) at 1/64 of the
multiplies; its decisive null was a phase-randomized surrogate that keeps every power spectrum. Two consequences carry
over to the track score:

- The track score is linear in the bins, so its null is set by the second-order structure of the residual (the
  temporal and spatial covariance measured above); an algebraic embedding of the bins adds no term a covariance model
  lacks. The operative decomposition is the covariance's own eigenbasis, the temporal singular vectors of variant V2k.
- A phase-randomized surrogate of each core's residual cube, keeping each pixel's power spectrum, separates the two
  readings of the wide null: a surrogate as wide as the data means a Gaussian correlated background (whitening
  removes it); a surrogate narrower than the data means localized artifacts (masks remove them).

## Prior work on the same data: Han et al. (2026)

Han, Audenaert, Shporer, Muthukrishna and Ricker (arXiv 2611.18452v1, CC BY 4.0) search 572 TESS CCD fields with the
same star model (TGLC) and 3 hr bins and recover 314 known TNOs and Centaurs, 50 percent at V = 21.6. Their Table 2
lists TESS TNO-2, which this repository identifies as 2010 WD81, in sector 19 camera 1 CCD 4: found blind, local S/N
10.1, S/N on the orbit 10.3, flux 0.81 +- 0.08 e/s at r = 57.8 au.

| Term | This search (stage 2) | Han et al. (Section 2) |
|---|---|---|
| Star model, binning | TGLC per 140 px tile, 3 hr bins | TGLC, 3 hr bins |
| Temporal background | median of bins 1.5 to 5 days away | median of bins 1.5 to 3 days away ("donut") |
| Spatial background | none | spatial high-pass filtering and column-median subtraction |
| Scattered light | variance weights | inverse-variance weights, and bins dominated by scattered light discarded |
| Kernel | the tile's ePSF centre kernel | Gaussian, sigma 0.8 pixel |
| Normalization | analytic (independent bins) | scatter of random paths in the field, then within 50 px |
| Threshold | the largest time-reversed peak (R = 13.31) | S/N 7 on the empirical scale; time-reversed control |
| Vetting | orbit split | six 4-day segments with consistent flux; cross-sector orbit links |
| Speed | 76 to 148 s per 256 px core on an RTX 4090 Laptop | 90 s per CCD and sector on an NVIDIA H200 |

Two consequences, both measured or exact here:

- **The empirical normalization is the missing term.** The analytic normalization assumes independent bins; the null
  is 2.2 to 2.5 wide, so stage 2's score of 14.62 for WD81 is about (14.62 - 1.0) / 1.93 = 7.1 on an empirical scale
  with its own core's null (core 1,6, `background-selection-results.md`), against Han's local S/N of 10.1 on the same
  body and data, which Han et al. put at about 0.84 of their field-normalized value. The gap, a factor of about 1.4,
  is the target of the background variants ([PREDICTIONS-han-background.md](PREDICTIONS-han-background.md)).
- **The flux scale of IN-2 rests on a flat stretch of the score curve.** Stage 2 set WD81_FLUX = 1.43 e/s by matching
  injected scores, which run 14.4 to 14.6 from 0.025 to 0.05 times the old constant, so the match constrains the flux
  weakly. Han's photometry gives 0.81 +- 0.08 e/s and the TESS zero point about 0.95 e/s; IN-2's multiples of WD81 are
  therefore multiples of 1.43 e/s, about 1.5 to 1.8 times WD81's measured flux.
