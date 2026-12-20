# Results: sector 19 blind search, stage 1 (the retained 140 pixel square)

Scored against [PREDICTIONS-blind-s19.md](PREDICTIONS-blind-s19.md), committed before any search code existed. The
detector froze at 690f2d81e, the commit that first ran it (the library `gororoba_quantum/tess/blind_search.py` and
the driver [blind_search_s19.py](blind_search_s19.py) of a43935938; the review later added a guard to `search()`
that raises where the reversed null fails and changes no statistic). Runs on the compute
workstation, one core under a 2 GB cap: `residual` (287 s), `search forward` (251 s), `search reverse` (273 s), the
twelve `search inject:FACTOR:DISTANCE` runs (456 to 529 s each), then `admit` and `injscore`, which postdate the
freeze and only read peak lists. Tables: [blind-s19/forward.tsv](blind-s19/forward.tsv),
[blind-s19/reverse.tsv](blind-s19/reverse.tsv) (200 peaks per statistic each),
[blind-s19/admit.tsv](blind-s19/admit.tsv) and [blind-s19/injections.tsv](blind-s19/injections.tsv).

## Search volume

190 three-hour bins over 24.97 days, 140 by 140 pixels, 14 distances from 30 to 103.6 au, and 15,930 velocity trials
inside the escape disks, every one a distinct integer track. One search takes about 4 minutes on one core.

## Verdicts

| Prediction | Result | Verdict |
|---|---|---|
| BS-1: the highest robust forward peak lies within 2 px and 0.1 px/day of the JPL track of 2010 WD81 at t0 and exceeds the largest reversed peak | rank 1, value 13.722, 0.22 px and 0.011 px/day from the JPL track, trial distance 58.46 au; reversed maximum 9.958 (ratio 1.378) | holds |
| BS-2: robust rank at or above the plain rank, with a larger ratio to the reversed maximum | plain search: no peak within 2 px among its 200 highest (plain forward maximum 152.7 at (17, 88), plain reversed maximum 158.5) | holds |
| BS-3: injections at 2x recovered above the reversed maximum in at least 80 percent; at 0.5x in at most 50 percent | 2x: 16 of 16; 1x: 10 of 16; 0.5x: 0 of 16 | holds |

## Candidates

The committed rule names a candidate as a forward robust peak above the largest reversed robust peak (9.958). Only the
rank 1 peak, 2010 WD81, clears it; the next forward peaks read 9.56, 9.29 and 9.00. Stage 1 finds no new object in
this square.

Most of the forward peaks from rank 2 to 11, and the twelve highest reversed peaks, sit in a band at x = 16 to 26
pixels, where the plain statistic also reads 34 to 80; the band appears with either time direction, so it is a static
residual (a star-subtraction or detector feature), not a moving source. The reversed maximum the rule compares against
lies in that band. Outside it, the highest forward peaks are 8.79 at (58, 52) and 8.38 at (74, 69).

## Conditions of the null

The reversed search is a null only where TESS's velocity perpendicular to the line of sight, u, is large against the
escape speeds of the grid. A body at distance D with tangential velocity V appears in the reversed bins as a trial at
distance D' = k D with velocity near (1 + k) u - k V, so |u| at least twice the largest escape speed of the grid puts
every such trial outside its escape disk; the condition is sufficient, not necessary, and covers the grid's distances
of 30 au and beyond. `reversal_null_guard` (added after the review, raising only where the
condition fails) measures |u| = 1.622e-2 au/day (28.1 km/s) at t0 for this field against a bound of 8.739e-3
au/day (twice the escape speed at 31 au). The condition fails near quadrature, which camera 1 fields, pointed near
opposition, do not reach; the guard refuses such a field.

The grid takes the heliocentric distance as D + 1 au. For this field the true distances at 30, 58.46 and 100 au are
30.947, 59.409 and 100.946 au, so the escape disks are 0.09 percent too small, which moves no trial at the grid's
spacing.

## Deviations from the prediction record

- The record states a reflex curvature of about 4.7 pixels at 57 au over 27 days. The timing unit measured 1.24 pixels
  of largest departure from the chord over the sector 19 bins at 57 au. The 10 percent distance step therefore moves
  the curvature by about 0.12 pixel, so neighbouring distance trials are nearly degenerate, and the trial distance of a
  peak locates the object only loosely (2010 WD81 peaks at the 58.46 au trial).
- At 30 au the injected tracks at +-50 pixels leave the square for part of the sector; the 50 percent coverage rule of
  the driver keeps them, and they are scored like the others.

## Reading

On a square that holds one known distant object, the frozen robust detector ranks that object first among 771
forward peaks, 0.22 pixel from its JPL position and 0.011 px/day from its JPL rate, with no knowledge of its orbit.
The plain matched-filter stack over the same bins loses it below 200 peaks driven by heavy-tailed bins, which is the
falsified noise model of [detector-falsification.md](detector-falsification.md) seen in a search. Completeness sits
between half and the full 2010 WD81 amplitude: 0 of 16 at 0.5x, 10 of 16 at 1x, 16 of 16 at 2x, at a null threshold
that a static residual band sets.

The 1x recoveries fall with the injected row: 4 of 4 at y = 119.5, 3 of 4 at 94.5, 2 of 4 at 44.5 and 1 of 4 at
19.5. Hypothesis (from the review): the lower rows sit in higher local noise; the check is the summed weight
sum_t W_t along the sixteen injected tracks against their recovery.

Stage 1 covers 140 by 140 pixels, 0.5 percent of camera 1 CCD 4; it says nothing about the rest of the CCD. The
full CCD does not fit this detector as written: one track offset computed at one field centre cannot serve 2048
pixels, and one reversed maximum over the whole CCD would be set by its worst static artifact. Stage 2 therefore
starts from a successor prediction record (per-square track centres, a per-square null, margins and the cleaner
rule), written before its cube is built. The 1,155 calibrated FFIs (41.06 GB) are on the compute workstation.

Evidence class: measured, scored against a committed prediction; the candidate statement is bounded by this square and
this null.
