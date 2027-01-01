# One score from peak height and width, on maps read once

[PREDICTIONS-po175-height-width.md](PREDICTIONS-po175-height-width.md) fixes a score s = z - 2.024 w from the height z and the blur width w (px) of the highest peak of a map, its cutoff and eleven predictions.
All of it is committed before the maps below are read. Script: [po175_height_width.py](po175_height_width.py).

**Answer.** The verdict is **lower**. On 5,208 maps of TESS sector 86 that hold no known body, the joint score passes 134 by chance, the map rule 224 and height alone 314, when each recovers the same 61.9 percent of planted stars. This holds for planted stars, whose width no real body confirms yet.
Were they 0.1 px wider at the same heights, the joint score would pass 256 and be worse than the map rule. 2018 PO175, the one real body measured, passes the map rule here and fails the joint score; it reads 0.2 px wider than the median planted star. The counts alone do not show that the joint score is the better rule for real bodies.

## Counts

| Planted stars, 5,208 places | Map rule | Height alone | Joint |
|---|---:|---:|---:|
| false passes at equal recovery (matched) | 224 | 314 | 134 |
| share, percent | 4.3 | 6.0 | 2.6 |
| false passes with the cutoffs of the old maps (frozen) | 224 | 300 | 113 |
| recovered with the cutoffs of the old maps, percent | 61.9 | 61.2 | 60.4 |

| Ratio of false passes | Value | 95 percent, outermost of three block shapes |
|---|---:|---|
| joint over map rule, matched | 0.60 | 0.47 to 0.78 |
| joint over height alone, matched | 0.43 | 0.36 to 0.49 |
| height alone over map rule, matched | 1.40 | 1.23 to 1.77 |
| joint over map rule, frozen | 0.50 | 0.39 to 0.63 |

- **The cutoff carries over.** With the cutoff of the old maps the joint score recovers 1.5 points less than the map rule, at most 2.5 by the lower end of the interval, where 5 were allowed.
- **Both bands agree.** With the frozen cutoffs the joint share is 2.1 percent in rows 1 to 1469 and 2.5 percent in rows 1718 to 2048, and that of the map rule 4.4 and 3.8 percent.
- Height alone is the worst rule of the three. The gain comes from the width.
- All 15,624 readings succeeded. The intervals over columns and over rows rest on eight blocks each and are approximate.

## Predictions

| ID | Quantity | Predicted | Measured | Verdict |
|---|---|---|---:|---|
| W-1 | verdict | lower | lower | holds |
| W-2 | joint over map rule, matched | 0.40 to 0.80 | 0.60 | holds |
| W-3 | joint over height alone, matched | 0.35 to 0.75 | 0.43 | holds |
| W-4 | height alone over map rule, matched | 0.85 to 1.45 | 1.40 | holds, near the end |
| W-5 | false-pass share of the map rule | 0.045 to 0.080 | 0.043 | **fails** |
| W-6 | false-pass share of the joint score, matched | 0.022 to 0.050 | 0.026 | holds |
| W-7 | recovered share of the map rule | 0.52 to 0.69 | 0.62 | holds |
| W-8 | chance that a planted star is wider at equal height | 0.17 to 0.35 | 0.20 | holds |
| W-9 | the cutoff carries over | yes | yes | holds |
| W-10 | W-2 with the Gaussians | 0.35 to 0.80 | 0.59 | holds |
| W-11 | the chance of W-8 on white noise | 0.42 to 0.60 | 0.52 | holds |

**W-5 fails low.** The map rule passes 4.3 percent of these maps (3.4 to 5.1) where the 507 old ones gave 5.9. The old share rests on 30 passes. The interval of the new one reaches into the predicted band, so the miss is small, and the new share is the better estimate for this detector and sector.

## Where the gain comes from

- At equal height a planted star is wider than a chance maximum with a chance of 0.20, where 0.48 to 0.52 is no difference (1,426 pairs). The median widths are 0.85 and 1.05 px.
- On 960 boxes of white noise the same chance is 0.52, and both medians are 1.00 px. There the joint score is the worst rule: at equal recovery it passes 9.3 percent, height alone 5.8 and the map rule 4.7.
- **The white-noise sources are fainter.** Those found have a median height of 3.45 against 3.66 for the same 0.80 px Gaussians on the sky, and the map rule recovers 24 percent of all. The next table compares the two within bins of height. It is exploratory: the bins are chosen after the verdict ([descriptive.json](blind-s19-ccd3/po175-height-width/descriptive.json)).

| Height of the peak | Chance that a planted source is wider, sky | White noise |
|---|---:|---:|
| 2.75 to 3.00 | 0.24 | 0.53 |
| 3.00 to 3.25 | 0.25 | 0.49 |
| 3.25 to 3.60 | 0.21 | 0.45 |
| 3.60 and up | 0.21 | 0.60 |

  Without a difference the values scatter about 0.50 with a standard error of 0.03 on the sky and 0.04 to 0.05 on white noise.

- The background fit, the stacking along the track and the 0.80 px profile are the same in both runs, so they do not give the gain by themselves. What differs is the sky. Noise that varies over several pixels agrees with this: leftover starlight, scattered light, or structure fixed on the sky that the track smears. The test does not tell these apart.
- A linear filter with the same ring and core was not compared and may do as well.

## Limits

- **The width of real sources is the open point.** The table below adds a fixed width to every planted star and keeps its height; a wider source of the same flux would lose height too. It is exploratory, follows the verdict and repeats on the new maps what the prediction states for the old ones (descriptive.json).

| Added width, px | Joint | Map rule | Height alone |
|---:|---:|---:|---:|
| 0 | 134 | 224 | 314 |
| 0.05 | 187 | 224 | 314 |
| 0.10 | 256 | 224 | 314 |
| 0.20 | 447 | 224 | 314 |

- **2018 PO175 fails.** It reads z 3.49, w 1.05 px and s 1.36 in sector 86, below both the frozen cutoff and the matched one of 1.77. It passes the map rule there. Its height alone fails too, by 0.03 with the frozen cutoff and by less than 0.01 with the matched one, so the failure of the joint score rests mostly on its width. Of the 875 planted stars of like height 15 percent are as wide. One body cannot tell a wide draw from a wider kind of source.
- Planted sources follow the track exactly. An error of the motion widens a peak.
- The result covers one CCD, one sector and one motion. The known bodies left out of these bands are real sources on which the width can be measured, and [a prediction](PREDICTIONS-po175-body-width.md) fixes that test. Its [results](po175-joint-width-results.md), with a second sector, leave it undecided: eight bodies read 0.03 px wider than planted stars (-0.06 to 0.11).
- A peak that passes stays a candidate. The score changes how often chance passes and identifies no body.

## The one read

- The strips arrive with the facts fixed before: 11,207 frames, 7,378 accepted and 152 live bins, of the same frame list. 113.5 GB of pixels are streamed and 3.1 GB kept.
- The high band opens at 01:55 UTC on 2026-12-31 and the low band at 02:26. Two starts before that end without a mark: one asks for more memory than is free, the other does not find its script. No band is opened twice. At that commit the script looked for finite pixels in each bin just before it wrote the mark; it kept only which bins hold any. The mark now comes first.
- The reading and the judgment run on the code of commit 6bbd50372. The command `descriptive` and its record come after the verdict, whose file is unchanged. Later changes of the script touch the order of the mark, the spread of the bootstrap over processes and the descriptive record; verdict.json comes out byte for byte the same. No module that the reading imports differs.
- The records are in [po175-height-width](blind-s19-ccd3/po175-height-width/): the marks, the tables of both bands and of the white noise, verdict.json and noise.json. `po175_height_width.py check` recomputes score.json, verdict.json, noise.json and descriptive.json from the tables.
