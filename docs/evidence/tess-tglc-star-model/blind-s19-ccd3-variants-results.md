# Background variants on a fresh CCD (sector 19 camera 1 CCD 3): results

[PREDICTIONS-blind-s19-ccd3-variants.md](PREDICTIONS-blind-s19-ccd3-variants.md), committed before any pass on this CCD,
compares four stage 3 backgrounds on camera 1 CCD 3: the incumbent V2k30 (window residual less 30 temporal modes), V4
(3-day window residual less the column median and a 15-pixel box median), and V4 less its top 3 (V4k3) or 10 (V4k10)
temporal modes. Each variant ran its reverse, forward and grid7 passes over the 64 cores of
`blind_search_ccd.py search3`: V2k30 at 840ae0177, the three V4 variants at 453611dec, which adds the all-NaN column
fix to `column_median_subtract` that V2k30 never calls. `admit3` and
[blind_s19_ccd3_shape.py](blind_s19_ccd3_shape.py) (at 63273774f) produce the evidence in
[blind-s19-ccd3/](blind-s19-ccd3/), one folder per variant, with the shape step under `shape/`.

## Result

V2k30 is replaced. Every challenger clears the selection rule: over the 192 tracks of factors 1, 1.5 and 2, V4 recovers
189, V4k3 188 and V4k10 184 under their shell thresholds, against V2k30's 166. The record sets no order among
challengers; V4 and V4k3 differ by one track, inside binomial scatter, so these data choose the V4 family and do not
separate V4 from V4k3. Temporal modes carry the completeness fall with distance that stage 3 showed on CCD 4, at least in
part: within the V4 family, which differs only in its mode count, an 80 au copy keeps the forced amplitude of a 33 au
copy without modes and loses 16 percent with 10. Under the registered discovery standard, a forward peak above its shell threshold, each
variant lists 2 to 4 uncatalogued positions, about the one per shell that chance gives; core 5,7 alone recurs across
backgrounds, and it stays a candidate below the discovery standard.

## Predictions

| Prediction | Measured | Verdict |
|---|---|---|
| V-1: R_S4 at least 0.5 below R_S1 for every variant | V2k30 6.52 against 8.23; V4k10 7.53 against 8.21; V4 7.17 against 6.05; V4k3 7.83 against 6.52 | misses: under V4 and V4k3 the far shell holds the highest reversed maximum |
| V-1 falsifier: R_S4 within 0.5 of R_S1 for V2k30 | 6.52 against 8.23 | not met: the CCD 4 fall with distance recurs on CCD 3 under V2k30 |
| V-2: V4k3 or V4k10 recovers more factor-1 tracks at 80 au than V2k30 | V4k3 16, V4k10 16, V2k30 6 of 16 | holds |
| V-3: the 80 au over 33 au forced-amplitude ratio at least 0.1 higher under V4 than V2k30 | V4 1.016, V2k30 0.480 | holds; the mechanism reading is narrower (Forced amplitudes) |
| V-4: under V2k30, shell thresholds recover at least 3 more 80 au factor-1 tracks than R | 6 against 1 | holds |
| V-5: 35 to 65 percent of reversed maxima and at most 15 percent of recovered tracks null-like, every variant | reversed maxima of 64: V2k30 14, V4 63, V4k3 63, V4k10 57 (one fit without a finite width); recovered tracks: 1 of 229, 184 of 253, 159 of 252, 82 of 248 | misses for every variant |
| Selection: a challenger exceeds V2k30 by at least 10 of 192 | +23, +22, +18 | V2k30 replaced |

## Thresholds and completeness

Shell thresholds R_s, the largest reversed shell maximum over the 64 cores (`thresholds.tsv`):

| Variant | S1 (30, 33 au) | S2 (36 to 48 au) | S3 (53 to 71 au) | S4 (78 to 104 au) | R |
|---|---|---|---|---|---|
| V2k30 | 8.234 | 8.437 | 7.639 | 6.520 | 8.437 |
| V4 | 6.047 | 6.502 | 6.615 | 7.167 | 7.167 |
| V4k3 | 6.525 | 6.497 | 6.933 | 7.832 | 7.832 |
| V4k10 | 8.206 | 7.914 | 7.150 | 7.534 | 8.206 |

Recovered grid7 tracks out of 16 per cell, by shell threshold and by R (`injections-grid7.tsv`, `admit-summary.txt`);
the factor is of 0.91 e/s:

| Variant | Factor | 33 au | 45 au | 60 au | 80 au |
|---|---|---|---|---|---|
| V2k30 | 1 | 12/12 | 14/14 | 10/5 | 6/1 |
| V2k30 | 1.5 | 16/16 | 15/15 | 15/14 | 14/10 |
| V2k30 | 2 | 16/16 | 16/16 | 16/16 | 16/14 |
| V2k30 | 3 | 16/16 | 16/16 | 16/16 | 15/15 |
| V4 | 1 | 14/14 | 15/14 | 16/16 | 16/16 |
| V4 | 1.5 | 16/16 | 16/16 | 16/16 | 16/16 |
| V4 | 2 | 16/16 | 16/16 | 16/16 | 16/16 |
| V4 | 3 | 16/16 | 16/16 | 16/16 | 16/16 |
| V4k3 | 1 | 14/14 | 15/12 | 16/15 | 16/16 |
| V4k3 | 1.5 | 16/16 | 16/16 | 16/16 | 15/15 |
| V4k3 | 2 | 16/16 | 16/16 | 16/16 | 16/16 |
| V4k3 | 3 | 16/16 | 16/16 | 16/16 | 16/16 |
| V4k10 | 1 | 14/14 | 12/12 | 15/14 | 16/13 |
| V4k10 | 1.5 | 16/16 | 16/16 | 16/16 | 15/14 |
| V4k10 | 2 | 16/16 | 16/16 | 16/16 | 16/16 |
| V4k10 | 3 | 16/16 | 16/16 | 16/16 | 16/16 |

Hypothesis for V-1: a slow track stays on a pixel for most of the sector, so it matches stationary residual structure,
and only the temporal modes remove that structure; under V4 and V4k3 the far shell therefore carries the largest null
peak, and the shell thresholds keep that shell's false alarms from setting the near shells' threshold. Where the rank-1
reversed maxima sit supports it: under V2k30, 52 of 64 lie at 30 or 33 au and 1 in S4; under V4, 36 of 64 lie in S4
(the null rows of `shape/stamps.tsv`). The per-shell gain of V-4 holds under V2k30, where S4 lies lowest.

## Forced amplitudes

The median ePSF amplitude per unit factor of the 64 grid7 copies at each distance, in the stamp's residual units
(`shape/summary.txt`):

| Variant | Temporal modes | 33 au | 80 au | 80 over 33 |
|---|---|---|---|---|
| V4 | 0 | 2.85e-6 | 2.90e-6 | 1.016 |
| V4k3 | 3 | 2.55e-6 | 2.57e-6 | 1.007 |
| V4k10 | 10 | 2.19e-6 | 1.85e-6 | 0.844 |
| V2k30 | 30 | 1.44e-6 | 6.92e-7 | 0.480 |

Within the V4 family, which shares one window (at most 3 days) and one spatial filter, the ratio falls from 1.016 to
0.844 as the modes rise from 0 to 10, so a temporal mode absorbs a slow body more than a fast one, and V4's background without
modes leaves an 80 au copy whole. V2k30 differs from V4 in its window (up to 5 days), its median implementation and its
missing spatial filter as well as its 30 modes, so its 0.480 does not split between modes and window. Of the stage 3
record's two mechanisms ([blind-s19-ccd-stage3-results.md](blind-s19-ccd-stage3-results.md), Crossed flux grid), these
data establish the temporal modes and leave the 5-day window median open; a V2k0 pass (V2k30's window with no modes)
separates them.

## Shape step

The width fit marks a stamp null-like above 0.69 px, a cut set on CCD 4 under V2k30. It does not transfer: the V4
backgrounds widen recovered injections to a median of 0.66 to 0.73 px and reversed maxima to 1.28 to 1.66 px, while
under V2k30 on this CCD both sit at or below the median ePSF width of 0.65 px (0.52 and 0.56 px). The width still separates the two populations, and
better under V4: the probability that a recovered injection is narrower than a reversed maximum is 0.95 (V4), 0.97
(V4k3) and 0.92 (V4k10), against 0.60 (V2k30). A cut set on V4's own populations is a candidate rule for a later
prediction record; this record admits or rejects nothing by shape. One reviewer's conjecture, that the V4 nulls widen by
stacking stationary structure along slow tracks, predicts wider nulls at larger distance; an exploratory rank
correlation of null width with trial distance gives Spearman ρ of 0.15, -0.09, -0.26 and 0.13 (V2k30, V4, V4k3,
V4k10), so the data do not show that rise.

## Peaks above a shell threshold

The prediction record's discovery standard is a forward peak above the threshold of its own shell, while `admit3`
lists the peaks above the single R. Every forward shell row above its R_s (`peaks-shells-forward.tsv.gz` against
`thresholds.tsv`), by core, with the catalogued body 470443 (2007 XV50) left out:

| Variant | Uncatalogued cores (shell, margin over R_s) |
|---|---|
| V2k30 | 0,5 (S4, 3.00), 5,7 (S2, 0.06) |
| V4 | 5,7 (S2, 1.15), 5,0 (S1, 0.15), 4,7 (S1, 0.10), 0,1 (S1, 0.09) |
| V4k3 | 5,7 (S2, 0.76), 0,5 at 285, 1504 (S2, 0.21), 1,2 (S2, 0.11), 7,3 (S2, 0.05) |
| V4k10 | 1,5 (S4, 1.18), 5,1 (S3, 0.27), 1,2 at 430, 646 (S3, 0.23) |

Each R_s is the largest of 64 reversed per-core shell maxima, so under exchangeable forward and reversed passes about
64/65 forward maxima per shell clear it by chance, about 4 per variant; the counts match that. The four variants share
the data, so a recurrence across them is correlated evidence rather than four trials. Core 5,7 is the only
uncatalogued position above its shell threshold under more than one background.

## Peaks above R

| Variant | Core | Column, row | Distance | Score | Tail expected | Width (px) | Identification |
|---|---|---|---|---|---|---|---|
| V2k30, V4, V4k3 | 7,2 | 1988, 713 | 44 to 48 au | 7.86 to 9.00 | 0.001 to 0.08 | 0.56 | 470443 (2007 XV50), 0.37 px |
| V2k30 | 0,5 | 274 and 278, 1364 | 78 and 104 au | 9.52, 8.47 | 0.0004, 0.018 | 1.19, 1.26 | marked null-like; under V2k30 only |
| V2k30, V4 | 5,7 | 1433, 1998 | 36.3 au | 8.50, 7.66 | 0.016, 0.027 | 0.21, 0.49 | candidate; nearest catalogued body 279 px on 2026-12-21, 2018 PO175 since (note below) |
| V4k10 | 1,5 | 478, 1462 | 85.6 au | 8.71 | 0.018 | 1.26 | marked null-like; under V4k10 only |

The catalogued body 470443 (2007 XV50) is the top peak of its core under every background and clears R under three;
under V4k10 it scores 7.615, below both R and its S2 threshold of 7.914 (`known-bodies-recovered.tsv`). The three stamps
at cores 0,5 and 1,5, each position under one background only, are 1.2 to 1.3 px wide, against ePSF widths of 0.70 and
0.66 px, with an ePSF reduced chi-square of 15.6 and 10.5 for core 0,5 (78 and 104 au) and 3.7 for core 1,5, which
marks extended residual structure.

Core 5,7 is the rank-1 forward peak of its core under all four backgrounds, at the same pixel and distance (8.50, 7.66,
7.25, 7.15; `peaks-forward.tsv.gz` of each variant, since V4k3 and V4k10 do not admit it). It clears its S2 threshold under V2k30 (by 0.06), V4 (1.15) and V4k3 (0.76), and stays below it under
V4k10 (by 0.77). Both orbit halves carry it (vetted under V2k30 and V4). Its ePSF fit is acceptable (reduced chi-square
1.23 and 1.41), but it is narrow. Its width over the ePSF width of the tile nearest its core centre (the search's and
the probe's convention) is 0.94 under V4; the same ratio, `sigma` over `epsf_sigma` of `V4/shape/stamps.tsv`, has a
median of 1.17 over the recovered grid7 rows (2 of 253 at or below 0.94) and 2.6 over the null rows (1 of 64). A moving point source injected with
the PRF reads wider than this stamp, so the width argues against a body as much as for one (inference from one stamp).
Its tangential speed, 3.86e-3 au/day, is 0.97 of the escape speed at 37.3 au that bounds the trial grid, the grid's
outer ring; a bound body moves that fast only near perihelion of an orbit with eccentricity of at least 0.88 (speed over
escape speed is the square root of (1 + e)/2 there). The rank-1 maxima show no strong clustering at that edge: 6 to 12
of 64 reversed and 8 to 14 of 64 forward maxima per variant lie at or beyond 0.95 of escape, against about 6 for a
uniform spread over the disk, and core row 7 holds 0 to 4 of its 8 reversed maxima there. The stage 3 candidate at
core 0,7 of CCD 4 shares the core row and an eastward velocity (0.84 of escape at 33 au).
The segment test of [blind_s19_ccd_vet.py](blind_s19_ccd_vet.py) and a second sector decide it; neither has run.

Note of 2026-12-31: core 5,7 is a body, 2018 PO175 ([identification](blind-s19-ccd3-ztf-stack-results.md#identity)). JPL
gives it an eccentricity of 0.107, a perihelion of 36.8 au and a distance of 39.41 au on 2019-12-11, where the search
put it at the 36.3 au trial. Two arguments of the paragraph above fail for it. The eccentricity of at least 0.88 holds
only at the trial distance: a trial at another distance takes up the difference in parallax in its velocity, so its
speed is not that of the body. The narrow width, 0.94 of the ePSF, was that of a real body, so such a width does not
exclude one.

## Star model

Every tile-bin of the 225 GPU star-model tiles clears the rank verdict's limit
([star-model-rank-margins.tsv](blind-s19-ccd3/star-model-rank-margins.tsv), one row per tile from the residual logs):
the minimum margin is 1.8e3 on the build-host tiles and 1.0e4 on the workstation tiles. Tile 112 was solved before the
margin log existed; re-solved, it logs 3.6e5 with no frame under the limit, and its residual agrees with the retained
tile's to one float32 unit in the last place (4.9e-4 e/s on values up to 7,205).

## Method notes

- The V4 reverse pass first stopped on a column with no finite row in `column_median_subtract`; 453611dec returns NaN
  for such a column, with a regression test (`ColumnMedianTests`), and the three V4 variants ran after it.
- The shape step opens a CUDA context per worker for the V2k and V4k backgrounds (window medians, temporal modes). With
  8 workers V2k30 and V4k3 filled the 16 GB card and passed an hour without finishing, while V4k10 finished in 975 s;
  rerun with 2 workers, V2k30 took 318 s and V4k3 2124 s, and V4 ran with 8 in 969 s. Hypothesis: each process's cached
  allocator memory decides whether the card fills. The stamps do not depend on the worker count.

## Next checks

- Core 5,7: an arc-long known-object query (JPL sb_ident over the sector, as for the CCD 4 candidate), the segment
  test on CCD 3 with off-track and fixed-pixel controls, then the orbit family and sector coverage of the 0,7
  candidate's [cross-sector record](blind-s19-candidate-cross-sector-results.md), each with its prediction written
  first.
- A shape cut calibrated on V4's own reversed maxima and grid injections, tested on another CCD.
- A V2k0 pass (V2k30's 5-day window with no temporal modes) with the shape probe, which splits V2k30's 0.480 between
  its modes and its window.
