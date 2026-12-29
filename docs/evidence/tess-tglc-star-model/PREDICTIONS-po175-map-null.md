# The false-pass rate of the PO175 map rule and the origin of the sector 59 peak

This record precedes the readings it names.  The images are opened data, so it registers an analysis of opened data.
The script is [po175_map_null.py](po175_map_null.py).  The rule under test and the peak are those of
[po175-sector-joint-results.md](po175-sector-joint-results.md).

## Opened before this record

- The published sector 59 map: z 4.48 at grid point (1.0, 4.0) px, position (1.10, 3.98), 0 of 64 displaced maps at or
  above it.  It lies 87 arcsec from the fitted orbit.
- The published exploratory reading of that peak: raw halves 2.18 and 2.26, the five largest bins hold 23 percent of
  the numerator, the reversed track reads -0.17 against 3.12 forward, 5 columns of the row cut reach half of the peak,
  and the row also reads 2.69 elsewhere.
- The published displaced maps: maxima of 1.64 to 3.93 (sector 59) and 2.15 to 4.54 (sector 73); 30 and 26 of 64 peak
  beyond the edge limit; 2 and 3 pass both rules when each is ranked against the other 63.  These maps overlap.
- For this record: strip shapes, bin times, WCS, track pixel geometry and finite-pixel masks.
- Code development used synthetic cubes alone.  The dry run of the commands used synthetic strips with the shapes,
  times, WCS and live bins of 59-1-4, 59-1-3 and 73-1-3; no real flux value entered them.  73-1-4 has the shape of
  73-1-3 and was not dry run.  The two strips of each sector share their live bins (201 and 156).
- No map, score or statistic at any other track of a real strip has been read, and no new value at the peak.

## Part 1: how often the rule passes a map without a source

Spacing.  A map samples filtered pixels within 5 px of the track.  Each filtered pixel reads raw pixels within the
kernel half-width of 5 px.  Two maps read no common raw pixel in a bin when their centers differ by 21 px on x or on y.
The lattice pitch is 24 px, the next multiple of the 8 px step of the control offsets.  The 30 temporal modes, the
variance floor and the per-frame scale of the filter are frame-wide, so no spacing removes every dependence.

Exclusion.  A center is dropped when the raw pixels of any of its 65 maps, over all bins, meet those of the target
map.  The test uses boxes around the whole track, so static sky under the target leaves too.

| Strip | Role | Centers inside the margin | Kept | Maps computed | Bootstrap blocks | Disjoint control sets |
|---|---|---:|---:|---:|---:|---:|
| 59-1-4 | sector 59, target CCD | 468 | 432 | 5436 | 17 | 19 |
| 59-1-3 | sector 59, neighbor CCD | 264 | 264 | 3312 | 10 | 5 |
| 73-1-3 | sector 73, target CCD | 1014 | 949 | 10503 | 16 | 39 |
| 73-1-4 | sector 73, neighbor CCD | 1014 | 1014 | 10800 | 16 | 27 |

The neighbor CCD reads the same track shape moved to its own frame.  Sector 86 is not run: wider86-bins.npz holds a
cut of bins around the registered track and its controls, not a strip.

Filters.

- Strip: the steps of po175_sector.fields on a whole strip, once.
- Crop: the registered crop and filter of each center, which is the statistic the published verdict used.  Sector 59
  runs every kept center of 59-1-4 whose crop stays on the strip (430).  Sector 73 runs every fourth lattice column of
  73-1-3 (194), for the comparison of the two filters.

Rules at a center.

- Primary: the registered rule replayed whole.  The center's 64 offsets give mean, sd and the rank.  It passes if the
  peak lies within 4 px on both axes and at most 3 of the 64 control maxima reach it.
- Secondary: the z of the center's map is ranked against the 64 published maxima of the sector, with the same edge and
  count limits.
- Look-elsewhere share: the share of maps with a non-edge peak of z at least 4.48.

Expected rate.  If a map and its 64 controls are exchangeable, the map is among the 4 largest of 65 with probability
4/65 = 0.0615.  With the edge rule independent of the height, the pass rate is 4/65 times the share of maxima off the
edge.  The published maps put that share at 0.53 and 0.59, so the expected rate is 0.033 to 0.036.  Three effects move
it.  A maximum inside the edge limit is 0.65 of the grid points, and a high maximum is more often a true local maximum
than a border value, which raises the rate toward 0.040.  A control map 8 px away on both axes holds a corner peak of
the center's map, which counts as reaching it and lowers the rate.  The controls surround the center, so their
correlation with it differs from that among themselves.

Intervals.  Neighbor maps share static sky and controls.  A block bootstrap draws slabs of 120 px in x (more than the
96 px track plus 21 px).  The effective number of maps is p (1 - p) over the bootstrap variance, and the Wilson
interval is taken at that number.  The count over the thinned lattice with disjoint control sets is reported beside it.
The bootstrap seed is one value of an ANU draw, passed to rate.

Predictions.  Each band holds the binomial 2.5 to 97.5 percent range of the expected rate at the effective number of
maps that the synthetic dry run gives (about 260 for 59-1-4, more for 73-1-3, about 116 for the thinned sector 73
crop), widened where that range is narrower than the doubt about the expected rate.

| ID | Quantity | Predicted | Against it |
|---|---|---|---|
| N-1 | Primary pass rate, strip filter, 59-1-4 | 0.015 to 0.07 | outside; above 0.07 the registered rule passes more often than its 4/65 rank part allows |
| N-2 | Primary pass rate, strip filter, 73-1-3 | 0.02 to 0.07 | outside |
| N-3 | Primary pass rate, neighbor CCD against target CCD of a sector | the two 95 percent bootstrap intervals overlap | they do not |
| N-4 | Primary pass rate, crop filter, 59-1-4 | 0.015 to 0.07 | outside |
| N-5 | Primary pass rate, crop filter, 73-1-3, 194 maps | 0.005 to 0.09 | outside |
| N-6 | Share of maxima off the edge, every strip | 0.50 to 0.70 | outside |
| N-7 | Secondary pass rate, both sectors | 0.01 to 0.12 | outside; the 64 published maxima are one correlated set, so this band is wide |
| N-8 | Look-elsewhere share at z 4.48, sector 59 | 0.002 to 0.04 | 0.05 or more: the peak is ordinary; 0 maps of the pooled strips: the peak lies beyond this null |
| N-9 | Same centers, crop against strip: median absolute difference of z | 0.1 to 0.8 | above 0.8: the two filters give different statistics |

If N-9 fails, or the crop rate lies outside the bootstrap interval of the strip rate, the crop rate is the rate of the
registered rule.

## Part 2: what makes the sector 59 peak

The peak is read at its published grid point on the crop filter, which reproduces z 4.483 or the command stops.  The
strip filter reads the same point as a second reading.  The strip value of z is predicted between 3.0 and 5.5.

Readings, the same at every null map's own peak.  All use the bins of the inner map.

| Flag | Reading | Fires |
|---|---|---|
| star | correlation of u / sqrt(w) with the time-median flux at the pixel under the track | above the 97.5th percentile |
| gradient | the same with the gradient of that image | above the 97.5th percentile |
| light, light_residual | absolute correlation with the frame median of the crop, and with what the background step leaves of it | above the 97.5th percentile |
| gap | share of the numerator in bins within 1 d of the ends of each orbit segment | above the 97.5th percentile |
| segment | smallest score with one of 6 bin blocks left out, over the full score | below the 2.5th percentile |
| static | score of the reversed track over the forward score, on bins where the two lie 11 px apart | above the 97.5th percentile |
| row_ridge, column_ridge | length in px that stays at half the peak along x or y | above the 97.5th percentile and above 6 px |
| shoulder | on a map of 15 px each way, a point outside the registered map within 2 px stands above the peak | it does |

Percentiles come from the non-edge peaks of the null maps of the same filter.  Nine percentile flags at 2.5 percent
each fire on a noise peak with a chance of up to 0.22.  The shoulder rule is absolute.  Its share among the null
non-edge peaks, over those on the edge limit when the read point is on it and there are 40 of them, is its false-flag
rate.  A shoulder rate above 0.025 leaves outside structure undecided when the flag fires.

Planted controls.  The control center is the crop null map whose non-edge z is the median.  Each cube holds one planted
cause around the published offset from that center and is read at that offset.

| Plant | What it holds | Flag it must fire |
|---|---|---|
| moving | the filter's Gaussian source, 1.36 e/s, on the track | no flag |
| outside | the source at 3 times the flux, 2.5 px farther in y | shoulder |
| star | three bright static stars on the track, each flaring as the track passes | star |
| jitter | the same stars 1.5 px to the side | gradient |
| light | frame-wide level bumps with flux on the track in the same bins | light |
| gap | flux in the bins beside the segment ends | gap |
| segment | flux in one of the 6 blocks | segment |
| static | flickering pixels along the track path | static |
| tall | the source repeated over 11 rows | column_ridge |

A plant is caught when its flag fires on the planted cube and not on the unplanted cube at the same point.  A flag
whose plant is not caught is blind.  light_residual follows light, and row_ridge follows static.  A cause with only
blind or unread flags is undecided, not rejected.

A plant can fire flags beside its own.  On synthetic cubes the flaring stars also fire segment, gap and shoulder, and
the light plant fires segment.  An assigned cause is therefore ambiguous with every plant that fires its flag, and
peak.json holds the flags of each plant.

Assignment.

| Cause | Assigned | Rejected |
|---|---|---|
| star residual | star or gradient fires | neither fires and a plant was caught |
| scattered light | light or light_residual fires | neither fires and the plant was caught |
| gap bins | gap fires | it does not fire and the plant was caught |
| one segment | segment fires | it does not fire and the plant was caught |
| static structure | static, row_ridge or column_ridge fires | none fires and a plant was caught |
| outside structure | shoulder fires | it does not fire and the plant was caught |
| noise extreme | every cause above is rejected and the chance of one maximum as high in three sectors, 1 - (1 - p)^3, is 0.05 or more | that chance stays below 0.05 at the upper end of the Wilson interval of p |
| moving object | noise is rejected, no cause above is assigned, the segment ratio is at or above the null median and the reversed ratio at or below it | segment, static structure or outside structure is assigned |

p is the share of null maps with a non-edge peak of z at least that of the reading, over the maps of the filter read
(for both filters, the strips of sector 59 that have rows).  Its Wilson interval is taken at the number of maps times
the effective share of the primary pass rate, a count with enough hits to measure the clustering.  The bound over all
maps is recorded beside it.  A rejection of noise needs about 220 independent maps without a peak as high.  A moving
object at this place is not the body of the orbit fit.

Predicted outcome.

- C-1. No flag of the crop reading fires: star, gradient, light, gap, segment, static, both ridges and shoulder.  The
  published halves, top-five share, reversed score and row cut point this way, so this is a weak prediction for
  segment, static and row_ridge.  Any flag that fires refutes it.
- C-2. The cause is a noise extreme: p is 0.017 or more, so that noise is assigned.  A p below 0.017 leaves noise
  unassigned; a p whose upper end stays below 0.017 refutes it.
- C-3. Every planted control is caught, and the moving plant raises no flag that the unplanted cube lacks.  Each
  miss blinds that flag.
- Rival expectation, stated to be checked: a static star under the track makes the peak (star or gradient fires).  The
  swing of the row cut from -2.3 to 4.5 makes a noisy star field plausible.

## Map scoring

map_values gives the raw scores of po175_sector.map_scores bit for bit (tested).  It forms the rounded pixels once per
axis and replaces the two three-array gathers by one integer take of complex64.  On a synthetic filtered strip of the
59-1-4 shape, 32 centers, five alternating runs each, the median per map is 27.1 ms for map_scores and 7.7 ms for
map_values (load average 65 on 12 threads).

## Cost

Measured on synthetic strips with two workers, on a shared host with a load average of 13 to 65.

| Step | Unit | Measured |
|---|---|---|
| filter | strip 59-1-3 | 345 s, 4.1 GB peak |
| filter | strip 59-1-4 | 573 s, 7.0 GB peak |
| filter | strip 73-1-3 | 601 s, 8.7 GB peak |
| null | 59-1-3, 59-1-4, 73-1-3 | 59 s, 76 s, 172 s; 1.3 GB peak |
| crop | 53 centers of 59-1-4 | 346 to 366 s |
| crop | 25 centers of 73-1-3 | 154 s |
| peak | the whole command | 112 to 142 s, 1.1 GB peak |
| rate, check | the whole command | under 1 s |

Expected from these: the 430 sector 59 crop centers take about 47 minutes in three shards, and the 194 sector 73
centers about 20 minutes in two.  No single run passes 25 minutes.  The filter of 73-1-4 is expected near that of
73-1-3 (inference).

## Commands

`CALIB` and `WIDE` hold the inputs of po175_sector.py.  `WORK` is a scratch directory for about 4 GB of filtered strips.
`OUT` is blind-s19-ccd3/po175-map-null beside this file.  `REF` is qrng:<draw>#<index> of a new ANU value with its row
in the seed ledger.

```sh
S=docs/evidence/tess-tglc-star-model
for strip in 59-1-4 59-1-3 73-1-3 73-1-4; do
  "$PYTHON" $S/po175_map_null.py filter --wide "$WIDE" --work "$WORK" --strip $strip
  "$PYTHON" $S/po175_map_null.py null --calib "$CALIB" --wide "$WIDE" --work "$WORK" --out "$OUT" --strip $strip
done
for shard in 0/3 1/3 2/3; do
  "$PYTHON" $S/po175_map_null.py crop --calib "$CALIB" --wide "$WIDE" --out "$OUT" --sector 59 --shard $shard
done
for shard in 0/2 1/2; do
  "$PYTHON" $S/po175_map_null.py crop --calib "$CALIB" --wide "$WIDE" --out "$OUT" --sector 73 --stride 4 1 --shard $shard
done
"$PYTHON" $S/po175_map_null.py rate --out "$OUT" --seed "$REF"
"$PYTHON" $S/po175_map_null.py peak --calib "$CALIB" --wide "$WIDE" --work "$WORK" --out "$OUT"
"$PYTHON" $S/po175_map_null.py check --out "$OUT"
```

## Addendum: the drop between two filters

Written after the runs above and before any reading it names. What is known: the peak reads z 4.483 with the registered crop
filter and 2.599 at the same point with the whole-strip filter, a drop of 1.88. That is outside the 3.0 to 5.5 predicted for the
strip value. Of the planted controls four are missed, so the star causes stay undecided, and 2 of 430 source-free maps reach 4.48.

Mechanism. The two filters estimate their background from different pixels, so their noise differs in part. A maximum picked for
its height under one filter is high partly by that filter's own noise, and falls under the other. A source adds the same flux to both.

[po175_filter_drop.py](po175_filter_drop.py) measures both arms on strip 59-1-4. Noise: every source-free crop map with a non-edge
maximum of z 3.5 or more (40 maps, counted before this text). Source: the 19 centers that share no control map, each with one source of 0.68 e/s
at one of two offsets, 38 maps, kept where the non-edge maximum reaches 3.5. The largest value is read under the crop filter and then
at the same point under the strip filter, as the peak was.

Rule. The peak is noise-like if its drop lies past the 97.5th percentile of the source arm and not past that of the noise arm; source-like if
the reverse; undecided otherwise, or with fewer than 20 maps in an arm.

| Item | Prediction | Against it |
| --- | --- | --- |
| D-1 | median drop of the source arm within 0.5 of 0 | outside |
| D-2 | median drop of the noise arm 0.7 to 2.0 | outside |
| D-3 | the peak is noise-like | any other verdict |

A noise-like verdict says that the peak falls as chance maxima of these maps do. It does not name what made the excess under the crop
filter, and a source much fainter than 0.68 e/s lifted by noise would fall in the same way.
