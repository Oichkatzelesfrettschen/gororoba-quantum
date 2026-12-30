# How often the PO175 map rule passes a sector 86 map without a source

The rules and predictions are in [PREDICTIONS-po175-sector86-null.md](PREDICTIONS-po175-sector86-null.md), committed before the null maps were
read. [po175_sector86_null.py](po175_sector86_null.py) wrote the records in [po175-sector86-null](blind-s19-ccd3/po175-sector86-null/).

**Answer.** The registered rule passes 32 of 527 source-free maps in sector 86: 6.1 percent, with a 95 percent interval of 4.3 to 8.4.
Sectors 59 and 73 give 4.0 and 3.6 percent ([po175-map-null-results.md](po175-map-null-results.md)). White noise under the same rule
passes 214 of 4,000 maps (5.4 percent, 4.7 to 6.1). The sector 86 pass of 2018 PO175 (z 3.49, 2 of 64 controls reached) is therefore a one in 16 event under noise.

## Why a separate run was needed

The two tiles kept from the earlier reading are one box of 128 by 64 px around the track. No map in it avoids the pixels of the target. The strip of
CCD 1-4 that holds the track was streamed from the TESS archive (2,048 by 248 px in 213 time bins from 11,207 frames, 7,378 of them accepted), and 527 centers remain
once every center is dropped whose map or controls read a raw pixel of the target map.

- **The strip repeats the retained reading.** The target box cut from it gives z 3.487085 against 3.487118, the same peak place, 2 controls reached and 111 bins.
- **One of the 527 boxes makes the SVD of the filter fail to converge.** Its pixels are finite. The filter then takes the background modes from the eigenvectors of the
  bin-by-bin Gram matrix, which span the same space. On the target box the two routes agree in z to 2e-9. The change was made after the failed run and before any null score was read.

## Measured against predicted

| ID | Predicted | Measured | Verdict |
|---|---|---|---|
| S-1 | the strip repeats the retained reading | z differs by 3e-5, same peak and count | holds |
| S-2 | rate 0.03 to 0.08 | 0.061 | holds |
| S-3 | share of passes with no control above, 0.45 to 0.87 | 0.625 (20 of 32; 0.45 to 0.77) | holds |
| S-4 | share of maxima off the edge, 0.52 to 0.66 | 0.596 | holds |
| S-5 | share of maps off the edge with z of 3.487 or more, 0.06 to 0.20 | 0.070 (37 of 527) | holds |

## What sets the rate

The rule asks that at most 3 of 64 control maps reach the maximum. For controls that share no pixel with the map or each other the rate is the share of
the map inside the edge limit times 4/65. The controls of sector 86 lie 2 to 8 px away in x and 8 to 20 px in y, so most of them hold part of the map itself.
`geometry` places maxima as Poisson points and counts the control maps that hold a higher one. It has no fitted parameter.

| Layout | Rate, geometry | Rate, measured | Passes with no control above, geometry | Measured |
|---|---|---|---|---|
| sectors 59 and 73 | 0.034 to 0.041 | 0.040 and 0.036 | 0.31 to 0.32 | 0.31 (30 of 96) |
| sector 86 | 0.039 to 0.051 | 0.061 | 0.79 to 0.80 | 0.625 |

- With no rim the chance that a map passes with no control above, 0.040, is a ratio of two areas: the part of the core that no control map holds, 48 px², over the union of all 65 maps, 1,204 px². The heights drop out. Over the whole rate of 0.051 it is the 0.79 of the table.
- **The one place the geometry misses is the edge of the core.** White noise passes 30 of 214 times at 3 px or more from the center in y, where the geometry allows hardly any. The rule checks the bins at the map centers alone, so
  controls to the east read 100 to 104 bins where the target reads 111, and a crowded point can beat them. That moves the share with no control above from 0.79 to 0.66.
- The two geometry figures of a row differ in the rim, 0.5 and 0 px, by which a maximum just outside a map still raises its border.
- **Exchangeable ranks do not describe sector 86.** They give 4/65 times the share off the edge, 0.037, below the measured interval, and a quarter of the passes
  with no control above, where 20 of 32 are measured. In the crowded layout one higher point enters about ten controls at once and ends the pass, so
  passes collect at zero controls above.
- The "2 of 64 reached" of 2018 PO175 is therefore no 3 in 65 chance. The measured rate is the figure to use.
- White noise and sky agree: 0.66 and 0.625 of the passes have no control above, and the rates 0.054 and 0.061 lie within each other's error.

## Limits

- No map reads a pixel of the target map, yet 22 of the 527 filter boxes overlap the box of the target, so target pixels enter their 30 background modes. Without the 22 the rate is 30 of 505, 5.9 percent (4.2 to 8.4), the figure for maps that share no pixel with the target in any step.
- One CCD and one track shape. The 527 maps share pixels among themselves; the block bootstrap over 17 blocks gives 4.6 to 7.7 percent, narrower than the
  plain count, so the wider plain interval is reported.
- "Source-free" means that no map reads the target. An unknown body in one of them would raise the rate.
- The geometry sum counts two higher maxima in one control twice and so lies slightly low (2.3 percent for controls without overlap).
