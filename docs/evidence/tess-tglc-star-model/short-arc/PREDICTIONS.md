# Predictions of the short-arc search

P1 to P6 are copied from a record kept outside the repository, so their times are the author's and no commit attests
them; every run they cover is exploratory. The copies leave out author labels, work-item identifiers and local paths, and
keep every rule and number. Script names are those of that record; [README.md](README.md) maps them to the filed
scripts. P7 is committed here before row 5 is searched.

## P1 written 2026-12-25T04:11:20Z, before any stack of this search ran

Input: CCD 3 star-subtracted cube (189 bins), V4 background, core (3, 3) = mosaic columns and rows 768 to 1023 (the
first of the four central cores; chosen without reading body positions), 23 windows of 3 days stepped by 1 day.

Fixed rules, set before the run (search.py, compare.py):
- rate box, ecliptic: westward longitude 20 to 65.06 arcsec/h (104 cells), latitude -20.125 to 20.125 arcsec/h
  (93 cells), step 0.4375 arcsec/h = 1.5 px over 3 days; 9672 cells.
- kernel: Gaussian sigma 0.8 px smeared along the motion of one 3 h bin, the smear vector rounded to 1 px per bin.
- score: sum(clip(z_bin, +-3) sqrt(W)) / sqrt(sum W) on bins with data, 12 bins or more, nearest-pixel shifts.
- null: within each TESS orbit of n bins, slot i takes bin (37 i) mod n. No random seed.
- threshold: the largest null score over all windows of the core.
- peaks: greedy by score; a peak removes others within 5 px or whose straight track comes within 3 px of its own
  inside the window (|tau| &lt;= 1.5 d).
- link: peaks of windows k and k+1 where each one's straight path reaches the other within 2 px; one to one.
- eligible body: census body of V &lt;= 19.5 (Horizons, seen from TESS) whose track is inside the core at the middle of
  2 or more consecutive windows. Recovered: one linked track holds 2 or more peaks within 3 px of it.
- unmatched track: no census body (any V) lies within 3 px of half or more of its peaks.

| Claim | Predicted | Counts against |
|---|---|---|
| threshold (null maximum) | 7.5 (6.5 to 10) | outside |
| eligible bodies | 25 (10 to 50) | outside |
| share of eligible bodies recovered | 0.60 (0.40 to 0.80) | under 0.50 (route) |
| share of linked tracks unmatched | 0.05 (0 to 0.10) | over 0.10 (route) |

## P2 written 2026-12-25T04:18:52Z, post hoc, after P1's peaks, tracks and census comparison were seen

Reason: the V4 background leaves bins near the sector ends and the orbit gap without data, so the fixed permutation of P1
puts empty bins into null windows (and data into null windows whose real window is empty). Exploratory variant
(NULL=valid): the same stride permutation over the bins that hold data, per orbit; empty slots stay empty.
Predicted: threshold 6.56 moves by 0.5 or less; eligible bodies recovered changes by 2 or fewer.
Counts against: a larger move. P1 stays the primary result.

P2 amendment 2026-12-25T05:26:33Z, before any P2 score: one orbit holds 74 = 2 x 37 bins with data, so the stride
there is the smallest integer of 37 or more that is coprime to the count. The first P2 run stopped on this assertion.

## P3 written 2026-12-25T07:29:30Z, before any stack on cores (0..2, 3) and (4..7, 3); core (3, 3) already seen

Input and rules as P1 (first null, threshold = each core's own null maximum, same suppression, link and match radii,
same census rule). search.py takes the core column; off-chip parts of the margin carry weight zero (cores 0 and 7).
Pooled figures: body-core pairs (a body eligible in two cores counts twice) and summed tracks; this pooled count over
eight cores tests the route. Distinct bodies are reported beside it. Per-core shares are descriptive.
Seen before the run: the retained sb_ident boxes (epoch 2019-12-11 12:00) end near the chip edges while bodies drift
about 600 px from their epoch place, so the census misses bodies at the low-x core early and the high-x cores late.

| Claim (pooled, eight cores) | Predicted | Counts against |
|---|---|---|
| threshold per core | 6.6 (6.0 to 9) | outside |
| share of eligible pairs recovered | 0.80 (0.70 to 0.90) | under 0.50 (route) |
| share of linked tracks unmatched | 0.11 (0.07 to 0.18), most of the excess at cores 0, 6, 7 | over 0.10 (route) |

## P4 written 2026-12-25T11:37:27Z, before any stack on CCD 4 (no CCD 4 score, peak or track exists)

Input: the CCD 4 work directory (star-subtracted mosaic, 190 bins, orbits of 96 and 94 bins), cores (2, 3), (3, 3), (4, 3),
(5, 3), chosen without reading body positions. Search rules, null (stride 37 in each orbit), threshold (each core's own
null maximum), suppression and link exactly as P1. search.py takes the core and the CCD; outputs carry -ccd4-cI-3.

Census (fetch4.py, before and independent of the tracks): every body of the retained CCD 3 and CCD 4 sb_ident answers
(asteroids and comets, any V) whose linear path comes within 300 px of one of the four cores during the sector, with a
Horizons track from TESS. compare4.py reads the cache only; a body without a track is named in the result.

Rules (compare4.py):
- eligible and recovered as P1 (Horizons V 19.5 or brighter, in the core at 2 consecutive window centers; one linked
  track with 2 peaks or more within 3 px).
- primary: a track is matched when one census body lies within 3 px of half or more of its peaks. The route passes with
  at least half of the eligible body-core pairs recovered and under 10 percent of the summed tracks unmatched, pooled
  over the four cores. Distinct bodies are reported beside the pairs.
- secondary, copy rule, for unmatched tracks: take the census body of V 19.5 or brighter (Horizons, median over the
  track's windows) with the smallest median peak distance; the track is a copy when that distance is 7 px or less and
  the median over peaks of |peak velocity - body velocity| is 2.05 px/d or less (4 rate steps of 0.51 px/d). Body
  velocity: position at center + 1 d less position at center - 1 d, over 2 d.
- chance control: both rules applied to every linked track with all its peaks shifted by (+40, 0), (0, +40) and
  (-40, -40) px, velocity unchanged. Reported per shift and pooled; nothing is subtracted.

Calibration on seen CCD 3 data: of the 104 post hoc near-body tracks, median velocity differences are 0.62 (median) and
1.38 px/d (95th percentile); 99 pass the copy rule. Census density on the CCD 4 strip at the epoch (positions only):
1.5e-3 per px^2 any V and 2.0e-4 at V 19.5 or brighter (sb_ident V), so a 3 px disc holds a body with probability 0.043
and a 7 px disc a bright one with 0.031, before the rate condition.

| Claim (pooled, four cores) | Predicted | Counts against |
|---|---|---|
| threshold per core | 6.9 (6.2 to 9) | outside |
| share of eligible pairs recovered | 0.80 (0.68 to 0.90) | under 0.50 (route); outside the range (prediction) |
| unmatched share, primary rule | 0.09 (0.06 to 0.13) | 0.10 or more (route); outside the range (prediction) |
| copies, share of unmatched tracks | 0.80 (0.60 to 0.93) | outside |
| the rest (unmatched, not copies), share of all tracks | 0.018 (0.00 to 0.04) | outside |
| chance rate, primary rule (mean of 3 shifts) | 0.04 (0.01 to 0.09) | outside |
| chance rate, copy rule (mean of 3 shifts) | 0.01 (0.00 to 0.03) | outside |

## P5a written 2026-12-25T13:10:58Z, before any JPL lookup of the 7 rest tracks

Input: the 7 tracks of compare-ccd4.json that are unmatched and fail the copy rule (indices 14, 16, 17, 216, 217, 379, 413
of its track list: cores 2, 2, 2, 3, 3, 5, 5). "Named": a body from a JPL identification at the track's epoch lies within
3 px in every linked window and its velocity agrees within 2.05 px/d (the copy rule's limit, the link tolerance being 2 px
over 1 day). Predicted: named 0 of 7 (range 0 to 1), unnamed 7. Counts against: 2 or more named.
Declared for track 17 (7.7 px from 55 Pandora, V 11.2): support in neighbor windows can come from Pandora itself and is not
candidate evidence; its offsets along and across the motion feed the duplicate mechanism of Part B.

## P5c written 2026-12-25T13:15:08Z, before any stack, census or comparison of row 4 (no row 4 score, peak or track exists)

Development, row 3 only (row3.py, plateau.py, sweep3.py, compare5.py 3; compare5 without the rule reproduces compare-ccd4.json:
165/226, 415 tracks, 65 unmatched, 58 copies, chance 13, 14, 14). Measured: tracks per body-core rise with brightness
(1.03 to 1.10 at V 18.5 and fainter, 1.57 to 3.25 brighter than V 18.5); top scores of bright bodies sit at the clip ceiling
(median 14.4 to 14.6); of 45 unmatched duplicates, 38 share a window with the matched track, lie 5.1 to 6.6 px from it
(quartile 1 to 90 percent), along the motion (|along| median 5.1, |across| 0.7 px), velocity difference median 1.1 px/d.
Mechanism (inference): the clip at +-3 flattens the score of a bright trailed source into a ridge longer along the motion than
across it, and greedy suppression with its 5 px radius takes the next maximum just outside that radius; the link is one to
one, so it cannot make two tracks from one peak. Refuted if a wider suppression radius left the second peaks at 5 px.

Rule (compare5.merge, track data only): of two tracks of one core with peaks in windows 2 or less apart, the one with the
lower top score (then fewer peaks) is dropped when the median position difference is R = 6 px or less and the median velocity
difference DV = 2.05 px/d or less (the 4 rate steps of P4). R sits past the duplicate distances, DV is the constant of P4.
Choice on row 3: 0.071 unmatched, 162 of 226 recovered (3 lost), 6 of 319 matched body-cores keep no matched track. R 6 with
DV 1.5 loses fewer (2 pairs, 3 body-cores) at 0.080; the margin under 0.10 decided for 2.05. Swept: R 5.5 to 15, DV 1.5 to 6.

Frozen for row 4: CCD 4 cores (2, 4), (3, 4), (4, 4), (5, 4); search.py unchanged, called through search5.py with CJ = 4
(rate box, kernel, clip, null stride 37, threshold = each core's null maximum, NMS 5 px, share 3 px, link 2 px, 12 bins);
census = the P4 rule applied to row 4 (bodies of the retained CCD 3 and CCD 4 answers within 300 px of the four cores;
missing Horizons tracks fetched into cache5/ before the stacks, census5.py); eligible, recovered, 3 px matching, copy rule
and the three 40 px shifts as P4 (compare5.py 4 6 2.05). Merged tracks leave numerator and denominator.
Route (with the rule): pass at 0.50 or more of eligible pairs recovered and under 0.10 of tracks unmatched. Expected: the
rule passes and the unruled list fails.

| Claim (row 4, pooled) | Predicted | Counts against |
|---|---|---|
| threshold per core | 6.9 (6.3 to 8) | outside |
| share of eligible pairs recovered, without rule | 0.73 (0.62 to 0.84) | outside |
| share recovered, with rule | 0.72 (0.60 to 0.83); at most 0.03 below the unruled share | under 0.50 (route); outside |
| unmatched share, without rule | 0.15 (0.10 to 0.20) | outside |
| unmatched share, with rule | 0.08 (0.05 to 0.12) | 0.10 or more (route); outside |
| copies, share of unmatched, without rule | 0.85 (0.65 to 0.95) | outside |
| rest (unmatched, not copies), share of tracks, with rule | 0.019 (0.00 to 0.045) | outside |
| chance rate primary, with rule (mean of 3 shifts) | 0.035 (0.01 to 0.09) | outside |
| chance rate copy, with rule | 0.00 (0.00 to 0.02) | outside |

## P5b written 2026-12-25T13:15:08Z, before any forced score of the 7 rest tracks (part A)

Seen before writing: each track's peaks and scores, and the map maxima over all rate cells at the path pixel in other windows
(p5_geom.py; not forced scores along the path). Path: mean peak position and time with the mean peak velocity (forced5.py).
First statistic: forced score in the window before and after the linked ones where the path is on the core and 12 bins
have data. Testable: track 14 window 3; 16 window 3; 17 windows 1, 5; 216 none (19 off core, 22 without data); 217 window 19;
379 window 16; 413 windows 18, 21. A track without a testable window counts as without support, marked untestable.
Such a window shares 16 of 24 bins with a linked one, so a score of 4 or more is expected from an artifact of score 8 too:
predicted 4 or more for every testable track, and the line does not separate bodies from artifacts.
Added statistic (classes the tracks): the flank score, one stack of the bins within 3 d before the first linked window's
start and 3 d after the last one's end, outside every linked window, positions on core or margin, 12 bins or more; maximum
over position offsets -1, 0, +1 px and velocity offsets -0.5, 0, +0.5 px/d in both coordinates, the same maximum at 48 offset
places (radii 12, 18, 24 px, 16 angles). Support: flank score 4 or more and above at least 47 of the 48 offsets.
Predicted: support for 0 of 6 catalog-less tracks other than 17 (range 0 to 1); track 17 has support (flank 6 or more) from
55 Pandora's ridge, which is not candidate evidence. Counts against: 2 or more supported tracks besides 17, or 17 without.

## P5d written 2026-12-25T13:26:15Z, before any row 4 stack; secondary to P5c and no part of its route

Exploratory on row 3 after P5c (nms3.py, maps re-suppressed and re-linked): at NMS radius 8 the second tracks beside a matched
track move from 5.24 px (median) to 8.11 px, at radius 11 none is left within 14 px; the mechanism of P5c is not refuted
(the second maxima follow the radius). Row 3 unmatched / recovered: radius 5: 0.157 / 165; 8: 0.040 / 163; 11: 0.015 / 161.
Prediction for row 4, radius 8 without the merge rule: unmatched 0.05 (0.02 to 0.09), recovered share at most 0.03 below
the radius 5 unruled share. Counts against: outside.

## P5e written 2026-12-25T14:27:48Z, post hoc for row 3 (a second reading of stars5.json), before the row 4 rest positions are read

Seen: all 12 linked peaks of the six rest tracks other than 17 lie 0 to 4 px in y from a tile bottom row of stage2/tiles.json;
their motion is nearly along the row (|vy| 2.3 px/d or less). Hypothesis: a structure along the tile seam rows of the residual
mosaic makes them. Predicted, not yet computed or read:
(a) row 4: of the rest tracks (unmatched, not copies) of compare5-row4.json without the rule, at least 3 of 7 have their median
    y within 4 px of a tile bottom row; of its matched tracks the share is under 0.15 (chance for 9 rows in 136: 0.066).
    Counts against: 1 or fewer rest tracks, or a matched share of 0.15 or more.
(b) forced scores of the six in their linked windows (forced5b.py, per offset): the offsets along the row (angles 0 and 180
    deg, radii 12, 18, 24) have a higher median than those along the column (90, 270 deg) in at least 4 of the 6.
    Counts against: 3 or fewer.
(c) the same split for the flank of track 16: at least one same-row offset scores 4 or more.
(d) saved maps: the share of pixels above the core's threshold, over all windows, is higher within 2 px of a seam row than
    elsewhere, by a factor of 1.5 or more.


## P6 written 2026-12-25T14:33:07Z, before any seam count on the slow-body peak tables

Setting: P5e found, on the 3-day stacks of CCD 4, map pixels above threshold 3.5 to 4.2 times as frequent within 2 px of a
tile seam row of the star-model residual as elsewhere. Question: does the retained slow-body search of CCD 3 (V4,
blind-s19-ccd3/V4/peaks-forward.tsv.gz and peaks-reverse.tsv.gz, the 200 highest snr peaks of each of 64 cores and pass) show
the same excess? Its threshold is the largest reversed value, so a seam excess among the highest reversed peaks would cost
depth.
Measure (CPU, retained tables and stage2/tiles.json of the CCD 3 work directory, no card): for the snr peaks, the share
within 2 px of a seam row, of a seam column, and of either, against the area share of those bands; the same for the ten
highest reversed peaks of the CCD and for each core's highest reversed peak (64 values).
Predicted: no excess. The ratio of observed to area share lies between 0.8 and 1.3 for rows, for columns and for either,
in both passes; of the ten highest reversed peaks at most two lie within 2 px of a seam. Reason: a slow track stays on a
few pixels for the whole sector, so a seam structure is either static (taken by the 3-day side medians) or enters the
pixel variance weights, while a 40 px a day track runs along a seam row and adds its row-coherent error.
Against: a ratio over 1.5 for rows or columns in the reversed pass, or three or more of the ten highest reversed peaks on
seams. Then a seam mask is tested as a post-filter on the retained tables through the known-body gate (threshold and finds
with and without it), with its own prediction.


### Outcome of P6, 2026-12-25T14:33:32Z (tiles.json holds one-based detector rows 1, 137, 274, ... and columns 45, 181, 318, ...)

- Rows: missed. Share of snr peaks within 2 px of a seam row 0.0547 reversed and 0.0531 forward against an area share of 0.0367: ratios 1.49 and 1.45 (12,800 peaks a pass; binomial error of the share 0.002). The reversed value sits at the against-line of 1.5.
- Columns: held. Ratios 0.97 reversed and 1.02 forward.
- The highest peaks: held. None of the ten highest reversed peaks lies within 2 px of a seam (nearest seam rows at 66, 63, 43, 9, 49, 61, 62, 3, 32 and 16 px); one of the ten highest forward peaks does. Among peaks of 6 or more the row ratio is 1.03 reversed (79 peaks) and 1.79 forward (76 peaks). Core maxima on a seam of either kind: 7 of 64 reversed and 9 of 64 forward against 4.6 expected.
- Reading: the slow-body search carries a seam-row excess of about one half among its 200 highest peaks a core, weaker than the factor of 3.5 to 4.2 of the 3-day stacks, and none at seam columns. The threshold (7.167, 66 px from a seam row) is not set by a seam, so a seam mask would not deepen the retained search. The excess among forward peaks of 6 or more rests on 5 peaks and decides nothing.

## P5f written 2026-12-25T14:34:36Z, before any lookup or forced score of the three row 4 rest tracks away from seam rows

Input: the rest tracks (unmatched, not copies) of compare5-row4.json without the rule whose median y is more than 4 px from
a tile bottom row (seams5.py): core (3, 4) windows 15-16 score 7.89, core (4, 4) windows 4-6 score 8.39, core (5, 4)
windows 20-21 score 7.38. Seen: their positions, scores, rates and seam distances (45, 40, 49 px); no nearest body, star or
forced score. Method: part A as run for row 3 (lookupf.py, forcedf.py, starsf.py), P5b statistic and rule unchanged
(flank 4 or more and above at least 47 of 48 offsets), rows against columns as in P5e (post hoc there, descriptive here).
Predicted: catalogued (3 px in every linked window, velocity within 2.05 px/d) 0 of 3 (range 0 to 1); passing the support
rule 0 of 3 (range 0 to 1). Counts against: 2 or more of either.

## P5g written 2026-12-25T14:51:20Z, exploratory, post hoc (a second reading of the P5f outputs), before the saved maps are read for it

Hypothesis: a residual of the T 5.87 star beside track 1003 (core (5, 4), windows 20-21) makes the track. Check (star5g.py,
maps-ccd4-c5-4.npz): in every window with data, the maximum of best[0] and its rate in a strip |dy| <= 3, |dx| <= 36 px
around the star's pixel, against the same strip moved in y by -40 and +40 px, or by +40 and +80 px when -40 leaves the core.
Rule: the strip exceeds both controls in more than half of the windows other than 20 and 21, with a median |vx| of its maxima
there of 25.5 px/d or less (the box floor is about 23.1) -> class "other artifact, bright-star residual (inference)".
Otherwise the class stays "unexplained, without support" and the flags are stated as post hoc.

## P5h written 2026-12-25T14:52:38Z, before any score of the calibration set (its size is not yet counted)

Set: matched tracks of the without-rule lists of compare5-row3.json and compare5-row4.json with every linked-window peak score
in 7 to 9.5 and median y more than 4 px from a tile bottom row; one per (core, body), the one with the most windows, then
the higher top score. Statistic, path, neighborhood, 48 offsets and pass line (flank 4 or more and above at least 47) as in
P5b (forced5h.py, the code of forced5.py); null paths: the same tracks moved by (+40, 0), (0, +40), (-40, -40) px, velocity
unchanged. Untestable paths (no flank score) count as not passing, and the share among testable ones is reported too.
Control of the code: the flank scores of the ten rest tracks must reproduce forced5.json and forcedf.json.
Predicted: known tracks passing 0.75 (0.55 to 0.90), two-window tracks 0.70 (0.50 to 0.90), 3 or more 0.85 (0.65 to 1.0);
null paths passing 0.04 (0.00 to 0.10). Counts against: outside a range. Reading of P5f at pass share p, if the three were
true bodies like the set and independent: P(all three fail) = (1 - p)^3, predicted 0.016 (0.001 to 0.09).


### Correction to the outcome of P6, 2026-12-25T15:08:20Z (second review; the first outcome stays as written above)

The lines "on a seam of either kind" and the listed distances used seam rows moved by 1 and seam columns moved by 45; tiles.json already holds detector rows and columns (1, 137, ... and 45, 181, ...), the convention of the peak tables. Recomputed without the moves:
- Ratios unchanged: rows 1.49 reversed and 1.45 forward, columns 0.97 and 1.02.
- Ten highest peaks within 2 px of a seam row or column: 0 reversed, 0 forward (the first outcome said 1 forward). Reversed distances to the nearest seam row 67, 64, 42, 8, 48, 62, 61, 4, 31, 15 px and to the nearest seam column 15, 59, 48, 7, 35, 68, 5, 85, 44, 7 px. The threshold peak (7.167, core 0,4) lies 67 px from a seam row and 15 px from a seam column.
- Core maxima on a seam of either kind: 2 of 64 reversed and 5 of 64 forward against 4.7 expected by area (the first outcome said 7 and 9).
The reading stands: a row excess of one half among the 200 highest peaks a core, none at the top of either pass.

## P7 written 2026-12-25T16:47:53Z, before any stack, census or comparison of CCD 4 row 5 (no row 5 score, peak or track exists); to be committed with the filed scripts before the run

Scope: the confirmatory pass the row asks for. P5c was a stamped scratch record, so row 4 counts as exploratory; P7 is committed in the repository before row 5 is searched, and its commit is the stamp.
Frozen: CCD 4 cores (2, 5), (3, 5), (4, 5), (5, 5), chosen without reading body positions; the search of P5c unchanged (rate box, kernel, clip, null stride 37, threshold = each core's null maximum, suppression 5 px, share 3 px, link 2 px, 12 bins); census by the P4 rule applied to row 5; eligible, recovered, 3 px matching, copy rule and the three 40 px shifts as P4; the duplicate rule of P5c at R 6 px and DV 2.05 px/d. Route (with the rule): pass at 0.50 or more of eligible pairs recovered and under 0.10 of tracks unmatched, pooled over the four cores.

| Claim (row 5, pooled) | Predicted | Counts against |
|---|---|---|
| threshold per core | 6.8 (6.3 to 8) | outside |
| share of eligible pairs recovered, with rule | 0.72 (0.60 to 0.83) | under 0.50 (route); outside |
| share recovered, without rule | at most 0.03 above the ruled share | more |
| unmatched share, with rule | 0.06 (0.03 to 0.10) | 0.10 or more (route); outside |
| unmatched share, without rule | 0.13 (0.08 to 0.20) | outside |
| rest (unmatched, not copies), share of tracks, with rule | 0.02 (0.00 to 0.045) | outside |
| rest tracks within 4 px of a tile seam row | half or more when 4 or more rest tracks exist (chance share 0.07) | under a quarter |
| chance rate primary, with rule (mean of 3 shifts) | 0.035 (0.01 to 0.09) | outside |
| route | passes with the rule | fails |

Secondary, seam rule: a track is dropped when its median row lies within 4 px of a tile seam row and its speed across rows is 1.8 px/d or less. Its cost in recovered bodies is unmeasured (catalogued asteroids here may move along rows), so the rule is first scored on rows 3 and 4, which are already read; the predicted row 5 numbers (rest tracks removed, recovered share lost) are added under this entry from those two rows and committed before row 5 runs. The seam rule changes no line of the table above.
If the route fails on row 5 the duplicate rule is not confirmed and the row 4 pass stands as exploratory only.

### Seam rule: definition and row 5 numbers, written before row 5 is searched

Definition, as scored: the rule acts on the tracks the duplicate rule keeps. A track is dropped when the median y of its
peaks lies within 4 px of a tile seam row (the tile bottom rows of stage2/tiles.json less the first detector row) and the
absolute value of the median vy of its peaks is 1.8 px/d or less. Recovered pairs are counted again without the dropped
tracks ([compare.py](compare.py), "seam"; the rule is [rules.py](rules.py) on_seam).

Scored on rows 3 and 4 ([compare-row3.json](compare-row3.json), [compare-row4.json](compare-row4.json)). Row 3 is
in-sample: the seam pattern was found on its rest tracks.

| With the duplicate rule, without to with the seam rule | Row 3 | Row 4 |
|---|---|---|
| rest tracks | 6 to 1 | 7 to 5 |
| all tracks | 352 to 344 | 344 to 338 |
| matched body-cores | 313 to 310 | 311 to 307 |
| eligible pairs recovered, of the eligible | 162 to 161 of 226 | 118 to 118 of 163 |
| unmatched share | 0.071 to 0.058 | 0.052 to 0.047 |

| Claim (row 5, pooled, seam rule after the duplicate rule) | Predicted | Counts against |
|---|---|---|
| rest tracks removed | 2 (1 to 5) | 0 when 4 or more rest tracks exist, or more than 5 |
| share of eligible pairs lost against the duplicate rule alone | 0.003 (0.000 to 0.012) | more than 0.012 |
| matched body-cores lost | 3 (0 to 8) | more than 8 |

## Outcome of P7

Row 5 ran after the push of commit a13e397715c501e721649578dfd9567fc1b33b78 (2026-12-25T19:38:49Z), which holds P7;
its census log opens at 19:39:01Z and its first stack record is written at 19:52:58Z ([compare-row5.json](compare-row5.json), [seams-row5.json](seams-row5.json),
search-ccd4-c2-5.json to search-ccd4-c5-5.json): the census holds 3086 candidates, each with a Horizons track, and 149
eligible body-core pairs.

| Claim (row 5, pooled) | Predicted | Measured | Outcome |
|---|---|---|---|
| threshold per core | 6.8 (6.3 to 8) | 6.92 to 7.26 | held |
| share of eligible pairs recovered, with rule | 0.72 (0.60 to 0.83) | 117 of 149 = 0.785 | held |
| share recovered, without rule | at most 0.03 above the ruled share | 120 of 149 = 0.805, 0.020 above | held |
| unmatched share, with rule | 0.06 (0.03 to 0.10) | 13 of 316 = 0.041 | held |
| unmatched share, without rule | 0.13 (0.08 to 0.20) | 42 of 361 = 0.116 | held |
| rest, share of tracks, with rule | 0.02 (0.00 to 0.045) | 1 of 316 = 0.003 | held |
| rest tracks within 4 px of a tile seam row | half or more when 4 or more rest tracks exist | 0 of 1 | not testable: 1 rest track |
| chance rate primary, with rule | 0.035 (0.01 to 0.09) | 12, 9, 6 of 316, mean 0.028 | held |
| route | passes with the rule | 0.785 recovered, 0.041 unmatched | held: passes |

| Claim (row 5, seam rule after the duplicate rule) | Predicted | Measured | Outcome |
|---|---|---|---|
| rest tracks removed | 2 (1 to 5) | 0 of 1 | missed the range; the against condition (4 or more rest tracks) is not met |
| share of eligible pairs lost | 0.003 (0.000 to 0.012) | 4 of 149 = 0.027 | missed; counts against |
| matched body-cores lost | 3 (0 to 8) | 4 (283 to 279) | held |

The duplicate rule is confirmed on row 5 by the lines of P7. The seam rule removes no rest track there and loses 4
recovered pairs, more than twice the share predicted from rows 3 and 4; it is not adopted on this evidence.

Note of 2026-12-25T20:47Z, post hoc, after the hosted review: the eligibility rule of P7 counts a window by its number
of time slots (12 or more). Windows 0, 10, 12 and 22 hold no stack in any retained search record (their largest score
is the empty-map value) although they have 24, 16, 13 and 25 slots, so a body seen only next to one of them is eligible
and cannot be recovered. The outcome lines above keep the rule as committed. Requiring two consecutive windows with a
stack leaves 141 of the 149 eligible pairs of row 5; none of the other 8 is recovered, and with the duplicate rule the
recovered share is 117 of 141 = 0.830 (rows 3 and 4: 162 of 203 = 0.798 and 118 of 152 = 0.776). The records carry
both counts (eligible, supported).
