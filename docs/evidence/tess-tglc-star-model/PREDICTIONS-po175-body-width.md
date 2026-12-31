# The blur width of real slow bodies in sector 86

[po175-height-width-results.md](po175-height-width-results.md) finds that a score of peak height and blur width passes fewer empty maps than the map rule, 134 against 224 of 5,208, for planted stars.
The gain needs real bodies to be as narrow as those stars. This record measures the width of five known bodies and fixes, before any pixel near them is read, what would count against the score.
Script: [po175_body_width.py](po175_body_width.py).

**What to expect.** The five bodies are faint, and one stack of them fixes the width to about 0.15 px either way. The score loses its gain at 0.085 px of added width. If real bodies look like planted stars, the likely answer is therefore **undecided**. The read can show a large excess; it can hardly show a small one.

## The question in numbers

- Were every planted star wider by a fixed amount at the height it has, the joint score would pass as many of the 5,208 maps as the map rule at 0.085 px (`break_even`, in steps of 0.005 px).
- A real blur shows only in part. In the rehearsal 0.5 px of further blur, added to the star in quadrature, raises the median excess of the stack from -0.020 to 0.075 px, by 0.095. A real body has to be blurred by nearly half a pixel more than a star to undo the gain.
- Known causes are smaller. An exploratory reading without a retained record has the centers of 55 isolated stars of the old band move together by 0.08 px in columns and 0.20 px in rows over the sector, and the JPL path of 2018 PO175 lies within 0.18 px of the retained track.
- The motion within a 3-hour bin is a cause that the earlier planted stars left out. It is 0.4 to 1.1 px for these bodies, and the planted stars here have it. A reviewer puts its part of the width at 0.01 px for the slow bodies and 0.03 px for the fastest, without noise. An excess of zero here thus lies up to 0.03 px above the stars of the earlier test, and for motion like that of 2018 PO175 about 0.01 px.
- **The stars themselves differ over the detector.** One Gaussian fitted to each of 769 isolated stars has a median core of 0.59 px where rows are high and columns low, and 0.80 px at high columns ([stars.json](blind-s19-ccd3/po175-body-width/stars.json)). The earlier test planted 0.71 px everywhere. Here each body has the star measured within 400 px of its path, with the pixels of the bodies blanked. The rows and columns of these stars were read before.

## The bodies

The five brightest known bodies on the new rows. The light is that of the JPL magnitude, on the scale of [4,157 asteroids](asteroid-calibration/RESULT.md). The heights are those of 36 planted stars of that light on the same path, moved to the old band.

| Body | V | Light, e/s | Motion, px per bin | Star near it: core, px (stars) | Height, median (16 to 84 percent) | Width, median px |
|---|---:|---:|---:|---|---|---:|
| 2011 UD63 | 20.5 | 1.42 | 1.1 | 0.73 (74) | 6.4 (5.2 to 8.0) | 1.03 |
| 2023 XA13 | 21.2 | 0.77 | 1.1 | 0.62 (16) | 3.8 (3.0 to 4.9) | 0.93 |
| 2007 XV50 | 21.4 | 0.63 | 0.4 | 0.79 (70) | 2.6 (1.7 to 3.8) | 0.92 |
| 2007 RH283 | 21.9 | 0.40 | 0.9 | 0.78 (90) | 2.2 (1.3 to 3.3) | 1.06 |
| 1994 TB | 22.0 | 0.37 | 0.6 | 0.70 (133) | 2.3 (1.6 to 3.3) | 0.97 |

- Bare sky reaches about 1.5 within 1 px of a given place (exploratory, no retained record), so only 2011 UD63 should stand out alone.
- The score 27.6 to 7.2 that the list of bodies gives them is that of another search and no height of these maps.
- 2004 UE10 (V 23.3, 0.11 e/s) enters the box of 2007 XV50. It stays at least 68 px from it at equal times. No other known body enters a box.

## The measurement

- **Path.** Each body is followed on its own JPL path seen from TESS, over every bin that holds weight, in a box around the whole path. The controls are the 64 offsets of the map rule.
- **Stack.** The filter's numerators are added with the expected light as weight, the weights with its square. The stack is read as one source: the highest point within 1 px of the JPL place on either axis, over the mean and spread of the 64 stacked controls. A highest point on the border of that square is the slope of something beside it and gives no reading.
- **Width.** The sigma of the best round Gaussian within 1.75 px of that point, as in the joint score, in steps of 0.01 px.
- **Planted stars.** Each body has 36 places in its own band, the nearest on a lattice of 150 by 40 px whose boxes no known body enters. A star of the body's light is planted on the moved path, at 0.5, 0.7, 1.0, 1.4 and 2.0 times that light, and spread over six times of the frames of each bin. Stacks of them are formed as the stack of bodies is, 360 for each light.
- **Excess.** The width of the stack less the median width of the quarter of the 1,800 planted stacks nearest to it in height. Its 95 percent interval takes the 2.5 and 97.5 percent points of those widths. The stacks share their 36 places, and boxes of neighboring places overlap, so the interval is approximate.

| Verdict | When |
|---|---|
| no reading | the stack is lower than 4.0, or its highest point lies on the border, or its width at an end of its range |
| reverses | the whole interval lies above 0.085 px: with sources this wide the joint score passes more empty maps than the map rule |
| stands | the whole interval lies below 0.085 px |
| undecided | otherwise |

The false passes of the joint score at the excess and at both its ends are stated beside the 224 of the map rule. They assume that a width added to the stack is added to a fainter source as well. In the first rehearsal further blur widened the fainter stars less, so this errs against the joint score.

## Opened before this record

The old band, rows 1470 to 1717, the stars of all three bands, and tables already published ([rehearsal.json](blind-s19-ccd3/po175-body-width/rehearsal.json)).

| 36 stacks of planted stars, each judged by the others | As planted | 0.5 px more blur |
|---|---:|---:|
| height, median (95 percent) | 7.8 (5.7 to 10.9) | 6.5 (4.6 to 9.1) |
| excess, median (95 percent), px | -0.020 (-0.135 to 0.099) | 0.075 (-0.075 to 0.231) |
| half the interval, median, px | 0.146 | 0.171 |
| verdicts: stands, undecided, reverses | 9, 27, 0 | 0, 34, 2 |

- The interval holds zero in 35 of the 36 stacks as planted. For a body alone it does so in 26 to 32 of 36, so those intervals are too narrow and stay descriptive.
- A first rehearsal planted the 0.71 px star for every body, at 24 places and three lights. It gave the same picture (excess -0.13 to 0.14, 7 of 24 "stands"). Its review led to the local stars, the border rule and the wider range of light.
- **2018 PO175 is a weaker standard than it seemed.** Its height of 3.49 and width of 1.05 px in sector 86 belong to a point 1.5 px off its path, on the 111 bins that the retained box holds; the gate repeats that height. On its whole path the highest point within 1 px reaches 2.3, lies on the border and is no reading. Its width says little about real bodies, and it is left out of the test.

## Predictions

| ID | Quantity | Predicted | Against it |
|---|---|---|---|
| B-1 | height of the stack | 4.8 to 13.6 | outside: the light or the paths are wrong; below 4.0 also no reading |
| B-2 | excess of the stack, px | -0.15 to 0.13 | outside; above: real bodies are wider than stars |
| B-3 | verdict | undecided, 3 in 4; stands, 1 in 4 | reverses, or no reading |
| B-4 | height of 2011 UD63 alone | 4.0 to 11.3 | outside |
| B-5 | excess of 2011 UD63 alone, px | -0.25 to 0.19 | outside |

B-2 rests on the known causes above, which add less than 0.02 px. The ranges of B-1 and B-4 are the middle 95 percent of the planted stars, widened for an error of 0.2 magnitudes in V. The bands of B-2 and B-5 hold about 95 percent, so each fails about once in 20 without any excess. The readings of the four other bodies alone are descriptive.

## What the read can and cannot settle

- An excess of 0.23 px or more gives "reverses" in about half of such reads. "Stands" needs the stack to read at least 0.06 px narrower than the planted stars.
- 2011 UD63 holds 61 percent of the summed squares of the light, which set the share of a body in the stack. The answer is mostly that of one body.
- These bodies move up to 2.4 times as fast as 2018 PO175. Planted stars with the same motion take that out of the excess.
- After "undecided", more or brighter bodies are needed. Rows 1 to 859 of sector 59 camera 1 CCD 4 are unread and hold fourteen more, 2003 VS2 at V 19.7 the brightest (a JPL query without a retained record here). They would take a prediction of their own.

## The one read

- The places near the five bodies have been left out of every earlier read of these rows. The places of the planted stars were read before and serve only as background here.
- `read` checks the header facts of the strip, marks the band as opened, then reads it, and writes its table once. A run that ends between the mark and the table has shown nothing; its mark is moved to the trash by hand, and the results page says so.
- The bodies, light, paths, kinds of planted stars, limits and verdicts are constants of the script. The judgment takes no choice.

## Commands

`OLD`, `LOW` and `HIGH` are the strips of [PREDICTIONS-po175-height-width.md](PREDICTIONS-po175-height-width.md); `CALIB` holds wider86-bins.npz.

```sh
S=docs/evidence/tess-tglc-star-model
"$PYTHON" $S/po175_body_width.py stars --strip "$OLD" --low "$LOW" --high "$HIGH"
"$PYTHON" $S/po175_body_width.py rehearse --strip "$OLD" --calib "$CALIB"
"$PYTHON" $S/po175_body_width.py read --strip "$LOW" --band low
"$PYTHON" $S/po175_body_width.py read --strip "$HIGH" --band high
"$PYTHON" $S/po175_body_width.py judge
"$PYTHON" $S/po175_body_width.py check
```
