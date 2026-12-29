# How often the PO175 map rule passes a source-free map of sector 86

[po175-map-null-results.md](po175-map-null-results.md) measured the rate in sectors 59 and 73 and left sector 86, since only a box
around the track was kept. This record precedes every reading of a map away from the target. Script:
[po175_sector86_null.py](po175_sector86_null.py).

## Opened before this record

- The retained sector 86 box (64 x 128 px, 152 bins) and its published reading: z 3.487 at (-0.75, -1.25) px, 2 of 64
  controls at or above it, 111 bins. The rule accepts it.
- The two image tiles behind that box still exist. They cover the same box and hold no source-free center.
- A new strip of the same CCD, rows 1470 to 1717 and columns 45 to 2092, read from the public frames by
  [tess_ffi_strips.py](tess_ffi_strips.py). Its frame, accepted-frame and live-bin counts (11,207, 7,378 and 152) equal those of the
  tiles. No pixel, score or map of it has been read.
- The rule on 4,000 boxes of white noise with the real times and track, and the layout calculation below.

## The rule is another one here

Sectors 59 and 73 place their 64 controls 8 px apart over 64 px on both axes. Sector 86 places them 2 px apart in x (2 to 8 px
either way) and 4 px apart in y (8 to 20 px either way), and reads the bins that all 65 footprints share. A map spans 10 px, so
neighboring controls hold the same pixels: a point near the middle of the control field lies in about ten of them. One
higher maximum there counts ten times and ends the pass. "At most 3 of 64" then asks for the highest maximum of the neighborhood.

### The rate from the layout alone

Take the local maxima of a source-free map as a Poisson process with independent heights. A maximum in the center passes
when the higher maxima around it add up to at most 3 control maps, and none lies in the center map. With l the density
of higher maxima, the rate is

    R = integral over the core of dx, integral from 0 to infinity of dl, P(S(l) <= 3 - c(x))

where c(x) counts the control maps that hold the place x, the core is the 8 x 8 px inside the edge limit, and S(l) sums m times a Poisson count
of mean l A_m, with A_m the area that exactly m control maps hold. The height distribution drops out, since only the order of the heights
enters. No parameter is fitted. A second number widens each map by a rim, the distance at which a maximum outside still raises
the border.

| Layout | Rate, rim 0 | Rim 0.5 px | Passes with no control above, rim 0 | Measured before this record |
|---|---:|---:|---:|---|
| sectors 59 and 73 | 0.041 | 0.034 | 0.31 | 0.040 and 0.036; 30 of 96 passes with none above |
| sector 86 | 0.051 | 0.039 | 0.79 | white noise: 0.0535 (214 of 4,000); 142 of 214 with none above |

The comparison with sectors 59 and 73 is made on published data, so it is no test. Exchangeable ranks would give 4/65 times the share off
the edge, 0.036, and one pass in four with none above.

## Gate

The box cut from the strip replaces the retained box at the target. The strip must give z within 0.15 of 3.487, the peak within 0.5 px and the
count of controls within 1. The two cubes come from the same frames through different services: the tiles carry
barycentric times, the frames mid-exposure times, so a few frames may change bins. If the gate fails, the null is not run on
this strip as the registered statistic.

## Null

Boxes move by 24 px, as in the other sectors. A center is dropped when any of its 65 maps reads a raw pixel of the target
map. The box, the filter, the bins and the 64 controls are those of the registered reading. The interval is a block bootstrap over
slabs of 120 px, with the Wilson interval at the effective count, as in [po175_map_null.py](po175_map_null.py). Seed: index 1 of the draw
`draw-2026-12-29T193521Z`; the white noise took index 0.

| ID | Quantity | Predicted | Against it |
|---|---|---|---|
| S-1 | the gate | passes | fails |
| S-2 | pass rate of source-free maps | 0.03 to 0.08 | outside; above 0.08 sector 86 passes noise more often than its layout allows |
| S-3 | share of passes with no control above | 0.45 to 0.87 | below 0.45: the ranks behave as if exchangeable and the layout argument fails |
| S-4 | share of maxima off the edge | 0.52 to 0.66 | outside |
| S-5 | non-edge maxima at or above the target's 3.487 | 0.06 to 0.20 of the maps | outside |

S-2 cannot tell 0.036 from 0.0535 with about 500 maps: the two lie 1.8 standard errors apart. S-3 separates the two accounts, since about 28 passes at
0.66 and at 0.25 differ by more than 4 standard errors.

## Commands

`CALIB` holds wider86-bins.npz, `STRIP` receives the strip and `OUT` is blind-s19-ccd3/po175-sector86-null.

```sh
S=docs/evidence/tess-tglc-star-model
"$PYTHON" $S/tess_ffi_strips.py 86 1 4 1470,1717 45,2092 "$STRIP"
"$PYTHON" $S/po175_sector86_null.py synthetic --calib "$CALIB" --out "$OUT" --maps 4000 --seed "$REF0"
"$PYTHON" $S/po175_sector86_null.py gate --calib "$CALIB" --strip "$STRIP" --out "$OUT"
"$PYTHON" $S/po175_sector86_null.py null --calib "$CALIB" --strip "$STRIP" --out "$OUT"
"$PYTHON" $S/po175_sector86_null.py rate --out "$OUT" --seed "$REF1"
"$PYTHON" $S/po175_sector86_null.py check --out "$OUT"
```
