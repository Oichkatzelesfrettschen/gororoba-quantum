# Prediction record: segment-consistency vetting of the stage 3 forward peaks

Written before the vetting run. Exploratory in method (Han et al. 2026, arXiv 2611.18452, Section 2.3, use six
segments with consistent flux); the thresholds below are fixed here.

## Inputs

Stage 3 residual (`BACKGROUND3 = "V2k30"`), matched filter and score images as `search_core` builds them at commit
333e93a1e, forward cube unless marked reversed. Along each peak's trial track, the per-bin score u_t and weight W_t at
the peak pixel; bins split into six segments, three per TESS orbit, of near-equal bin count. Segment score
T_s = sum psi u_t / sqrt(kappa sum W_t) over the segment.

| Role | Peak (core, column, row, au) | snr |
|---|---|---|
| candidate | 0,7 at 117, 1901, 33 au | 7.078 |
| real controls | VS2 2,2 at 730, 712; WD81 1,6 at 431, 1735; Chaos 4,0 at 1220, 230 | 17.52, 10.77, 10.03 |
| null controls (reversed cube) | 1,2 at 305, 526 (R3); 0,7 at 291, 1966 | 7.013, 5.818 |

## Rule

A peak is segment-consistent when at least 5 of 6 segments have T_s > 0 and the largest positive T_s carries at most
40 percent of the sum of positive T_s.

## Predictions

- SV-1: VS2, WD81 and Chaos are segment-consistent.
- SV-2: the candidate is not segment-consistent. Prior: 50 of 64 reversed per-core maxima sit at 30 or 33 au, and the
  candidate sits at 33 au at 0.84 of the escape speed, where the null peaks sit.
- SV-3: at least one null control is not segment-consistent; if both pass, the rule has no power and SV-2 decides nothing.

## Falsifiers

SV-2 fails if the candidate is segment-consistent while both null controls fail; the candidate then stays open for a
second-sector or ephemeris check, and no forced score admits it.
