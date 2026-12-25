# Known-body gate and the factors of a score

Evidence class: measured on sector 19 camera 1 CCD 3 and on the strips of sectors 59 and 73 of the cross-sector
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

[bodies.tsv](bodies.tsv) holds the 15 catalogued bodies inside the trial grid of CCD 3 and the two bright bodies below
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

- The gate reads forced scores; the blind finds enter as lists that the caller supplies.
- Eight bodies bear a verdict on gross faults alone. CCD 4 holds nine more usable bodies and has no cube on this host.
- Injected bodies are Gaussians on rounded tracks. Real asteroids on JPL tracks give 0.80 of their expected flux in a
  scratch run (record K8), which is not part of this directory.

## Commands

    "$PYTHON" known-body-gate/score_factors.py strips SCRATCH OUT.tsv CONES V2k30,V4,V4k10
    "$PYTHON" known-body-gate/score_factors.py s19 SCRATCH OUT.tsv CONES
    "$PYTHON" known_body_scores.py score WORKDIR OUT.npz [--variant V2k30]
    "$PYTHON" known_body_scores.py judge BEFORE.npz AFTER.npz
    "$PYTHON" known_body_scores.py judge-set BEFORE.tsv AFTER.tsv [--column star_z]
    "$PYTHON" known-body-gate/gate_power.py SCORES.npz

SCRATCH is the workspace scratch directory with the sector 19 CCD 3 cube and the strips; the three scoring commands
need a GPU. `sh ci/pr_checks.sh tests tests/test_tess_known_body_gate.py` checks the gate, the budget and the
break-even on planted inputs.
