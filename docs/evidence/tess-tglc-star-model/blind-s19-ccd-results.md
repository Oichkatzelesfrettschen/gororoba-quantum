# Results: sector 19 blind search, stage 2 (the whole of camera 1 CCD 4)

Scored against [PREDICTIONS-blind-s19-ccd.md](PREDICTIONS-blind-s19-ccd.md) (commit 16def5d55, before the full-CCD
cube existed) and [PREDICTIONS-blind-s19-ccd-flux.md](PREDICTIONS-blind-s19-ccd-flux.md) (commit 792c45d03, before the
flux-calibrated injections ran). The forward, reversed and IN-1 injection searches ran from commit 4be56f403, the
flux-calibrated injections from 792c45d03; `admit` reads only the peak tables. All runs used the compute workstation
GPU (PyTorch 2.16.0, CUDA 13.2) and Python 3.14.7 with NumPy 2.5.4, SciPy 1.18.1 and Astropy 8.0.3.

Tables: [blind-s19-ccd/admission.tsv](blind-s19-ccd/admission.tsv) (every forward robust peak above R),
[blind-s19-ccd/known-bodies-recovered.tsv](blind-s19-ccd/known-bodies-recovered.tsv),
[blind-s19-ccd/injections.tsv](blind-s19-ccd/injections.tsv) (IN-1),
[blind-s19-ccd/injections-flux.tsv](blind-s19-ccd/injections-flux.tsv) (IN-2), and the 200 robust and 200 plain
peaks of every core and pass in `blind-s19-ccd/peaks-{forward,reverse,inject,flux}.tsv.gz`.

## Search volume and route

- 1,155 full-frame images, 1,124 of QUALITY 0, in 190 three-hour bins over 24.97 days; 2048 by 2048 science pixels.
- A TGLC star model in each of 225 tiles of 140 pixels, with 61,000 to 81,000 Gaia DR3 stars per 0.67 degree cone; the
  mosaic takes each pixel from the nearest tile centre, and 99.88 percent of the pixels of the middle bin are finite.
- 64 cores of 256 by 256 pixels, 15,929 to 15,930 distinct integer tracks per core (14 distances from 30 to 103.6 au,
  velocities inside the escape disk), about 1.0e9 track-pixel trials per pass.

Each GPU route is checked against the CPU code it replaces:

| Step | CPU | GPU | Check |
|---|---|---|---|
| Star model per tile (`gpu_residual`) | 128 s | 15 s | 6 tiles: residual within 1.2e-6 of each pixel's robust scatter, equal masks, ePSF grid within 2.8e-15 |
| Window medians per core (`gpu_clean_cube`) | 80 s | 4.3 s | core 2,2: residual and variance bitwise equal |
| Shift-and-stack per core (`GpuStack.stacks`) | | about 90 s for all tracks | `gpucheck` within 9.5e-7 of `shift_sum`; the batched search of core 2,2 reproduces all 400 peak rows of the per-track search |

The batched stack groups bins into runs of five inside one orbit and shares each run's partial sum among the tracks
with the same relative shift pattern (3.03 million image additions per core become 0.64 million), and keeps the
first maximal track of each batch, as the sequential update does (measured on the workstation build:
`torch.max` over dim 0 returns the first maximal index). A single process over all 64 cores slowed from 87 to 388 s
per core when cached GPU buffers filled the 16 GB card; one process per core restores the rate and shares no state.

## Verdicts

| Prediction | Result | Verdict |
|---|---|---|
| NU-1: R between 10 and 16 | R = 13.309, the largest reversed robust peak (core 6,6 at 1594, 1708) | holds |
| KA-1: 2003 VS2, Chaos and 2010 WD81 each give a forward peak within 2 px, above R | VS2 18.122 and WD81 14.624, each rank 1 of its core; Chaos 12.686, rank 1 of core 4,0, below R | Chaos misses |
| KA-2: 2018 RW137 and 143991 each give a peak within 2 px among the top 200 of their core | neither has a robust peak within 2 px | both miss |
| KA-3: each recovered body within a factor 2 of S | WD81 1.07, Chaos 0.60, 2003 UP292 1.30 (10.23, rank 4); VS2 0.29 | VS2 misses |
| KA-4: no peak above R within 2 px of the four bodies with V above 23 | none | holds |
| IN-1: completeness at 2, 1 and 0.5 times the WD81 amplitude of 80+, 30 to 80 and at most 20 percent | 64 of 64, 121 of 128, 55 of 64 | 1x and 0.5x miss; the amplitude is not a flux (below) |
| IN-2a to IN-2c: flux-calibrated completeness at 2, 1 and 0.5 times 1.43 e/s of at least 85, 40 to 90 and at most 25 percent ([PREDICTIONS-blind-s19-ccd-flux.md](PREDICTIONS-blind-s19-ccd-flux.md)) | 61 of 64 (95 percent), 69 of 128 (54 percent), 0 of 64 | holds |
| IN-2d: recovered 1x tracks lie in cores with a lower median reversed maximum than missed ones | 11.371 against 11.374; a recovered track's core has the lower maximum in 0.49 of pairs; cores below the median recover 35 of 64, above it 34 of 64 | misses: the core-wide null level does not set recovery |
| Discovery: no new object | no forward peak above R outside the catalogued bodies | holds |

## Candidates

Two forward robust peaks clear R, and both are catalogued bodies: 84922 (2003 VS2) at 0.3 px and 2010 WD81 at 0.25 px
from their Horizons positions at t0. Both pass the orbit split (VS2 12.52 and 13.11 against 6.41 and 6.40 needed;
WD81 9.50 and 11.21 against 5.25 and 5.09; `blind-s19-ccd/admission.tsv`). The highest uncatalogued forward peak, 13.092 in core 6,5, lies below R,
and the reversed pass reaches 12.9 to 13.3 in four cores, so the forward and reversed tails agree. The search finds no
new object on the CCD.

## Mechanisms behind the deviations

- **The robust score has a ceiling.** The Huber score clips each bin's standardized amplitude at c, so T is at most
  c sum sqrt(W_t) / sqrt(kappa sum W_t), about 18 to 19 for 159 supported bins with the stage 2 variance floor.
  Injected copies of 2010 WD81 between 0.07 and 2 times the constant score 17.2 to 19.1 on WD81's own track, so S,
  linear in flux, overstates every body brighter than WD81: VS2 (S = 61.7) scores 18.12, at the ceiling. Stage 1's
  2x injections scored 12.5 to 14.5 only on its edge-clipped 30 au tracks and 11.1 to 16.8 at 45 to 80 au
  (`blind-s19/injections.tsv`), so stage 1 shows no lower ceiling.
- **The amplitude constant is a fraction of a cone's brightest star.** `tess.star_source` sets `tess_flux_ratio` to
  flux over the frame's largest flux, so every ePSF grid carries the flux of its tile's brightest star; centre-kernel
  sums run from 6.4e4 to 9.3e6 over the 225 tiles. The constant 2.0437e-5 was measured in the TNO-2 cone, so IN-1
  injected a different flux in every tile. On 2010 WD81's own track, copies at 0.025 to 0.035 of the constant score
  14.4 to 14.6 as the body does (14.61), which puts WD81 at 1.19 to 1.67 e/s (the TESS zero point gives about 0.95 e/s
  at V = 21.3); IN-1's 1x tracks carried about 30 to 40 times that flux in WD81's tile. Stage 1 searched the TNO-2
  cone itself, where the constant was measured, so its BS-3 rows inject multiples of 0.93 e/s, WD81's own flux there
  (`gls-walsh/flux-scale.tsv`, `gls-flux-results.md`), and stand. In the stage 2 cube WD81's median per-bin amplitude
  on its own track is 0.91 e/s (measured with `diag_ladder`, the copy ladder of `detection-budget.md`), beside Han's
  0.81 +- 0.08 e/s, so 1.43 e/s is about 1.57 times WD81's photometric flux. WD81 scores above copies of its own flux
  in both stages (stage 1's 1x copies 7.1 to 12.8 against 13.72), as a body chosen because it was detected should.
- **The two missed bodies are faint on their real tracks.** Forced scores along the Horizons tracks of 2018 RW137 and
  143991 (an independent ephemeris, scored before any comparison with the peak lists) are 4.99 and 3.07, against 14.61
  for WD81 on its own track; the plain stacks along them read -48 and -1741, the signature of over-subtracted star
  residuals on the track. A forced score measures a body; it admits nothing. Crowding by Gaia star count is not the
  cause the per-core null suggests (below); bright-star residuals along the track remain a hypothesis.
- **Chaos lies under a CCD-wide null.** Chaos scores 0.60 of S, inside KA-3's tolerance, and R is set by the largest
  of 64 core maxima. Under each core's own reversed tail (exponential fit to its 50 highest reversed peaks), VS2 and
  WD81 carry 1.3e-3 and 8.6e-3 expected false peaks over the CCD, and Chaos 13.8: per-core thresholds do not rescue it.

- **2010 WD81 scores higher than in stage 1.** Stage 1 recovered WD81 at 13.72 and stage 2 at 14.62 on the same
  body. Stage 1's variance floor of 1e-6 capped its robust score near 14.5 (the ceiling above), so its WD81 score sat
  at that cap; stage 2's floor of 0.1 raises the cap to 18 to 19, and the body's score moves up with it. Stage 1's
  records keep their bytes; the comparison lives here.

- **The core-wide null does not set a track's recovery.** IN-2d misses: recovery at 1x tracks the local background
  along each track, which the per-body ladders of [detection-budget.md](detection-budget.md) measure directly
  (copies 12 to 36 pixels apart in one core score from -0.4 to 15.6 at the same flux). Han et al. (2026) normalize
  within 50 pixels for the same reason.
- **1.43 e/s is about 1.5 to 1.8 times WD81's measured flux.** Han et al. measure TESS TNO-2 (2010 WD81) at 0.81 +-
  0.08 e/s in this sector and CCD; IN-2's multiples are multiples of 1.43 e/s as the record defines them, and its
  50 percent point lies near 1.4 e/s, not at WD81's flux.

## Null structure (exploratory)

The per-core reversed maximum runs from 9.7 to 13.3. The 50 highest reversed peaks fall in 23 of the 64 cores
(chi-squared 144.6 against a uniform spread over 63 degrees of freedom; core 4,1 holds 7). The per-core forward and
reversed maxima correlate at +0.42, so the noise level is a property of the core; both anticorrelate with the
Gaia star count of the core's tiles (-0.41 reversed, -0.25 forward). A threshold per core, or one set from a
per-core tail, is a revision of the admission rule; it needs its own prediction record and fresh data (another CCD or
sector) before it admits anything.

The width of the null has a mechanism measured after the passes ([detection-budget.md](detection-budget.md)): on core
4,1 the per-pixel residual keeps a lag-one autocorrelation of 0.60 over 3-hour bins, and a fixed trial's score has
standard deviation 2.2 to 2.5 where a sign-scrambled stack of the same bins has 0.71. The successor detector that
removes the correlated background is selected under
[PREDICTIONS-decorrelated-background.md](PREDICTIONS-decorrelated-background.md), on reversed and injected data only.

## Scope

The search covers bound bodies from 30 to 103.6 au with no tangential speed beyond the escape disk, and the reversal
null holds only there (`reversal_null_guard`). Main-belt asteroids, Centaurs inside 30 au and comets move faster than
any trial track and need their own velocity grid, trailed kernels, null and prediction record. Rice and Laughlin
(2020, arXiv 2010.13791) searched sectors 18 and 19 at 70 to 800 au, list no candidate on camera 1 of sector 19 and
report reduced recovery there; over the shared 70 to 103.6 au, stage 2 agrees with no new object down to the
completeness in the verdict table, and 103.6 to 800 au lies outside the stage 2 grid.
