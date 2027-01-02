# What six papers and four packages offer the sector 19 search

The record reads six papers and four software packages on moving-object search against the sector 19
shift-and-stack search and lists what each offers it. **[P]** marks a statement of a source with its location;
**[I]** marks a deduction or a proposed use here, each with the test that would refute it. Every proposed use runs
under its own prediction record before a number of the search changes.

## Sources

| Source | Identity | Copy | License |
|---|---|---|---|
| Han et al. 2026, eleven trans-Neptunian objects discovered by TESS | arXiv 2611.18452v1 | documents repository, sha256 `abb2b008fb47` | CC-BY-4.0 |
| A maximum-likelihood detection of moving objects in TESS | arXiv 2209.09848v1 | documents repository, sha256 `b9108e5976ef` | arXiv nonexclusive |
| Multi-year stacking and a trajectory metric | arXiv 2509.25428v1 | documents repository, sha256 `0b48bcd27a2a` | CC-BY-4.0 |
| Messenger, Prix and Papa 2008, random template banks and relaxed lattice coverings | arXiv 0809.5223v1 | documents repository, sha256 `5892a68c0302` | arXiv nonexclusive |
| Stetzler et al. 2025, a shift-and-stack algorithm applied to detection catalogs | arXiv 2509.26279v1 | documents repository, sha256 `494ee3f1fd1d` | arXiv nonexclusive |
| Lawler et al. 2018, how to use the OSSOS survey simulator | arXiv 1802.00460v2 | documents repository, sha256 `6402cee70d7d` | arXiv nonexclusive |
| The Kakeya maximal conjecture in three dimensions, manuscript of 2026-09-23 | [openai/math](https://github.com/openai/math) commit `a2bbc6fd79ca`, result 074 | no copy; abstract read | Apache-2.0 repository |
| Truly Subquadratic 3SUM and Truly Subcubic APSP via Triangles in Sparse Lopsided Graphs | arXiv 2610.06783 | no copy; abstract read | CC-BY-4.0 |

| Package | Version read | License | Python | Under Python 3.14 |
|---|---|---|---|---|
| KBMOD | commit `127d0abe5e5f` | BSD-style | 3.11 to 3.13 | its declared limit excludes 3.14; no install was tried |
| tess-asteroids | 1.5.1, wheel sha256 `c61e54d67a9f` | MIT | 3.9 to 3.12 | pip finds no version under its declared limit (measured) |
| Sorcha | commit `69eeb9382e34` | GPLv3 for named modules, GPLv3 or BSD for the rest | 3.9 and later | no install was tried; it needs assist, rebound, spiceypy and healpy, and its GPLv3 modules stay out of this MIT tree |
| ADAM Core | commit `d2a108307b7a` | MIT, with BSD 3-Clause modules | 3.11 to 3.14 | no install was tried; it ships a compiled wheel, and propagation needs a separate provider |

None of the four packages is installed or vendored here: each was read as source at the version listed. An install in
the shared environment, or a function written anew from the formula where a license or a version limit stands in the
way, belongs to the proposed use that needs it.

Reading coverage: the Han, maximum-likelihood, Lawler and package findings were each located by search and read at the
cited places; of Stetzler, sections 2 to 5 were read; of Messenger, sections II to IV; of the multi-year paper,
sections 2.2, 4.3 and 8.1. A section outside those ranges may hold a stronger statement.

## Vetoes that are independent of the summed score

- **[P]** Han et al. split a sector into six segments of about four days and require two things of a detection: its six
  fluxes agree, with a chi-square per degree of freedom below 2.5 after 30 percent scatter is added to the measurement
  noise, and it keeps 60 percent of its S/N without its strongest segment. 98 percent of their detections of known
  objects pass (section on detection, the paragraph after the S/N threshold). They also reject stationary signals,
  residuals of bright stars and edge artifacts, and 61 detections that repeat at one detector row and motion on
  several CCDs.
- **[P]** Their time-reversed control yields 3,610 detections against 4,064 forward detections that match no known
  object, so the threshold alone leaves a sample dominated by false alarms and the vetoes carry the purity.
- **[I]** The agreement rule is already measured here. The fourth [segment read](orbit-split-contrast/RESULT.md)
  applies it to injected reads of snr 5 or more and keeps 81, 44 and 76 percent on three CCDs, and 91, 71 and 83
  percent with the errors widened, against the 98 percent Han et al. report for known objects; that read assigns
  most of the disagreement to the scattered-light ramp of one segment, in the linear flux the rule reads. The fifth
  read finds that the share of the clipped score in that segment, set against its share of the weight, separates
  reversed maxima from sources better than the flux chi-square does. The rule of 60 percent without the strongest
  segment adds nothing here: from the six score sums and weights of the retained segment tables, with the segment of
  largest score sum removed, 97 to 100 percent of the reversed maxima keep 60 percent of their score, as the
  injected sources do (exploratory, read without a record). What the published vetting still adds is the rejection
  of edge artifacts, whose width Han et al. leave unstated, the rejection of detections that repeat at one detector
  row on several CCDs, and the local S/N within 50 pixels; three of the four highest forward peaks of camera 3
  CCD 2 lie within 100 pixels of an edge (from their coordinates, read after the search). Refuted as an addition
  here if reversed maxima and injected sources pass an edge rule of a width fixed beforehand at like rates.
- **[P]** KBMOD drops per-epoch values outside the median plus or minus 2 sigma-G of a track's light curve, with
  sigma-G equal to 0.7413 times the interquartile range (`filters/sigma_g_filter.py`), and fits a brightness to the
  science and variance curves of a candidate (`filters/brightness_filters.py`); the clipping also runs on the card
  inside the search kernel. Its stamp filters build sum, mean,
  median and variance-weighted coadds of a candidate (`filters/stamp_filters.py`); a neural classifier on the mean
  stamp is off by default.
- **[I]** The median coadd stamp is the cheap companion of the summed stamp the search already tabulates: a peak that a
  few bins carry keeps its summed stamp and loses its median stamp. Refuted if the two stamps agree on the reversed
  maxima as closely as on injected sources.

## Background and scattered light

- **[P]** tess-asteroids models scattered light around a moving target as a tensor of cubic B-splines in row and
  column with knots every 20 pixels, reduced to 8 principal components by a randomized decomposition, with the strap
  columns as a separate term and three rounds of clipping at 5 sigma (`movingtpf.py`,
  `_create_scattered_light_model`). Its default background is a linear
  model in a 2-day window with sigma clipping, and it masks the target by its pixel response before the fit.
- **[P]** The maximum-likelihood paper fits background, scattered light and pointing jitter by least squares under a
  smooth absolute-value loss before its matched filter (its section 3.1), and names self-subtraction as the most
  likely reason it misses objects that are faint and far, whose parallax carries them the least distance (its
  section 5). Han et al. state that a point source keeps 90 percent of its flux at 1 pixel per day under their
  temporal median.
- **[I]** The last third of the first orbit of sector 19 holds a scattered-light ramp that the temporal median of
  the search cannot sample ([segment reads](orbit-split-contrast/RESULT.md)). A low-rank spatial model of each frame,
  fitted with the track masked, removes a ramp that is smooth in space whatever its course in time. Refuted here if
  the frame spread of that third stays above the other five after the model is subtracted, or if injected sources
  lose more score than the reversed maxima.

## The trial grid and its cost

- **[P]** Han et al. search about 11,500 velocities at each position: speeds of 1 to 6 pixels per day in steps of
  0.04 pixel per day in both components, within 30 degrees of the parallactic direction, with the curvature of a
  circular orbit, for prograde orbits to 60 degrees of inclination at 22 to 150 au; 5e10 trial paths a field.
- **[P]** The multi-year paper defines the squared distance of two trajectories as the mean over images of the
  squared offset in units of the point-spread width (its Eq. 1); two orbits under 1/N apart stack to nearly equal
  significance, and near 1 their significances decorrelate (its section 2.2). It sets grid spacing by a largest
  allowed squared distance to the nearest grid point (its section 4.3) and finds that the density of trial orbits
  rises as the third to fourth power of the time span, which motivates a search in stages: short spans at a low
  threshold, then dense long spans on the regions that pass (its section 8.1).
- **[P]** Messenger, Prix and Papa give the number of randomly placed templates that cover a space of volume V with
  confidence eta at mismatch m in n dimensions: N = ln(1 - eta) / ln(1 - m^(n/2) V_n / V), with V_n the volume of
  the unit ball (their Eq. 14). A random bank needs fewer templates than the A_n-star lattice from n = 6 at
  eta = 0.90, n = 7 at 0.95 and n = 10 at 0.99 (their section III); a lattice relaxed to cover a fraction eta
  saves templates at every dimension (their section IV).
- **[I]** The trial space of a one-sector search has three to five dimensions (two start coordinates, a distance or
  a speed, a direction, a curvature), under the dimension where a random bank wins, so the gain here comes from the
  metric and the relaxed lattice. The metric is measurable from retained data: the loss of forced score of an
  injected source between neighboring trial tracks gives the quadratic form, and the spacing then follows from a
  stated loss. The template counts assume a metric that is flat over a template and smooth overlaps, so pixel
  rounding and the clipped score make them a guide to spacing and no more. A loss under the bound between
  neighbors of the present grid shows tolerance and leaves room to coarsen, so the test reads a proposed coarser
  grid: its worst loss from any track of the trial space to the nearest grid track. Refuted as a saving if the
  coarsest grid whose worst loss stays under the stated bound holds as many tracks as the present one.
- **[P]** KBMOD evaluates every trial velocity at every start pixel on the card, keeps the 8 best tracks a pixel,
  and takes its grid spacing from the user; it shares no partial sums between tracks (`search/kernels/kernels.cu`).
- **[P]** Stetzler et al. replace the pixel sum by a vote over a catalog of per-frame peaks above an S/N floor, and
  set the least count of a cluster from a Poisson model of noise peaks whose density follows from the peak statistics
  of a smoothed Gaussian field (their Eqs. 29 to 35). Against an image-based search on 104 exposures they report at
  least 3.9 times the speed at a floor of S/N 1 and at least 203.3 times at 5; at a floor of 2 the speed is at
  least 30.8 times at a loss of 0.25 +- 0.05 magnitude in the depth of half recovery (their Table 3).
- **[I]** A sector-long TESS track at the threshold of the search holds an S/N near 0.5 a bin at equal weights,
  under every floor Stetzler et al. test, so a catalog of single bins loses the faint end. The staged form survives:
  sums over a segment of about 4 days raise a threshold source to an S/N near 3 a segment at equal weights (less in
  the segment that holds the scattered-light ramp), a catalog of segment peaks at a floor of 2 feeds the vote, and
  the full sum runs on the tracks that pass. The per-bin clipped score is one image a bin, so the numerators of the
  segment scores add to the numerator of the full score. A source of segment S/N s clears a floor f in one segment
  with the normal probability of s - f, and the vote asks for k of six, so the expected loss is binomial for
  independent segments of equal weight, and larger where the ramp segment clears the floor less often; the
  Poisson model of Stetzler et al. sets the count of noise clusters and so the cost. Refuted if the recovered
  fraction of injected sources at the threshold of the search falls by more than that binomial loss.

## Completeness and its statement

- **[P]** Han et al. measure recovery on catalogued objects alone: 110 of 113 appearances brighter than V = 20.5 and
  half at V = 21.6. They state that injection and recovery tests remain future work and make no population estimate.
- **[P]** The maximum-likelihood paper injects a grid of moving sources spaced 20 by 80 pixels into the raw data,
  runs its whole background subtraction and matched filter on them, and reads recovery against magnitude and
  velocity (its section 4.1); its filter is the trajectory convolved with the pixel response, pointing jitter
  included (its section 3.2).
- **[I]** The recovery of injected sources by flux and distance at one false-alarm threshold
  ([background box size](background-box-size/RESULT.md)) is the measurement that the published TESS discovery survey lacks.
- **[P]** Lawler et al. list what a survey publishes so that a population model can be tested against it: every
  pointing, the detection efficiency as a function of magnitude and rate from implanted sources, and the tracked
  fraction; a model is then compared with the detections through a summed Anderson-Darling statistic, bootstrapped
  from the model, and rejected at 95 percent when under 5 percent of the resamples reach the observed value. A field
  enters a non-detection limit only when its pointing is published.
- **[P]** Sorcha draws a detection with probability F / (1 + exp((m - m_lim) / w)), with fill factor F and width
  w = 0.1 magnitude by default (`PPDetectionProbability.py`, a GPLv3 module; the logistic is standard and is
  written anew here).
- **[I]** A logistic in magnitude fitted to the lattice recoveries of each CCD gives the efficiency in the form both
  simulators read, with the depth of half recovery and the width as its two numbers a CCD. Refuted as a fit in
  magnitude alone if its residuals follow the injected distance. That outcome names no cause: the retained lattice
  confounds distance with position, and one of its columns holds 33 au injections whose tracks leave the CCD
  ([record 25](background-box-size/RESULT.md)), so a rate term in the efficiency, as the OSSOS files allow, needs
  injections that cross distance with position and flux.

## Two recent results beside this search

- **[P]** The Kakeya maximal conjecture in three dimensions. Take a function f and, for each direction, its largest average over a tube of radius delta that points that way. The L^3 norm of that quantity over the directions is at most C(epsilon) delta^(-epsilon) times the L^3 norm of f, for every epsilon > 0
  ([openai/math](https://github.com/openai/math), result 074, a manuscript read by its abstract; not refereed).
- **[I]** A shift-and-stack score is an average over a tube in two sky axes and time. The statement bounds a mean over directions of a positive function on straight tubes. A search needs the largest value of signed noise on bent tracks. It gives no threshold
  here, and a value for C would give none; the reversed search stays the measure of false tracks.
- **[P]** 3SUM has a deterministic algorithm in O(n^1.9992) ([arXiv:2610.06783](https://arxiv.org/abs/2610.06783), a preprint read by its abstract). **[I]** To ask whether three of n points of a plane lie on one line is at least as hard as 3SUM, so a faster 3SUM does not carry over. The linker here
  matches pairs of sectors within errors, which is another problem.

## Linking a one-sector arc

- **[P]** Han et al. link detections of two sectors by solving Lambert's problem between them and require a
  chi-square under 4 at two degrees of freedom, eccentricity under 0.9, perihelion beyond 15 au and inclination to
  60 degrees; control pairs link by chance once in 10,000 and pairs of known objects once in 1,300. They confirm
  candidates in five archives (NSC, Pan-STARRS1, CFHT, DECam, ZTF), with ZTF stacks along the predicted track.
- **[P]** ADAM Core holds the pieces as functions: a Lambert solver (`dynamics/lambert.py`), Gauss initial orbit
  determination and a least-squares refinement (`orbit_determination`), covariance transport by sigma points
  (`coordinates/covariances.py`) and residual chi-squares (`coordinates/residuals.py`). Its observer states come
  from observatory codes or a NAIF identifier, so a spacecraft needs its state supplied from a kernel or a vector.
  Its coordinate, constant and utility modules derive from THOR under the BSD 3-Clause license.
- **[I]** The cross-sector reads of this record family use their own orbit family and chance rates
  ([cross-sector results](blind-s19-candidate-cross-sector-results.md)); ADAM Core gives an independent
  implementation to check them against, on catalogued bodies that span eccentricity and inclination and with the
  spacecraft's own state, since two solvers agree trivially on one wide arc. Refuted as a check if its Lambert
  solution and the family's orbit differ by more than the stated arc errors on one of them.
