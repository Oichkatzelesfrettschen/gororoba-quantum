# Noise scale of a trial track against its length: result

The three predictions of PREDICTION.md hold on the eight fresh cores.

| Prediction | Measured |
|---|---|
| rank correlation of spread and length below -0.90 on every core | -0.927 to -0.990 |
| curve relative to L = 100 within 0.03 of the first fit at L = 40, 60, 80 (1.125 1.082 1.040) | 1.134 1.086 1.040 |
| shell thresholds, largest over smallest, below 1.08 | 1.031 (6.178 6.224 6.129 6.321; before 6.047 6.502 6.615 7.167) |

## What it means

- The reversed-pass thresholds of the V4 search rise with distance because distant bodies move slowly: a short track
  stays longer on each pixel and adds up correlated noise, up to 1.17 times the mean spread. One curve in the track
  length, with no term for distance, removes the rise.
- Length and distance go together in the bank, so the two were separated after the run (`track_scale.py separate tables`): at
  fixed distance the rank correlation of the spread with length is -0.76 to -0.96, and at fixed length the one with distance
  is -0.01 to 0.19. Other properties of a track, such as its direction, its rounded path and the starts that its coverage admits,
  were not held fixed. The curve does not tell a diffuse correlated background from faint fixed or variable sources, since both
  add up on a pixel where a track stays.
- The four shell thresholds already absorb this. Against them the scale changes the median margin of the injected bodies
  by 1.008 and the count from 253 to 254 of 256, below the line of 1.01 set for a gain. This holds for
  rescaled peaks, not for a new search (see Limits).
- A search with one threshold and no shells gains 1.084 in the median margin (252 to 253 of 256). The scale serves a
  search without distance bands.

## Limits

- One field, one background (V4). Bodies in the retained grid are bright: 1.0 to 3.0 times 0.91 e/s, so the counts are near
  their ceiling and the margins carry the comparison.
- Only retained peaks are rescaled; a pixel whose best trial changes under the scale is not followed. On the three
  exploratory cores a full search with one scale per track gave the net margins 1.054 1.068 1.006 and 58 of 72 bodies with
  and without it.

## Replay

    python track_scale.py measure BINNED STAGE2 tables 0,2 1,5 2,7 3,4 4,1 5,3 6,6 7,0
    python track_scale.py separate tables
    python track_scale.py apply BINNED STAGE2 tables ../blind-s19-ccd3/V4
