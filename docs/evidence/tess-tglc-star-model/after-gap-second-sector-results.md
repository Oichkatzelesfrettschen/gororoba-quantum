# The after-gap pattern of sector 59 on the same pixels in sector 67

Scored against [PREDICTIONS-after-gap-second-sector.md](PREDICTIONS-after-gap-second-sector.md), committed at 56d539293 before any tile was
read. The offset tracks of a moving body scatter after an orbit gap because of a pattern that is local on the detector and grows with the
background. The question is whether the pattern belongs to the pixels or to the stars on them.

**A part of it returns.** Under other stars, the same pixels show 0.20 (read square) and 0.35 (far square) of the pattern again, at 8.7 and
17 sigma, with the peak at zero shift. The deciding prediction, "does not return", fails on both squares.

## The registered reading

| Square | Split | Correlation at zero shift | Over the null | Shared fraction | Verdict |
|---|---|---|---|---|---|
| Read | interleaved | 0.203 | 8.7 | 0.203 +- 0.023 | part of it returns |
| Read | time | 0.203 | 8.7 | 0.204 +- 0.024 | part of it returns |
| Far | interleaved | 0.347 | 17.0 | 0.348 +- 0.020 | part of it returns |
| Far | time | 0.347 | 17.0 | 0.348 +- 0.021 | part of it returns |

The largest of the correlations at shifts of 11 to 20 pixels is 0.076. The two splits use the same cadences, so they are one line of evidence.
The shared fraction is the geometric mean of the shares that the common part has in the two sectors.

| Id | Outcome | Reading |
|---|---|---|
| SS-1, both controls | holds | the planted pattern returns at 45 and 58 sigma with the peak at zero; moved by 15 columns it reads 1.3 and 1.0 sigma at zero, with the peak at 15 |
| SS-2, halves at 0.5 or more | holds | 0.990 to 0.997 |
| SS-3, "does not return" | **fails** | "part of it returns" on both squares and splits |
| SS-4, star light ratio of 2 or more | holds | 6.3 and 2.1 on the read square, 2.8 and 2.3 on the far square, sectors 59 and 67 |
| SS-5, track slopes at 0.3 or less | **fails** | -0.12 +- 0.11 on the read square, 0.47 +- 0.11 on the far square |
| SS-6, "the weights do not" | holds | pooled ratio 2.8 +- 1.0 and 3.1 +- 1.1 on the read square; 10 of 10 bins at 0.5 or more |

## What this says of the cause

- **Refuted:** that nothing in the pattern is fixed to the pixels.
- **Not one cause.** Most of the pattern does not return, and its scatter is 2.1 to 6.3 times larger where star light is strongest. That fits a
  star model residual beside a fixed part. The reading of SS-4 allows any term that grows with star light.
- By the rule fixed beforehand, a return alone cannot part a response error of the pixels from a background shape.

## The width of the returning part (exploratory, chosen after the verdict)

[explore.json](after-gap-second-sector/explore.json) compares the correlation some pixels away with that of patterns of known width under the
same filter. Errors are from blocks of 35 pixels.

| Pattern | 1 pixel away, over zero shift | 2 pixels away |
|---|---|---|
| Returning part, read square | 0.435 +- 0.030 | 0.04 +- 0.04 |
| Returning part, far square | 0.464 +- 0.025 | 0.07 +- 0.03 |
| Single pixels | 0.38, 0.42 | 0.06, 0.08 |
| Smoothed by 0.5 pixels | 0.56, 0.58 | 0.14, 0.16 |
| Smoothed by 1 pixel | 0.80, 0.80 | 0.38, 0.39 |

The returning part lies 1.8 errors above a pattern of single pixels and 4 or more below one smoothed by half a pixel. A background shape 3 to
12 pixels wide would be wider than any row of the table, so it is not the main source of the returning part.

It is strongest where stars are faint: by quarter of star light the correlation falls from 0.44 to 0.07 on the read square and from 0.64 to 0.06
on the far one. On pixels under the median star light in both sectors, with row and column medians taken out, the slopes correlate at 0.78 and
0.47 and scatter by 0.23 to 0.32 percent of the light. The column medians, a part common to a column, correlate at 0.92 and 0.18.

**Hypothesis:** pixel response errors of a few parts in a thousand, left by the flat field, make the returning part. A third sector on these
pixels would refute it if its slope map, on faint pixels, does not correlate with both of these.

## The first tile of sector 59 was cut one column away

The run took its tile centers from a full frame and got tile 0 one column to the left of the tiles of the first study, which moves the WCS of
the square by up to 0.0034 pixels ([record](plant-before-subtraction-results.md)). With tile 0 at its first place the slope maps of sector 59 correlate
with those above at 0.9999, and the verdicts and shared fractions stay within 0.0003 ([sensitivity.json](after-gap-second-sector/sensitivity.json)).
This check came after the verdict and has no planted control of its own. The verdict above is that of the run as registered.

SS-6 is read from the tiles of the first study. The amplitudes from the shifted tile miss the retained ones by up to 3.06 e/s, so they fail the rerun control of
that rule; those of the first tile meet them within 0.00001.

## Limits

- Two sectors, one CCD, two squares 160 columns apart. The far square and the read square do not overlap.
- Sector 67 was chosen for its bright background. The response is taken as linear between the two levels.
- The fit assumes one level per bin for the whole square.
- A planted pattern of 1 percent is several times the size found here, so the controls show the method works and do not measure its limit.

## Record

[verdict.json](after-gap-second-sector/verdict.json) was written by the script as committed before the run; the commands `explore` and `weights`
were added after it. The records replay from the retained maps:

```sh
cd docs/evidence/tess-tglc-star-model
R=after-gap-second-sector; S=after_gap_second_sector.py
M="$R/maps-read-59.npz $R/maps-read-67.npz $R/maps-far-59.npz $R/maps-far-67.npz"
"$PYTHON" -B $S --self-test
"$PYTHON" -B $S verdict $M --tracks $R/parked-read-67.npz $R/parked-far-67.npz --check $R/verdict.json
"$PYTHON" -B $S explore $M --check $R/explore.json
"$PYTHON" -B $S weights $R/weights-read-original.npz --check $R/weights.json
"$PYTHON" -B $S verdict $R/maps-read-59-original.npz $R/maps-read-67.npz $R/maps-far-59-original.npz $R/maps-far-67.npz --check $R/sensitivity.json
P="$R/plant0-read-59.npz $R/plant0-read-67.npz $R/plant0-far-59.npz $R/plant0-far-67.npz"
"$PYTHON" -B $S verdict $P --check $R/control-planted.json
"$PYTHON" -B $S verdict $R/plant0-read-59.npz $R/plant15-read-67.npz $R/plant0-far-59.npz $R/plant15-far-67.npz --check $R/control-moved.json
```

[inputs.tsv](after-gap-second-sector/inputs.tsv) gives the digests of the tiles, cones and ephemerides. The maps were made on 2026-12-31 from
04:41Z to 07:47Z, those with tile 0 at its first place from 10:24Z to 10:51Z.
