# One score from the height and the blur width of a map peak

[po175-peak-controls-results.md](po175-peak-controls-results.md) found that a planted source is narrower than a chance maximum of the same height.
This record turns that into one score and tests it on maps of TESS sector 86 that no run has read. Everything below is fixed from maps read before.
Script: [po175_height_width.py](po175_height_width.py).

## The score

    s = z - 2.024 w,  passed at s >= 1.811

z is the highest value of the map and w the sigma in px of the best round Gaussian within 1.75 px of it, from 0.60 to 3.00 px in steps of 0.05 px. A map whose highest point lies more than 4 px
from the center on either axis fails, as in the map rule. Height alone passes at z >= 3.521.

- **Weight.** A plain logistic regression with a constant tells planted stars from the off-edge maxima of bare maps by z and w. A planted star enters when the highest point of its map lies off the edge and within 2 px of it, whether the map rule passes it or not. The weight is the ratio of its two slopes, rounded to three decimals. The left half of the
  old maps gives 2.22 and the right half 1.77.
- **Cutoffs.** Both are set so that as many planted stars are recovered as by the map rule on the old maps, 61 percent, and then rounded to three decimals.

## Planted sources

Each place is read three times: bare, with a planted star, and with a planted Gaussian that holds the light of the star's core alone. The verdict rests on the stars.

- **Star:** 0.9 or 1.2 e/s by turns, 74 percent in a core of sigma 0.71 px (star-blur.json) and the rest in a wing of 1.6 px. [star-profile.json](blind-s19-ccd3/po175-height-width/star-profile.json) sets it beside the median profile of 55 isolated stars of the old strip: it
  matches within 17 percent up to 1 px and from 1.6 to 3 px, and holds 37 percent more light per pixel at 1.2 px, which makes it no narrower than they are.
- **Gaussian:** 0.80 or 0.69 px by turns.
- **Place:** within 2 px of the center on each axis. The nearest control maps begin at 3 px. A source beyond that raises its own controls, and the map rule then rejects it.
- The background is fitted again on the planted pixels, as it would be with a real source.
- A source is recovered when the rule passes the map and the peak lies within 2 px of it. A bare map that passes is a false pass.

## Opened before this record

Rows 1470 to 1717 of sector 86 camera 1 CCD 4, 507 places. A first version used Gaussians alone within 3 px of the center, at four brightnesses, and tried several weights by hand. Its review
led to the present design, which was then fitted once. The table is therefore no test.

| Old maps, planted stars | Map rule | Height alone | Joint |
|---|---:|---:|---:|
| false passes of 507, cutoffs from the same maps | 30 | 35 | 18 |
| false passes, each half read with the fit of the other | 30 | 35 | 18 |
| recovered in the second reading, percent | 61 | 61 | 61 |

- At equal height a planted star is wider than a chance maximum with a chance of 0.25, where 0.43 to 0.57 is no difference (149 pairs). For the Gaussians it is 0.27. The pairs take off-edge maxima of z 2.75 or more, from the highest down, each with the planted source nearest in
  height that no other has taken.
- At fixed height the width follows the spread of the controls weakly (correlation 0.17) and their mean hardly (-0.07). The spread divides out of the width, so the link is one of the sky and none of the scaling.
- **The one real body fails.** 2018 PO175 itself reads z 3.49 and w 1.05 px in sector 86, so s is 1.36, and its height fails alone as well. Of the planted stars of z 3.2 to 3.8 18 percent are as wide or wider.
- **Open: the gain rests on the width of real sources.** The planted star and the Gaussian read the same median width, 0.85 px, so the star-like shape does not test this. Were every planted star 0.05 px wider the joint score would pass 27 maps, at 0.1 px 37 and at 0.2 px 56, against 30 for the map rule. An error of the motion widens a peak, and the test
  plants sources that follow the track exactly.

## The new maps

| Band | Rows | Places | Clear of known bodies |
|---|---|---:|---:|
| low | 1 to 1469 | 4,720 | 4,372 |
| high | 1718 to 2048 | 880 | 836 |

- [places.tsv.gz](blind-s19-ccd3/po175-height-width/places.tsv.gz) lists every place, and places.json holds the digest of each list.
- [known-bodies-86.tsv](blind-s19-ccd3/po175-height-width/known-bodies-86.tsv) is the JPL list of slow bodies to V 24 at mid-sector, and [known-body-paths-86.tsv](blind-s19-ccd3/po175-height-width/known-body-paths-86.tsv)
  their JPL paths seen from TESS. A place leaves when a body stands at any time within 5 px of a raw pixel that its 65 maps read. Comets and bodies faster than 12 arcsec per hour are not listed, in the old band or the new.
- The strip is accepted on its header facts and size alone: 11,207 frames, 7,378 accepted, 152 live bins and the frame list of the old strip.
- A place where one of the three readings fails counts against the joint score alone: as a false pass of it at every cutoff, and as a source that no rule recovers. None of the 507 old places failed.
- A run that ends between the mark and the table shows no score. Its mark is moved to the trash by hand, the same code runs again, and the results page names the cause and the time.
- The script marks a band as opened before its first pixel and writes each table once, in one directory. The judgment takes no seed, band or brightness as a choice, refits the score from the old table and
  stops when it differs, and stops when a listed place is missing.

## Test

Two readings, both with the weight above:

- **matched**: height and joint each take the cutoff at which they recover as many planted stars of the new maps as the map rule does. The bare maps have no say in it. The verdict rests here, since the
  question is the false-pass rate at equal recovery.
- **frozen**: the cutoffs above. It tells whether a cutoff set on one part of the detector serves another.

Intervals come from 4,000 draws of whole blocks, bare and planted maps together. The blocks are squares of 240 px, columns 240 px wide over all rows and rows 240 px high over all columns, since a place reads 135 px of columns and
stars, straps and scattered light reach farther. The outermost end of the three counts. The new
bands hold about eight columns and eight rows of blocks, so those two intervals are approximate. Seed: index 5 of the draw `draw-2026-12-29T193521Z`; the white noise takes index 6.

- The verdict is **lower** when the matched ratio of false passes has its upper end below 1 against the map rule and against height alone. A gain that height gives is no gain of the width. Otherwise it is **not shown**.
- The cutoff **carries over** when the frozen ratio against the map rule has its upper end below 1 and the joint score recovers at most 0.05 less than the map rule, by the lower end of that interval.

| ID | Quantity, planted stars | Predicted | Against it |
|---|---|---|---|
| W-1 | verdict | lower | not shown |
| W-2 | false passes, joint over map rule, matched | 0.40 to 0.80 | outside; at 1 or above the width carries nothing here |
| W-3 | false passes, joint over height alone, matched | 0.35 to 0.75 | outside |
| W-4 | false passes, height alone over map rule, matched | 0.85 to 1.45 | outside |
| W-5 | false-pass share of the map rule | 0.045 to 0.080 | outside |
| W-6 | false-pass share of the joint score, matched | 0.022 to 0.050 | outside |
| W-7 | recovered share of the map rule | 0.52 to 0.69 | outside |
| W-8 | chance that a planted star is wider at equal height | 0.17 to 0.35 | outside |
| W-9 | the cutoff carries over | yes | no: heights or widths drift over the detector |
| W-10 | W-2 with the Gaussians | 0.35 to 0.80 | outside |

Every other number of verdict.json, by band, brightness or block shape, is descriptive and changes no verdict.

## Why the width would tell them apart

The width is close to the ratio of the ring at 1.1 to 1.75 px to the core, so the score resembles a filter that subtracts a wide Gaussian from a narrow one. Such a filter gains where the noise varies over several pixels, as leftover
starlight and scattered light do. White noise holds no such structure. There a chance maximum is picked for being a maximum, which bends it a little more than the filter's mean response.
The same readings on 960 boxes of white noise, of unit spread, with Gaussians of 0.80 px and flux 1.0 within 2 px of the center, tell the two accounts apart. A reviewer has read 160 such boxes with other draws (0.49), so W-11 is a repeat on more.

| ID | Quantity | Predicted | Against it |
|---|---|---|---|
| W-11 | the chance of W-8 on white noise | 0.42 to 0.60 | below 0.42: the width separates without any sky |

## Commands

`CALIB` holds wider86-bins.npz; `OLD`, `LOW` and `HIGH` are strip directories.

```sh
S=docs/evidence/tess-tglc-star-model
"$PYTHON" $S/tess_ffi_strips.py 86 1 4 1,1469 45,2092 "$LOW"
"$PYTHON" $S/tess_ffi_strips.py 86 1 4 1718,2048 45,2092 "$HIGH"
"$PYTHON" $S/po175_height_width.py places --calib "$CALIB"
"$PYTHON" $S/po175_height_width.py read --calib "$CALIB" --strip "$OLD" --band old
"$PYTHON" $S/po175_height_width.py stars --strip "$OLD"
"$PYTHON" $S/po175_height_width.py fit
"$PYTHON" $S/po175_height_width.py read --calib "$CALIB" --strip "$LOW" --band low
"$PYTHON" $S/po175_height_width.py read --calib "$CALIB" --strip "$HIGH" --band high
"$PYTHON" $S/po175_height_width.py judge
"$PYTHON" $S/po175_height_width.py noise --calib "$CALIB"
"$PYTHON" $S/po175_height_width.py check
```
