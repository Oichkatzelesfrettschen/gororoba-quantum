# The sector 59 peak in ZTF images of the same dates

Written before any image of this list was fetched. The planted causes ([PREDICTIONS-po175-peak-controls.md](PREDICTIONS-po175-peak-controls.md)) can
reject an artifact but cannot tell a body from a chance maximum: in Gaussian noise the score of the matched filter is a sufficient statistic, so given that score the data of the
two have the same distribution. New photons can. Script: [po175_ztf_sector59.py](po175_ztf_sector59.py).

## Why these dates need no orbit

The peak was found with the motion of 2018 PO175 over sector 59. A body behind it therefore stands at a fixed offset from 2018 PO175 during these weeks,
11.5 arcsec east and 86.3 north. ZTF took 39 usable g and r images of that place on 17 nights between BTJD 2900 and 2947. The list
holds them (`frames.csv`); no record here has read one of them.

## Test

- **Stack.** The difference images are filtered with their own PSF, summed by night and divided by the spread each night shows. The search takes the largest S over a disc of 14 arcsec, rates up to
  2.9 arcsec per day against the body on each axis, and a bend up to 8 arcsec at 24 days along right ascension for another distance.
- **Null.** The same search in the 78 offset cells or so on a grid of 72 arcsec, those within 60 arcsec of 2018 PO175 left out.
- **Control.** The same search on 2018 PO175 itself, V 22.0.
- **Depth.** 60 planted bodies at each of r = 21.3, 21.7 and 22.1, with random places, rates and bends; g - r = 0.65.
- **Order.** The target cell opens only after the null, the control and the planted bodies are written.

| Reading | When |
|---|---|
| no reading | the control does not exceed the largest offset cell, or fewer than 95 percent of the planted bodies do at every brightness |
| a body | S above every offset cell, tail probability at most 0.001, and both halves of the nights at 2.5 or more |
| follow-up | S above every offset cell, another condition missed |
| no body to r | S at or below the largest offset cell; r is the faintest brightness with 95 percent recovered |

## How bright a body would be

The planted sources that reach the height of the peak have a median of 0.73 e/s, TESS magnitude 20.78. The colors of distant bodies put r 0.35 to 0.5 mag fainter: r 21.1 to
21.3. A peak chosen for its height reads high. At two standard errors less flux (0.40 e/s) r is 21.8 to 21.95.

| ID | Predicted | Against it |
|---|---|---|
| Z-1 | the control exceeds every offset cell | it does not |
| Z-2 | 57 or more of 60 planted bodies recovered at r 21.3, 42 or more at 21.7 | fewer |
| Z-3 | the target cell stays at or below the largest offset cell: the peak is a chance maximum | a body or a follow-up |

Z-3 rests on the rates: at the height of the peak about six chance maxima fall in a map for each unrelated known body as bright.

## Limits stated in advance

- A body that moves otherwise than 2018 PO175 by more than the rates above gives no sector 59 peak either.
- A reading of "no body to r" leaves a body fainter than r open.

## Commands

```sh
S=docs/evidence/tess-tglc-star-model; OUT=$S/blind-s19-ccd3/po175-ztf-sector59
"$PYTHON" $S/po175_ztf_sector59.py place --calib "$CALIB" --wide "$WIDE" --out $OUT
for stage in frames fetch null; do "$PYTHON" $S/po175_ztf_sector59.py $stage --out $OUT --work "$WORK"; done
"$PYTHON" $S/po175_ztf_sector59.py inject --out $OUT --work "$WORK" --seed qrng:docs/evidence/anu_qrng/draw-2026-12-29T193521Z.json#2
"$PYTHON" $S/po175_ztf_sector59.py target --out $OUT --work "$WORK"
"$PYTHON" $S/po175_ztf_sector59.py judge --out $OUT
"$PYTHON" $S/po175_ztf_sector59.py check --out $OUT
```

## Amendment after the target was read: bodies at another distance

The planted bodies share the distance of 2018 PO175 (39.1 au), so a fault from parallax would cancel in them. A reviewer asked for the test. TESS and Palomar stand up to 0.0025 au apart, and TESS moves about the Earth in
13.7 days, so a body at another distance leaves the fixed offset. Near opposition a bound body shows the motion of 2018 PO175 only between 35.7 and 55.3 au. There the shift reaches 1.0 and 3.2 arcsec.

60 bodies of r 21.7 are planted with that shift, in turn at the two ends, seed index 3 of the same draw.

| ID | Predicted | Against it |
|---|---|---|
| Z-4 | 57 or more of 60 exceed the largest offset cell | fewer: the reading then holds for bodies near 39 au alone |

### Outcome of Z-4 and the search over distance

Z-4 fails. All 30 bodies at 35.7 au are recovered and 12 of 30 at 55.3 au, where the shift of 3 arcsec smears the stack. The first reading holds near 39 au alone.

The whole test therefore runs again with five trial distances between the ends, equal in 1/distance. The offset cells, the control, the planted bodies (the same 60, at r 21.7 and 21.3) and the target take the same search, so the bar pays for the added
trials. The target cell was read before at one distance (5.05), so this is a wider look and not a blind one.

| ID | Predicted | Against it |
|---|---|---|
| Z-5 | 27 or more of 30 planted bodies of r 21.7 above the new bar at either end | fewer at one end: the limit there is r 21.3 or none |
| Z-6 | the target stays at or below the new bar | above it: a follow-up |

Z-5 and Z-6 hold (30 of 30 at either end; the target reads 5.43 against a bar of 6.75). Both the planting and the search use one function for the parallax, and the planted bodies stand on trial distances. Two checks remove that dependence, with 60 bodies halfway between the trials
(seed index 4).

| ID | Predicted | Against it |
|---|---|---|
| Z-7 | the function agrees with the places of 2018 PO175 that Horizons gives from TESS and from Palomar within 0.1 arcsec | a larger difference, or the opposite sign |
| Z-8 | 57 or more of the 60 bodies of r 21.7 exceed the bar | fewer: the trials stand too far apart |
