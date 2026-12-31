# Predictions: the after-gap pattern of sector 59 on the same pixels in sector 67

Written before [the script](after_gap_second_sector.py) reads any tile of either sector. The first study
([result](after-gap-frame-halves-results.md)) found that the scatter of the offset tracks after the orbit gap of sector 59 is image
structure that grows with the background, and left three causes: a response error of the pixels, a star model residual that grows with the
level, and a background shape up to about 12 pixels wide.

## Material

Camera 1, CCD 4, the squares of 140 pixels at (943, 1362), "read", and (1103, 1342), "far", in sectors 59 and 67. The pointing of sector 67
puts other stars on the pixels.

Sector 67 was chosen from the background alone (exploratory, before this page): the median of 8 rows of each square in one frame every 0.4
days of the sectors 27 to 99. Sector 67 reads 1,830 and 2,326 e/s above its quiet level in the first sampled frame after the pause and
returns to it within 1.6 days, on a quiet level of 206 e/s. Sector 59 reads about 900 above 213. Sector 66 is brighter for longer on a
quiet level of 501 e/s and is the spare: it is read only if sector 67 has no power or too few bins.

## Statistic

Per split and half of the cadences, as in the first study, each pixel's residual after the star model is fitted as a + b B over the bins 0
to 9 and 20 to 49 after the gap, B the median raw flux of the square. The map of b goes through the zero-sum filter that gives the amplitude
of a source at equal pixel weights. Places whose 11 x 11 patch holds a masked pixel, or that lie within 8 columns of a listed strap
column, leave. The statistic is the rank correlation of the maps of the two sectors at the same detector pixels.

- **Null:** the same correlation at all shifts of 11 to 20 pixels in either direction. Its root mean square is sigma.
- **Shared fraction:** the correlation at zero shift over the ceiling that the halves of each sector give.
- **Verdict**, per square and split, first that applies:
  "no power" if the halves of a sector correlate under 0.3 or a level after the gap is under 300 e/s;
  "returns" at 5 sigma, peak within one pixel of zero shift, shared fraction 0.5 or more;
  "part of it returns" at 0.1 to 0.5; "a trace returns" under 0.1;
  "does not return" at 3 sigma or less with the fraction plus two errors under 0.5; else "undecided".

A response error is a fraction of the light, so b does not depend on the sector: it reads "returns", with the peak at zero shift. A star
model residual follows the stars and reads "does not return". A background shape returns only where the light falls through the same optics
in the same way, so a return cannot part it from a response error, and an absence excludes the response error alone.

## Controls

- **Planted:** a fixed pattern of 1 percent per pixel multiplies the cadences of both sectors before the star model. The verdict must read
  "returns" or "part of it returns", with the peak at zero.
- **Planted and moved:** the pattern lies 15 columns apart in the two sectors. The correlation at zero shift must stay under 5 sigma, and the
  peak must lie at 15 columns.

If either fails, no verdict is read.

## Second reading: the retained tracks

The 84 offset tracks of the first study, parked at their detector places of sector 59, are fitted in sector 67. The rank correlation of
their slopes in the two sectors is reported with an error from blocks of 12 tracks. The tracks overlap, so this reading decides nothing alone.

The equal-weight halves of the read square, left open by the first study, are read with its own command `weights` and rule.

## Predictions

| Id | Prediction | What counts against it |
|---|---|---|
| SS-1 | Both controls hold on both squares and splits | any that fails |
| SS-2 | The halves of each sector correlate at 0.5 or more on both squares | any under 0.5 |
| SS-3 | "does not return" on both squares and splits: the star residual, or a shape that moves, makes the pattern | "returns" or "part of it returns" on any |
| SS-4 | The scatter of the map in the quarter of places with the most star light is 2 or more times that with the least, in both sectors on both squares | a ratio under 2 |
| SS-5 | The track slopes correlate at 0.3 or less in size on both squares | a larger value |
| SS-6 | Read square: "the weights do not", with a pooled ratio of the equal-weight over the GLS shared variance of 1 or more | another verdict, or a ratio under 1 |

SS-3 decides. SS-3 and SS-4 together name the star model residual; SS-3 alone excludes a response error as the main cause. If SS-3 fails
with "returns", the response error or a fixed shape is the main cause.

## Run

```sh
cd docs/evidence/tess-tglc-star-model
"$PYTHON" -B after_gap_second_sector.py --self-test
for S in read far; do for N in 59 67; do
  "$PYTHON" -B after_gap_second_sector.py place $S $N $S; "$PYTHON" -B after_gap_second_sector.py fetch $S $N
  "$PYTHON" -B after_gap_second_sector.py maps $S $N maps-$S-$N.npz
done; done
```
