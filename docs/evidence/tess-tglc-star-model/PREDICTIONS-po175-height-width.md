# One score from the height and the blur width of a map peak

[po175-peak-controls-results.md](po175-peak-controls-results.md) found that a planted source is narrower than a chance maximum of the same height.
This record turns that into one score and tests it on maps of TESS sector 86 that no run has read. Everything below is fixed from maps read before.
Script: [po175_height_width.py](po175_height_width.py).

## The score

    s = z - 1.882 w,  passed at s >= 2.000

z is the highest value of the map and w the sigma in px of the best round Gaussian within 1.75 px of it (steps of 0.05 px). A map whose highest point lies more than 4 px
from the center on either axis fails, as in the map rule. Height alone passes at z >= 3.577.

- **Weight.** A logistic regression tells planted sources from the off-edge maxima of bare maps by z and w. The weight is the ratio of its two slopes. The left half of the old maps gives
  2.01 and the right half 1.72.
- **Cutoffs.** Both are set so that as many planted sources are recovered as by the map rule on the old maps, 48 percent.

## Opened before this record

Rows 1470 to 1717 of sector 86 camera 1 CCD 4. Of its 527 map places 478 stay clear of the known slow bodies. Each was read bare and with sources of 0.5, 0.7, 0.9 and 1.1 e/s; the fit takes
0.7 and 0.9. Several weights were tried on these maps before the regression was chosen, so the first row below is no test.

| Old maps | Map rule | Height alone | Joint |
|---|---:|---:|---:|
| false passes, all 478, cutoffs from the same maps | 28 | 28 | 14 |
| false passes, each half read with the fit of the other | 28 | 31 | 13 |
| recovered in the second reading, percent | 48 | 48 | 47 |

At equal height a planted source is wider than a chance maximum with a chance of 0.27, where 0.45 to 0.55 is no difference. The width hardly follows the mean and the spread of the
controls (correlations -0.10 and 0.06), so it is not their artifact.

**The one real body fails.** 2018 PO175 itself reads z 3.49 and w 1.05 px in sector 86. That gives s 1.51, below the cutoff, and its height fails alone as well. The planted sources have a median width of 0.85 px.
One body decides nothing, but a real source may be wider than a planted one, and the score would then recover fewer real bodies than the figures here say.

## The new maps

| Band | Rows | Places | Clear of known bodies |
|---|---|---:|---:|
| low | 1 to 1469 | 4,720 | 4,009 |
| high | 1718 to 2048 | 880 | 760 |

- [places.tsv.gz](blind-s19-ccd3/po175-height-width/places.tsv.gz) lists every place, and places.json holds the digest of each list. [known-bodies-86.tsv](blind-s19-ccd3/po175-height-width/known-bodies-86.tsv) is
  the JPL list of slow bodies to V 24 at mid-sector.
- Each place is read bare and with one planted source: 0.7 and 0.9 e/s and blurs of 0.80 and 0.69 px by turns, within 3 px of the center. The background is fitted again on the planted pixels, as it
  would be with a real source.
- A planted source is recovered when the rule passes the map and the peak lies within 2 px of the source. A bare map that passes is a false pass.
- The strip is accepted on its header facts alone: 11,207 frames, 7,378 accepted, 152 live bins and the frame list of the old strip.
- A place whose reading fails leaves all three rules and is counted. Above 2 percent the verdict is withheld.
- Each band is read once. The reader refuses to write over a table.

## Test

Two readings, both with the weight above:

- **frozen**: the cutoffs above.
- **matched**: height and joint each take the cutoff at which they recover as many planted sources of the new maps as the map rule does. The bare maps have no say in it.

Intervals come from 4,000 draws of whole blocks, bare and planted maps together: squares of 240 px, and slabs of 120 px in columns over all rows, since stars and straps keep to columns. The wider end counts. Seed: index 5 of
the draw `draw-2026-12-29T193521Z`; the white noise takes index 6.

The verdict is **lower** when all three hold, and **not shown** otherwise:

1. the ratio of false passes, joint over map rule, has its upper end below 1 in both readings;
2. the same for joint over height alone, since a gain that height gives is no gain of the width;
3. with the frozen cutoffs the recovery of the joint score less that of the map rule has its lower end above -0.05.

| ID | Quantity | Predicted | Against it |
|---|---|---|---|
| W-1 | verdict | lower | not shown |
| W-2 | false passes, joint over map rule, matched | 0.35 to 0.70 | outside; at 1 or above the width carries nothing here |
| W-3 | false passes, joint over height alone, matched | 0.35 to 0.75 | outside |
| W-4 | false passes, height alone over map rule, matched | 0.80 to 1.25 | outside |
| W-5 | false-pass share of the map rule | 0.045 to 0.080 | outside |
| W-6 | false-pass share of the joint score, frozen | 0.018 to 0.045 | outside |
| W-7 | recovered share of the map rule, and of the joint score frozen | both 0.40 to 0.55 | either outside |
| W-8 | chance that a planted source is wider at equal height | 0.20 to 0.36 | outside |
| W-9 | places without a reading | under 1 percent | 1 percent or more |

## Why the width would tell them apart

In white noise the mean field around a chance maximum is the filter's own response, the shape a source with the blur of the filter has too. A width that separates the two there would
come from the way maxima are picked. On the sky, leftover starlight and scattered light vary over several pixels and make wide maxima. The same readings on 960 boxes of white noise, half
of the maps planted at 0.80 px, tell the two accounts apart.

| ID | Quantity | Predicted | Against it |
|---|---|---|---|
| W-10 | the chance of W-8 on white noise | 0.42 to 0.58 | outside: the width separates without any sky |

## Commands

`CALIB` holds wider86-bins.npz, `LOW` and `HIGH` receive the strips and `OUT` is blind-s19-ccd3/po175-height-width.

```sh
S=docs/evidence/tess-tglc-star-model
"$PYTHON" $S/po175_height_width.py places --calib "$CALIB" --out "$OUT"
"$PYTHON" $S/po175_height_width.py read --calib "$CALIB" --strip "$OLD" --out "$OUT" --band old --fluxes 0.5,0.7,0.9,1.1
"$PYTHON" $S/po175_height_width.py fit --out "$OUT"
"$PYTHON" $S/tess_ffi_strips.py 86 1 4 1,1469 45,2092 "$LOW"
"$PYTHON" $S/tess_ffi_strips.py 86 1 4 1718,2048 45,2092 "$HIGH"
"$PYTHON" $S/po175_height_width.py read --calib "$CALIB" --strip "$LOW" --out "$OUT" --band low
"$PYTHON" $S/po175_height_width.py read --calib "$CALIB" --strip "$HIGH" --out "$OUT" --band high
"$PYTHON" $S/po175_height_width.py judge --out "$OUT" --seed "$REF5"
"$PYTHON" $S/po175_height_width.py noise --calib "$CALIB" --out "$OUT" --seed "$REF6"
"$PYTHON" $S/po175_height_width.py check --out "$OUT"
```
