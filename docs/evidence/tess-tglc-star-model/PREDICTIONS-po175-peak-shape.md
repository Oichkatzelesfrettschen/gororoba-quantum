# What velocity, time and shape add to the height of the sector 59 peak

A map reduces about 170 time bins to one number and compares it with a cutoff. This record asks what the discarded parts hold: how the peak fades when the motion is
changed, whether every bin carries its share, and whether the peak has the telescope's blur. It precedes every such reading. Script:
[po175_peak_shape.py](po175_peak_shape.py).

## The argument

The score of the matched filter is the sufficient statistic for the flux of a steady source of known motion in Gaussian noise. Given the score, the data of a chance maximum and of a source
follow the same law. The mean field around a chance peak is the filter's own response, so it fades with velocity, fills the time bins and has the blur
shape as a source does. If the noise were Gaussian, none of the three readings could tell the two apart at equal height, and the height would hold everything. The
readings then test artifacts and unequal motion, and only new photons separate a body from chance.

The argument fails where the noise is not Gaussian or the background filter bends a source. The run measures that.

## Test

Every crop-filter map of 59-1-4 and 59-1-3 gives its highest point. On every second map a source of 0.55 e/s is planted as well and the map read again. Points off the edge with z of
3.5 or more enter. Each chance maximum is paired with the planted source nearest in height. The statistic is the area under the curve, the chance that a planted source reads
above a chance maximum; 0.5 means no difference.

| Reading | Meaning |
|---|---|
| drift_px, drift_gain | the drift from the assumed motion, up to 4 px at either end of the sector, where the score is highest, and the z gained |
| fade | share of the height lost at 2 px of drift |
| bin_dispersion, segment_dispersion | chi-square per degree of freedom of a steady source, by bin and by six segments |
| shape_misfit, shape_width | rms misfit and width of the best Gaussian within 1.75 px |

| ID | Predicted | Against it |
|---|---|---|
| H-1 | all seven areas between 0.35 and 0.65 | any outside: that reading separates the two, and the argument fails there |
| H-2 | the peak lies inside the central 95 percent of both samples on six or seven readings | five or fewer |
| H-3 | the height itself is the one quantity on which the peak is rare among chance maxima | another reading is as rare |

## Three sectors at the place of 2018 PO175

The record of the sectors gives the body's own place z 2.66, 2.79 and 2.00 in sectors 59, 73 and 86. Their sum over the square root of three is 4.29. The same sum over every triple of source-free maps
(one map of each sector) gives its chance.

| ID | Predicted | Against it |
|---|---|---|
| J-1 | a share of 1e-5 to 1e-3 of the triples reaches 4.29 | outside |
| J-2 | the spread of the null on-track z lies between 0.9 and 1.15 in each sector | outside |

The three values were known before this record, so J-1 is the size of a known detection and no new detection.

## Commands

```sh
S=docs/evidence/tess-tglc-star-model; OUT=$S/blind-s19-ccd3/po175-peak-shape
for strip in 59-1-4 59-1-3 73-1-3; do "$PYTHON" $S/po175_peak_shape.py read --calib "$CALIB" --wide "$WIDE" --out $OUT --strip $strip; done
"$PYTHON" $S/po175_peak_shape.py judge --out $OUT
"$PYTHON" $S/po175_peak_shape.py check --out $OUT
```

## Amendment after the first run and its review

The first run gave areas of 0.26 for the bin scatter and 0.24 for the width, and called both evidence beyond the height. A reviewer showed that the first is an artifact: the scatter was divided by the square of the controls' spread, and a cut on z selects maps
whose spread is small. The readings are redone on the same maps. This is a repair and no fresh test.

- The two dispersions carry no spread of the controls. Scores have the controls' mean taken off.
- Each planted source is paired once.
- Every map is planted, half with the filter's blur (sigma 0.80 px) and half with the blur of real stars. The median core of 54 isolated stars on 59-1-4 has sigma 0.69 px, and the Gaussian core holds 79 percent of their light. (The recorded fit, star-blur.json, gives 0.71 px and 74 percent.)

| ID | Predicted | Against it |
|---|---|---|
| H-4 | both dispersions fall inside the band of no difference, at either blur | either outside |
| H-5 | the width still lies outside the band, and plants with the blur of stars are no wider than those at 0.80 px | inside the band; or wider |
| H-6 | the peak is at least as wide as 95 percent of the plants of z 4.2 to 4.8, at either blur | narrower than that |
