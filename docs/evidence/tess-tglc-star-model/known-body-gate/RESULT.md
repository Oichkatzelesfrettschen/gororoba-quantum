# Known-body gate and the factors of a score

Evidence class: measured on sector 19 camera 1 CCDs 3 and 4 and on the strips of sectors 59 and 73 of the cross-sector
search, 2026-12-24; exploratory, with the prediction records of [PREDICTIONS.md](PREDICTIONS.md).

## The identity

A body of A e/s injected on a known track raises the robust score of that track by

    Z = Z0 c v r h / (s sqrt(kappa)),

each factor the ratio of two consecutive partial scores ([score_budget.py](../../../../gororoba_quantum/tess/score_budget.py)):

| Factor | Meaning |
|---|---|
| Z0 | A sqrt(sum over all bins of sum(k^2 / d^2)), d the bin-to-bin noise of a pixel: the white-noise bound |
| c | square root of the share of that weight on the bins the search uses |
| v | sqrt(W / W0): the weight the pipeline assigns over the white-noise weight |
| r | share of the body's signal that the background leaves |
| h | effect of the per-bin scale and the clip of the Huber score |
| s | width of the normalized score at places without a body |

## Factors on injected bodies

Bodies of 0.91 e/s with a Gaussian of 0.8 px: 36 on 6 cores of sector 19 (injected after the star model), 24 on 4 tiles
of 140 px in each strip (injected before it). The table file holds four decimals: the script asserts the identity at
full precision for every body, and the printed values satisfy it within 0.003. The column increase holds the change of
the track's own score, which differs from the response by the change of the weights: over the 432 rows (84 injected tracks under the image and
background settings of the table) their ratio has a median of 1.0001 and lies between 0.990 and 1.023. The rerun that added the column returned every earlier
column unchanged. Geometric means ([score-factors.tsv](score-factors.tsv),
`score_factors.py table`):

| Sector | Images | Background | Bodies | Score | Z0 | c | v | r | h | s |
|---|---|---|---|---|---|---|---|---|---|---|
| 19 | raw | V2k30 | 36 | 6.21 | 16.13 | 0.91 | 1.46 | 0.34 | 0.57 | 0.79 |
| 19 | raw | V4 | 36 | 5.86 | 16.13 | 0.88 | 1.05 | 0.88 | 0.60 | 1.58 |
| 19 | star model | V2k30 | 36 | 9.35 | 26.06 | 0.91 | 1.11 | 0.37 | 0.64 | 0.80 |
| 19 | star model | V4 | 36 | 9.01 | 26.06 | 0.88 | 0.93 | 0.88 | 0.58 | 1.44 |
| 59 | raw | V2k30 | 24 | 5.53 | 9.83 | 0.92 | 2.12 | 0.28 | 0.65 | 0.74 |
| 59 | raw | V4 | 24 | 3.74 | 9.83 | 0.90 | 1.26 | 0.87 | 0.59 | 1.82 |
| 59 | raw | V4k10 | 24 | 4.94 | 9.83 | 0.90 | 1.74 | 0.62 | 0.65 | 1.49 |
| 59 | star model | V2k30 | 24 | 5.90 | 17.49 | 0.92 | 1.21 | 0.28 | 0.66 | 0.72 |
| 59 | star model | V4 | 24 | 3.53 | 17.49 | 0.90 | 0.64 | 0.86 | 0.62 | 1.82 |
| 59 | star model | V4k10 | 24 | 4.41 | 17.49 | 0.90 | 0.93 | 0.58 | 0.65 | 1.49 |
| 73 | raw | V2k30 | 24 | 2.33 | 9.28 | 0.80 | 1.93 | 0.16 | 0.61 | 0.70 |
| 73 | raw | V4 | 24 | 1.62 | 9.28 | 0.80 | 0.70 | 0.82 | 0.61 | 1.89 |
| 73 | raw | V4k10 | 24 | 2.43 | 9.28 | 0.80 | 1.45 | 0.42 | 0.61 | 1.36 |
| 73 | star model | V2k30 | 24 | 2.96 | 13.66 | 0.80 | 1.46 | 0.14 | 0.63 | 0.57 |
| 73 | star model | V4 | 24 | 1.62 | 13.66 | 0.80 | 0.46 | 0.82 | 0.63 | 1.92 |
| 73 | star model | V4k10 | 24 | 2.78 | 13.66 | 0.80 | 1.00 | 0.43 | 0.63 | 1.25 |

Star model over raw in the summed score, with the range over the tiles or cores:

| Sector | Background | Star model over raw, summed score | Smallest and largest tile or core |
|---|---|---|---|
| 19 | V2k30 | 1.49 | 1.19 to 1.96 |
| 19 | V4 | 1.53 | 1.33 to 1.68 |
| 59 | V2k30 | 1.08 | 0.97 to 1.18 |
| 59 | V4 | 0.95 | 0.81 to 1.07 |
| 59 | V4k10 | 0.91 | 0.69 to 1.16 |
| 73 | V2k30 | 1.28 | 1.21 to 1.43 |
| 73 | V4 | 1.00 | 0.96 to 1.05 |
| 73 | V4k10 | 1.15 | 1.06 to 1.38 |

Readings:

1. Sector 19 reaches 9.35 of a bound of 26.06. V2k30 and V4 arrive at nearly the same score by
   opposite trades: V2k30 keeps 0.37 of the body with a null width of 0.80; V4 keeps 0.88 with a null
   width of 1.44.
2. The star model raises the bound Z0 by 1.5 to 1.8 in all three sectors. The score follows in sector 19 alone. In
   the raw strips the 30 temporal modes of V2k30 already remove noise that is common to the pixels (v 2.12 and
   1.93), which is the part the star model removes.
3. Sector 73 loses on three factors: 59 of its 215 bins are empty, and on the 156 filled ones a track uses 104
   (c 0.80, a share of weight); V2k30 keeps 0.14 of a body there,
   and V4 pays v 0.46 and a null width of 1.92. V4k10 scores 2.78 against 2.96: no tested
   background repairs it.
4. Limits of the table: a tile of 140 px gives the temporal modes fewer pixels than the whole strip that the
   search cleans, so r of the strips may be low against production; the first run on whole strips gave scores of 3.8
   (sector 59) and 2.1 (sector 73) under V2k30 without a star model.

## Break-even of further sectors

[break_even.py](break_even.py): a family of N independent orbits per candidate raises a one-sector threshold T1 to T3
with N Q(T3) = Q(T1). The retained family threshold of 5.77 at 5 percent stands for 1.26e7 independent members.

```
independent members 1.26e+07
2010 WD81: signal gain 1.297
T1	T3	net_mag	largest_family
6.047	8.29	-0.059	3.4e+05
6.502	8.63	-0.024	2.4e+06
6.615	8.71	-0.016	4.0e+06
7.167	9.14	+0.018	5.4e+07
7.950	9.77	+0.059	3.1e+09
injected bodies: signal gain 1.224
T1	T3	net_mag	largest_family
6.047	8.29	-0.122	1.1e+04
6.502	8.63	-0.087	4.6e+04
6.615	8.71	-0.079	6.7e+04
7.167	9.14	-0.045	4.5e+05
7.950	9.77	-0.004	8.6e+06
```

The second block takes its three scores from score-factors.tsv (star-subtracted, V2k30): for bodies like the injected
ones the family costs depth at every threshold listed. The scores 9.77, 6.02 and 5.38 of 2010 WD81 are forced scores on star-subtracted cutouts (gls-flux-results.md), a
body of CCD 4 at 58 au; the strip scorer of the family search has produced no score of it. Under those scores three
sectors add 0.28 mag of signal and the family costs 0.26 to 0.34 mag, so a maximum over the family gains depth only
above a one-sector threshold of about 7. As an illustration with the same scores: J = (S59 + S73) / sqrt(2), which
leaves sector 19 out, would read 8.06 against the family threshold 5.77, a ratio of 1.40, and sector 19 alone 9.77
against the lowest shell threshold of CCD 3, 6.047, a ratio of 1.61. Hypothesis: the later sectors serve better as a
test of candidates that one sector ranks, where the number of trials is the number of candidates.

## Known bodies of CCD 3

[bodies.tsv](bodies.tsv), written by [make_bodies.py](make_bodies.py), holds on CCD 3 the 15 catalogued bodies inside the trial grid of CCD 3 and the two bright bodies below
its 30 au floor, with the JPL Horizons 3-sigma position error read on 2026-12-24: 9 are usable (under 5 arcsec) and 8
are lost (828 arcsec and more). Score, z and p of the usable bodies ([known_body_scores.py](../known_body_scores.py)):

| Body | V4 score | z | p | V2k30 score | z | p |
|---|---|---|---|---|---|---|
| (2002 CX224) | 3.03 | 2.2 | 0.014 | 2.32 | 1.74 | 0.0414 |
| (2004 VZ130) | 0.83 | -0.11 | 0.5382 | 0.3 | -1.06 | 0.8635 |
| 118228 (1996 TQ66) | 5.34 | 5.12 | 0.0001 | 5.28 | 5.67 | 0.0001 |
| 181855 (1998 WT31) | 0.6 | -0.61 | 0.7277 | 2.45 | 1.72 | 0.0467 |
| 470443 (2007 XV50) | 8.27 | 8.33 | 0.0001 | 7.29 | 8.31 | 0.0001 |
| 681280 (2004 VV130) | 3.25 | 2.78 | 0.0032 | 2.9 | 2.21 | 0.0188 |
| (2004 VG131) | 1.56 | 0.71 | 0.2372 | 1.63 | 0.66 | 0.2458 |
| 523746 (2014 UT114) | 13 | 17.54 | 0.0001 | 20.05 | 23.94 | 0.0001 |

- 248835 (2006 SX368) has too few bins: it moves 217 px at the top edge of the CCD.
- 523746 (2014 UT114), V 20.7 at 15.0 au, scores 13.0 under V4 and 20.1 under V2k30, above every body the blind search
  found on this CCD; the trial grid starts at 30 au. The cause of the difference of 7 between the backgrounds is open.
- Controls: the 8 lost bodies combine to z -1.89 (V4) and 0.58 (V2k30), the 8 backward tracks to -0.90 and -2.32;
  the usable bodies combine to 5.60 and 5.65.
- Verdict of the gate for V2k30 against V4: undecided. Eight bodies show a mean change of 1.42 in z at the earliest,
  0.80 among the six faint ones, and two bright bodies are too few for a test.

### 2018 PO175, added on 2026-12-31

JPL has listed (2018 PO175), V 22.0 at 39.4 au, since 2026-12-22. It enters from [added-bodies.tsv](added-bodies.tsv) as a
tenth usable body of CCD 3 (record K14):

| Body | V4 score | z | p | V2k30 score | z | p |
|---|---|---|---|---|---|---|
| (2018 PO175) | 7.38 | 7.68 | 0.0001 | 7.39 | 9.31 | 0.0001 |

- The blind searches found it at 7.66 (V4) and 8.50 (V2k30), so the best of their trials stands 0.28 and 1.11 above the
  score on the catalog track.
- It is here because a blind search found it. It can show that a change loses it, and its score says nothing of how many
  bodies the search misses.
- With it the verdict of V2k30 against V4 over both CCDs stays undecided: mean changes of +0.93 over 19 bodies, +2.01 over
  9 bright ones and -0.04 over 10 faint ones, with smallest visible changes of 0.97, 1.77 and 0.69. Both runs find the same
  five bodies, and the controls hold. [verdict.txt](verdict.txt) holds this verdict; the numbers below are those of the 18
  bodies before it.

## Known bodies of CCD 4, and the verdict over both CCDs

[make_bodies.py](make_bodies.py) builds both CCDs by one rule: the in-grid bodies of
[forced-scores.tsv](../in-grid-forced-scores/fixed-exclusion/forced-scores.tsv), plus bodies brighter than V 22 on
science pixels below the 30 au floor that the table lacks, classed by the larger JPL 3-sigma error of
[uncertainty.tsv](uncertainty.tsv) (usable under 5 arcsec). On CCD 4 the second set is empty. CCD 4 holds 10 usable and
2 lost bodies. (2018 RW137), V 21.5, has no error estimate at JPL Horizons (`n.a.`, read again on 2026-12-25) and takes
its class from a second source.

### The MPC error of (2018 RW137)

[mpc_uncertainty.py](mpc_uncertainty.py) propagates the Cartesian covariance of the MPC orbit record to sector 19 and
writes [mpc-uncertainty.tsv](mpc-uncertainty.tsv): the 3-sigma major axis on the sky is 0.275, 0.319 and 0.394 arcsec
at the start, middle and end, so the body is usable. The record
[mpc-orb-2018-RW137.json](mpc-orb-2018-RW137.json) is the answer of the public MPC get-orb service, fetched on
2026-12-25, sha256 628d2bdaf87cab12898d760761c59c15153bb587bf6cdadde4232dae4aead02b.

- Frame: the energy and difference-step checks of the script cannot show that the state is read in the right frame.
  The MPC state at its epoch (JD 2461200.5) equals the JPL Horizons heliocentric ecliptic vector
  ([query of 2026-12-25](jpl-horizons-2018-RW137-vectors.txt): -5.952138908, 33.420740533, 6.229079722 au) to 2e-5 au
  per axis. The two-body propagation of the script gives geocentric astrometric RA, Dec of 86.2835, 37.9691 on
  2019-11-28 and 85.5340, 37.9419 on 2019-12-23 against 86.31181, 37.97798 and 85.56104, 37.95089 at Horizons
  ([query of 2026-12-25](jpl-horizons-2018-RW137-geocentric.txt)): 86 and 83 arcsec apart, the size a
  heliocentric two-body path leaves over 6.5 years, where a wrong frame leaves degrees. --check compares both, the
  places at 0.05 degree.
- Covariance: the Horizons answers place the state, not its covariance. The Jacobian of the cometary elements of the
  state maps the Cartesian covariance onto the 1-sigma values the record lists for q, e, i, node, argument of
  perihelion and perihelion time to 3 parts in a million; a covariance turned by the obliquity in either sense gives
  6.6 to 7.2 times the listed inclination and node values. The script stops at a relative difference of 0.001.
- Mass model: the planets enter as mass added to the Sun. Without that mass the major axis changes by under 0.05
  percent, and the script stops at 1 percent. The tidal part of the planetary perturbation on the mapping is not
  measured; the limit of 5 arcsec stands 13 times above the largest axis.
- U: the record holds U 3. U rates the runoff per decade outside the observed arc, and sector 19 (2019-11-28 to
  2019-12-23) lies inside the arc of 47 observations over 6 oppositions, 2018 to 2026, where the fit interpolates. U
  does not govern the class.

Forced scores of the usable CCD 4 bodies, with the null-track seed of the retained CCD 4 passes:

| Body | V | V4 score | z | p | V2k30 score | z | p |
|---|---|---|---|---|---|---|---|
| (1998 WS31) | 23.4 | 2.33 | 1.65 | 0.0533 | 1.49 | 0.50 | 0.3076 |
| (2004 TE282) | 23.2 | 0.82 | -0.21 | 0.5847 | 1.93 | 0.88 | 0.1852 |
| (2004 TX357) | 23.3 | 0.32 | -0.78 | 0.7816 | 1.25 | 0.27 | 0.3874 |
| 143991 (2003 YO179) | 21.7 | 3.14 | 2.52 | 0.0095 | 2.08 | 1.52 | 0.0637 |
| 19521 Chaos (1998 WH24) | 20.8 | 9.87 | 9.96 | 0.0001 | 9.95 | 11.89 | 0.0001 |
| 84922 (2003 VS2) | 19.6 | 12.66 | 14.00 | 0.0001 | 17.59 | 20.98 | 0.0001 |
| (2010 VE253) | 22.7 | 3.34 | 3.40 | 0.0006 | 2.15 | 1.15 | 0.1263 |
| (2010 WD81) | 21.3 | 11.11 | 11.42 | 0.0001 | 10.32 | 15.22 | 0.0001 |
| (2018 RW137) | 21.5 | 4.55 | 4.36 | 0.0001 | 5.08 | 5.41 | 0.0001 |
| 757460 (2003 UP292) | 21.9 | 5.97 | 6.16 | 0.0001 | 3.84 | 3.44 | 0.0006 |

Verdict of V2k30 against V4 over CCDs 3 and 4 ([verdict.txt](verdict.txt), gate `core-tess-known-body-gate`):
**undecided**.

| Group | Bodies | Mean change in z | Smallest visible change |
|---|---|---|---|
| all | 18 | +0.89 | 1.03 |
| bright (V under 22) | 8 | +2.06 | 2.01 |
| faint | 10 | -0.04 | 0.69 |

- The CCD 3 run alone read undecided with a smallest visible change of 1.42 in z over eight bodies.
- The bright mean rises mostly through 84922 (+7.0), 523746 (+6.4) and 2010 WD81 (+3.8); the sign-flip test does not
  pass at 0.05.
- Controls hold in both runs: the 10 lost bodies combine to z -1.81 (V4) and 0.79 (V2k30), the 18 backward tracks to
  -0.42 and -2.76, inside the limit of 3.
- Blind finds from the retained peak tables cover all 18 bodies on both sides. CCD 3 finds 470443 under V4 (threshold
  7.17) and under V2k30 (8.44). CCD 4 finds 84922, 2010 WD81 and Chaos under V4 (threshold 7.27,
  [blind-s19-ccd4-v4-results.md](../blind-s19-ccd4-v4-results.md)) and the same three under V2k30 (7.01). Four found
  before and the same four after: the blind finds agree with the undecided verdict.
- The exact sign-flip test covers 24 bodies (16 before), since the two CCDs hold 18 scored usable bodies (19 with 2018 PO175).

Limits of this run:

- 2010 WD81 reads 10.32 under V2k30 here and 10.92 in forced-scores.tsv. hypothesis: the scoring window causes the
  difference, 240 by 90 px wider than the core here and 80 by 24 in the engine.
- A body counts as covered when the tables hold its own core. A body within 2 px of a core edge whose neighbor core is
  absent can read as a miss; no usable body lies that close to a core edge.
- The CCD 4 work directory is a rebuild with 190 bins; its replay of the retained 2010 WD81 score agrees to 0.0000 on
  one core, and the content of the other frames is unverified.
- A change in z is not a change in score: 2010 WD81 falls from 11.11 to 10.32 in score and rises from 11.42 to 15.22
  in z.
- No smaller loss than that of every scored body has been shown on real data.

## What the gate can see

- [gate_power.py](gate_power.py) lowers the score of each usable body above its null mean by a fixed share and keeps the
  null scores: the verdict is worse from a loss of 1 percent on, for both retained score files. That is the bound
  without new noise; the sign-flip test reads the agreement of signs, so a loss that leaves the noise untouched is
  seen at any size.
- A real change draws the noise again. Between V2k30 and V4 the seven bodies other than 523746 differ by a standard
  deviation of 1.1 in z. As a rough scale, the gate's own figure 1.645 s / sqrt(n) gives 0.74 for six bodies with that
  scatter, and 0.80 for the retained faint group, whose scatter is 1.19. It is no boundary of the verdict, since the
  sign-flip test reads signs and magnitudes together: five falls of 0.01 and one of 2.7 are worse at p 1/64 with a
  mean of 0.46.
- A known-bad run on the images: with every catalog position moved by 6 columns and 4 rows (`--offset 6,4`, V4) the
  gate reads worse against the retained V4 scores on the eight usable bodies scored in both runs (248835 has no
  score): they fall by 4.64 in z on average, the six faint ones by 1.79, and none exceeds z 1.10 on the moved positions. One lost body leaves its core by the move, so the command also reports
  that the runs cover other controls and exits 1 (record K11). This shows the loss of every scored body; no smaller
  loss has been shown on real data.

## Second verdict from the asteroid set

`judge-set` compares two score tables of the asteroid set, or two columns of one, by the mean log ratio of the z of
each body, with the bodies of one 256-pixel core left out together in the jackknife
([known_body_gate.py](../../../../gororoba_quantum/tess/known_body_gate.py), `judge_set`). Better or worse needs a mean
further from zero than 1.645 standard errors.

    "$PYTHON" known_body_scores.py judge-set asteroid-calibration/asteroid-scores.tsv --columns raw_z,star_z

The before table alone chooses the bodies, so a change cannot remove the bodies it hurts: a body whose before score
is not positive or is capped is left out. A kept body whose after score is below 0.1 times its before score, a score at
or below zero included, enters at that floor, a loss of 90 percent. A kept body capped after stays with its score, a
lower bound of its gain.

Measured on [asteroid-scores.tsv](../asteroid-calibration/asteroid-scores.tsv), star-subtracted after raw scores:
better, exit 0; the exchanged columns read worse, exit 1.

| Before, after | Bodies kept | Before not positive | Capped before | At the floor | Capped after | Mean ln ratio | Standard error | Smallest visible change |
|---|---|---|---|---|---|---|---|---|
| raw, star | 3588 | 49 | 520 | 19 | 334 | +0.2990 | 0.0088 | ratio 1.0145 |
| star, raw | 3252 | 51 | 854 | 19 | 0 | -0.3354 | 0.0086 | ratio 1.0142 |

Both rows use 64 cores. Limits:

- The bodies move 25 to 60 arcsec an hour, so the verdict does not test how much of a slow body the background removes.
- A body capped or not positive before leaves the mean, so the verdict does not read a change in those bodies.
- The floor bounds the weight of one lost body at ln 0.1: a gain of the others larger than that share still reads better.
- A gain has no ceiling, and a body with a small before score that is noise tends to rise in a new scoring, toward
  better. The bodies with a before score below 1 add 0.0005 to the first mean and -0.0024 to the second.
- The smallest visible change holds for the spread of this comparison; another change has its own standard error.
- The retained table compares the two star treatments only. A verdict on another change needs two scored tables.

## Limits

- The gate reads forced scores; the blind finds enter as lists or from the peak tables of a search run, against the
  largest reversed value of that run (a single threshold, not the shell thresholds).
- The 19 scored usable bodies of CCDs 3 and 4, 18 before 2018 PO175, bear a verdict on large changes alone.
- Injected bodies are Gaussians on rounded tracks. Real asteroids on JPL tracks give 0.80 of their expected flux in a
  scratch run (record K8), which is not part of this directory.

## Commands

    "$PYTHON" known-body-gate/score_factors.py strips SCRATCH OUT.tsv CONES V2k30,V4,V4k10
    "$PYTHON" known-body-gate/score_factors.py s19 SCRATCH OUT.tsv CONES
    "$PYTHON" known-body-gate/make_bodies.py [--check]
    "$PYTHON" known_body_scores.py score WORKDIR OUT.npz [--ccd 4] [--variant V2k30]
    "$PYTHON" known_body_scores.py judge BEFORE.npz AFTER.npz
    "$PYTHON" known_body_scores.py judge --before CCD3.npz CCD4.npz --after CCD3.npz CCD4.npz [--peaks-before CCD FORWARD REVERSE]
    "$PYTHON" known_body_scores.py judge-set BEFORE.tsv AFTER.tsv [--column star_z]
    "$PYTHON" known-body-gate/gate_power.py SCORES.npz

SCRATCH is the workspace scratch directory with the sector 19 cubes and the strips; the two `score_factors.py`
commands and `score` need a GPU. The retained score files of V4 and V2k30 are `scores-ccd3-*.npz` and
`scores-ccd4-*.npz` (4.8 MB together). `sh ci/pr_checks.sh tests tests/test_tess_known_body_gate.py` checks the gate, the budget and the
break-even on planted inputs.
