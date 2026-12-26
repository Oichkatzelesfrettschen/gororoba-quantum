# Result: a smaller box median recovers more faint injected bodies; the size is left open between 7 and 9 pixels

Records: [PREDICTION.md](PREDICTION.md) (six records with their times; none was committed before its run). Probe:
[background_box_size.py](background_box_size.py). Engine: the variants V4b5 to V4b13 of [blind_search_ccd.py](../blind_search_ccd.py), V4
with an N by N box median; V4 is the 15 by 15 case and the default background is unchanged. Sector 19, camera 1. Evidence class:
measured, RTX 4090 workstation, engine at sha256 bfcf3c540f0f3a53 with the box half-width replaced at run time (see "The named
variants").

## Faint injections through the blind search, CCD 3 (record 5)

Retained: [tables/](tables/) holds admit3's injection and threshold tables and the eight largest snr peaks of each pass for every size;
`background_box_size.py score tables --check` recomputes [recovery.tsv](tables/recovery.tsv). 256 injected tracks, 64 at each of 0.55,
0.65, 0.75 and 0.85 of 0.91 e/s, at 33, 45, 60 and 80 au.

| Box | Threshold R | Recovered of 256 | By factor 0.55, 0.65, 0.75, 0.85 | Gained, lost against 15 | Sign test p | Paired score change, percent | Recovered at the 15 px threshold |
|---|---|---|---|---|---|---|---|
| 15 | 7.167 | 159 | 17, 34, 51, 57 | | | | 159 |
| 11 | 7.189 | 169 | 20, 37, 52, 60 | 12, 2 | 0.013 | +3.96 +- 0.23 | 169 |
| 9 | 7.175 | 176 | 21, 39, 56, 60 | 18, 1 | 7.6e-05 | +6.10 +- 0.33 | 178 |
| 7 | 7.093 | 188 | 26, 43, 58, 61 | 29, 0 | 3.7e-09 | +8.20 +- 0.45 | 182 |
| 5 | 8.128 | 134 | 5, 26, 45, 58 | 4, 29 | 1.1e-05 | +7.84 +- 0.57 | 180 |

The control held: the 15 by 15 passes give R = 7.167 and the forward peaks 8.353 at (1988, 713) and 7.657 at (1433, 1998).

| Line | Predicted | Measured | Verdict |
|---|---|---|---|
| (a) recovered at 15 | 112 (95 to 130); 6, 19, 35, 51 by factor | 159; 17, 34, 51, 57 | fails: the forecast was too low |
| (b) R within -3 to +6 percent of 7.167 | at 9, 7 and 5 | +0.1, -1.0, +13.4 percent | holds at 9 and 7, fails at 5 |
| (c) paired score change | +3, +6.5, +9, +11 percent, each within 2.5 | +3.96, +6.10, +8.20, +7.84 | holds at 11, 9 and 7, fails at 5 |
| (d) recovered against 15 | +6 to +16, +14 to +32, +20 to +45, +10 to +50 | +10, +17, +29, -25 | holds at 11, 9 and 7, fails at 5 |
| (e) the find stays found | at every size | 8.353, 8.735, 9.197, 9.628, 9.793 | holds |
| (e) no new forward peak above R | at every size | three at 7 by 7 | fails at 7 |

- **5 by 5 loses at its own threshold only.** One reversed peak at (62, 345) sets R = 8.128; it reads 7.093 at 7 by 7 and is not among the
  eight largest reversed peaks at 15, 11 or 9 ([peaks-b5.tsv](tables/peaks-b5.tsv)). At one common threshold 5 by 5 recovers as many as
  7 by 7 (180 and 182 at 7.167). The score gain stops between 7 and 5.
- **Three new forward peaks at 7 by 7.** 7.588 at (105, 271), 94 au; 7.503 at (1844, 805), 64 au; 7.131 at (154, 137), 33 au, against
  R = 7.093. [new-peaks.tsv](tables/new-peaks.tsv) follows each place across the sizes (`background_box_size.py trace`; the peak tables
  it reads are not retained here): they read 6.246, 5.693 and 5.966 at 15 by 15 and rise at every step down to 7; at 9 by 9 they read
  7.030, 6.567 and 6.683 against R = 7.175, and at 5 by 5 none stands above R = 8.128. Record 6: JPL sb_ident returns 2018 PO175 at 32 arcsec from (1433, 1998) and 470443 (2007 XV50) at 34 arcsec from
  (1988, 713), so both controls hold, and no slow body at the three places: one body within 0.05 degree of (105, 271), 2022 SK18 at
  124 arcsec moving 37 arcsec per hour, and none at the other two. The answers are not retained here.
- **An empty catalog answer leaves the three peaks open.** The peak at (1433, 1998) had no catalog entry on 2026-12-21 and has one since
  2026-12-22. Under exchangeable passes the three largest of the six non-body maxima at 7 by 7 all fall in the forward pass with
  probability 1 in 20. A forced score in another sector, or a ground-based stack along each track, decides them; neither is run.

## Which size

Two readings of record 5 stand, and this change makes neither the search default.

- **By the decision rule written beforehand: 7 by 7.** It recovers the most (188; no larger box lies within 8).
- **By the count-against lines written beside it: 9 by 9.** "A new forward peak above R at 7 or 5 that is not a catalogued body" is met
  three times at 7 by 7, and "R rising by more than the grid scores" at 5 by 5. 9 by 9 passes every line: +17 recovered where 16 is
  asked, R unchanged, no new peak. Its margins are thin: one injection over the line, and its two largest forward peaks away from the
  two finds read 7.058 and 7.030, 0.12 and 0.15 under R ([peaks-b9.tsv](tables/peaks-b9.tsv)).
  This reading was made after the data.

The measured statement that does not depend on the choice: against 15 by 15, the boxes of 11, 9 and 7 pixels each recover more of the
same 256 injected tracks at their own thresholds (sign tests 0.013, 7.6e-05 and 3.7e-09), and the gain grows as the box shrinks to 7.

## The known slow bodies, CCDs 3 and 4 (records 1, 3 and 4)

[tables/known-bodies.tsv](tables/known-bodies.tsv): z of the forced score of the 18 usable bodies at each size, from
[known_body_scores.py](../known_body_scores.py) score with the box replaced at run time; the score arrays are not retained here.

| Box against 15 | 13 | 11 | 9 | 7 | 5 |
|---|---|---|---|---|---|
| mean change of z, 18 bodies | +0.13 | +0.31 | +0.53 | +0.84 | +1.04 |
| 8 bright bodies | +0.27 | +0.67 | +1.14 | +1.74 | +2.26 |
| 10 faint bodies | +0.02 | +0.02 | +0.05 | +0.12 | +0.06 |

- Record 1 failed: predicted undecided and within 0.25, measured a verdict of better with +0.31 (17 bodies then, +0.28). A slow body stays
  on a few pixels for the whole sector, so background structure between 11 and 15 pixels does not average along its track.
- Record 3 held on every line; 757460 (2003 UP292) falls by 0.145 from 11 to 9, the one bright body that falls, at the edge of line (d).
- Record 4: (a) and (c) held; (b) failed, since 5 by 5 lies above 7 by 7 on the bright mean. The assumed mechanism is refuted in its
  second half: the median of 25 pixels does not cost the score what a linear estimate of its flux loss gives. hypothesis: the residual
  background is correlated on 5 to 15 pixels and a small box whitens it; the spread of the null falls by 1.5 to 14.8 percent from 13 to
  5 pixels while the forced score rises by 1.4 to 11.4 percent (medians of the bright bodies; not retained here).
- The gain is uneven below the bright class: of the seven bodies with z between 2 and 6.2 at 15 by 15, three fall at 5 by 5 (by 0.98,
  1.16 and 0.75).

## Full search at 11 by 11 (record 2)

Held on every line; the tables of this run are not retained here. Thresholds 7.189 (CCD 3) and 7.487 (CCD 4) against 7.167 and 7.268;
the four finds stay found with forward peaks higher by 0.38, 0.13, 0.53 and 0.42; grid7 with the standard factors recovers 252 of 256
by the threshold at both sizes, with a mean paired change of the peak score of +0.462 +- 0.013; the two forward peaks above the CCD 3
threshold are the two of 15 by 15. On CCD 4 the threshold rises by 3.0 percent and the finds by 1.1 to 5.2 percent, so that CCD shows no
net gain at the threshold.

## The named variants

The runs above replaced the half-width argument of the box median, and for record 5 the grid7 factors, at run time on the engine at
sha256 bfcf3c540f0f3a53. Core (7, 2) of CCD 3 was computed again on the same card with this change (engine sha256 c2bcae274d9e26e8):

| Pass | Command | sha256 of core-7-2.tsv | Against the retained run |
|---|---|---|---|
| forward, 9 by 9 | search3 --variant V4b9 | 473121bfe18a84c4 | byte-identical |
| forward, 7 by 7 | search3 --variant V4b7 | f2c944c255b86bbc | byte-identical |
| faint grid7, 9 by 9 | background_box_size.py faint search3 --variant V4b9 | f3af6a59e757ddb1 | byte-identical |
| faint grid7, 7 by 7 | background_box_size.py faint search3 --variant V4b7 | c856e37cb65b4bcb | byte-identical |

The 9 and 7 pixel tables differ from each other, and the faint table differs from the standard-grid table of the same core, so the
comparison can fail. One core of 64 was recomputed; sizes 5, 11 and 13 were not, and rest on the unit test of the half-width.

## Limits

- One sector, one camera. The injection test covers CCD 3 only; CCD 4 at 11 by 11 shows a threshold that rises with the finds.
- R is the single largest reversed peak of a CCD, so the recovered count at a size's own threshold moves with one value; the last
  column of the table removes that dependence and keeps the order 15, 11, 9, 7.
- The injections sit on the grid7 lattice; depth off the lattice is not measured.
- 13 by 13 has forced scores and no search; 5, 7 and 9 have no CCD 4 search.
- The search default and the retained passes stay on 15 by 15.
