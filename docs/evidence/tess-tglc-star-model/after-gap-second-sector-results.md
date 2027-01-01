# The after-gap pattern of sector 59 on the same pixels in sector 67

Scored against [PREDICTIONS-after-gap-second-sector.md](PREDICTIONS-after-gap-second-sector.md), committed at 56d539293 before any tile was
read. The offset tracks of a moving body scatter after an orbit gap because of a pattern that is local on the detector and grows with the
background. The question is whether the pattern belongs to the pixels or to the stars on them.

**A part of it returns.** Under other stars the maps of the two sectors correlate on the same pixels, with the peak at zero shift: 0.20 on the
read square and 0.35 on the far square, at 8.7 and 17 sigma of the registered null and 6.8 and 9.5 of the least favorable one read later. The
deciding prediction, "does not return", fails on both squares. In sector 59 alone the fixed part is the smaller one: about 0.05 to 0.10 of the variance on the
read square and 0.18 to 0.27 on the far one, if it has the same size per unit of light in both sectors (exploratory). Most of the pattern
of sector 59 is not fixed to the pixels.

## The registered reading

| Square | Split | Correlation at zero shift | Over the null | Shared fraction | Verdict |
|---|---|---|---|---|---|
| Read | interleaved | 0.203 | 8.7 | 0.203 +- 0.023 | part of it returns |
| Read | time | 0.203 | 8.7 | 0.204 +- 0.024 | part of it returns |
| Far | interleaved | 0.347 | 17.0 | 0.348 +- 0.020 | part of it returns |
| Far | time | 0.347 | 17.0 | 0.348 +- 0.021 | part of it returns |

The largest of the correlations at shifts of 11 to 20 pixels is 0.076. The two splits use the same cadences, so they are one line of evidence.
The shared fraction is the geometric mean of the shares that the common part has in the two sectors.

Exploratory, after the verdict ([margins.json](after-gap-second-sector/margins.json)): shifts of 25 to 35 pixels give a wider null on the read square, and
the correlation at zero stands at 6.8 and 17 times it. On the far square the shifts along the same columns scatter most, and it
stands at 9.5 times those. The peak of the moved control lies inside the ring of its own null; without it the control reads 2.5 and 2.3 sigma at
zero, still under 5. It is not expected to read nothing, since the real pattern returns under the planted one.

| Id | Outcome | Reading |
|---|---|---|
| SS-1, both controls | holds | the planted pattern returns at 45 and 58 sigma with the peak at zero; moved by 15 columns it reads 1.3 and 1.0 sigma at zero (2.5 and 2.3 with its own peak out of the null), with the peak at 15 |
| SS-2, halves at 0.5 or more | holds | 0.9904 to 0.9965 |
| SS-3, "does not return" | **fails** | "part of it returns" on both squares and splits |
| SS-4, star light ratio of 2 or more | holds | 6.3 and 2.1 on the read square, 2.8 and 2.3 on the far square, sectors 59 and 67 |
| SS-5, track slopes at 0.3 or less | **fails** | read square -0.12 +- 0.11 interleaved and -0.10 +- 0.11 by time; far square 0.47 +- 0.11 and 0.45 +- 0.10 |
| SS-6, "the weights do not" | holds | pooled ratio 2.8 +- 1.0 and 3.1 +- 1.1 on the read square; 10 of 10 bins at 0.5 or more |

## What this says of the cause

- **Refuted:** that nothing in the pattern is fixed to the pixels.
- **Not one cause.** The registered fraction averages over both sectors, and the map of sector 59 scatters 2.1 and 1.3 times as much as that of
  sector 67. A response error is a fraction of the light and has one size in both, so it holds less of sector 59 than of sector 67:

  | Square | Of the variance in sector 59 | In sector 67 |
  |---|---|---|
  | Read | 0.05 to 0.10 | 0.33 to 0.43 |
  | Far | 0.18 to 0.27 | 0.31 to 0.44 |

  The lower value is the covariance over the variance with values cut at 3 scatters, the upper one the rank correlation times the ratio
  of the scatters (exploratory, [explore.json](after-gap-second-sector/explore.json)).
- Most of the pattern does not return, and its scatter is 2.1 to 6.3 times larger where star light is strongest. That fits a
  star model residual beside a fixed part. The reading of SS-4 allows any term that grows with star light.
- By the rule fixed beforehand, a return alone cannot part a response error of the pixels from a background shape.

## The width of the returning part (exploratory, chosen after the verdict)

[explore.json](after-gap-second-sector/explore.json) compares the correlation some pixels away with that of patterns of known width. Each known
pattern is laid into the residuals of both sectors, one of them moved around the square by 15 to 45 pixels, at the strength that gives the measured correlation at zero
shift, and read through the same filter. The errors are the scatter over 16 such patterns; that is the
scatter of one such measurement, so the measured ratios carry no second error.

| Pattern | 1 pixel away over zero shift: read, far | 2 pixels away: read, far |
|---|---|---|
| Returning part | 0.435, 0.464 | 0.04, 0.07 |
| Single pixels | 0.37 +- 0.06, 0.44 +- 0.03 | 0.04 +- 0.07, 0.10 +- 0.04 |
| Smoothed by 0.5 pixels | 0.56 +- 0.05, 0.61 +- 0.02 | 0.13 +- 0.07, 0.18 +- 0.04 |
| Smoothed by 1 pixel | 0.80 +- 0.02, 0.81 +- 0.01 | 0.39 +- 0.05, 0.41 +- 0.03 |
| Single pixels, a tenth of the filtered variance smoothed by 4 | 0.43 +- 0.06, 0.50 +- 0.03 | 0.12 +- 0.07, 0.17 +- 0.04 |

The returning part agrees with single pixels, and lies 2.8 and 5.9 errors from a pattern smoothed by half a pixel. So a pattern of one
such width is not its main source after the filter. Mixtures are not excluded: neither a smooth part of a tenth of the filtered variance nor a part
half a pixel wide, and the filter
takes most of a shape wider than about 5 pixels out of the map, so the test says nothing on such shapes in the raw slopes.

It is strongest where stars are faint: by quarter of star light the correlation falls from 0.44 to 0.07 on the read square and from 0.64 to 0.06
on the far one. On pixels under the median star light in both sectors, with row and column medians taken out, the slopes correlate at 0.78 and
0.47 and scatter by 0.23 to 0.32 percent of the light. The column medians correlate at 0.92 and 0.18. On the read square a part of that is a
gradient across the square: less a parabola in the column it is 0.60.

**Hypothesis:** pixel response errors of a few parts in a thousand, left by the flat field, make the returning part. Any other effect fixed to single
pixels, such as a nonlinear response, reads the same here. A third sector on these
pixels would refute it if its slope map, on faint pixels, does not correlate with both of these. That a flat field leaves a remainder is expected; no source for its size
on this CCD was read. What the study adds is its share of the after-gap pattern.

## The first tile of sector 59 was cut one column away

The run took its tile centers from a full frame and got tile 0 one column to the left of the tiles of the first study, which moves the WCS of
the square by up to 0.0034 pixels ([record](plant-before-subtraction-results.md)). With tile 0 at its first place the verdicts stay and
the shared fractions move by 0.0003 or less ([sensitivity.json](after-gap-second-sector/sensitivity.json)).
This check came after the verdict and has no planted control of its own. The verdict above is that of the run as registered.

SS-6 is read from the tiles of the first study. The amplitudes from the shifted tile (`weights-read.npz`) miss the retained ones by up to
3.06 e/s, so they fail the rerun control of that rule; those of the first tile meet them within 0.00001 e/s. SS-5 compares the retained tracks with
places taken through the WCS of the shifted tile, off by up to 0.0034 pixels.

## Limits

- Two sectors, one CCD, two squares 160 columns and 20 rows apart. The far square and the read square do not overlap.
- Sector 67 was chosen for its bright background. The response is taken as linear between the two levels.
- The fit assumes one level per bin for the whole square.
- A planted pattern of 1 percent is several times the size found here, so the controls show the method works and do not measure its limit.

## Record

[verdict.json](after-gap-second-sector/verdict.json) was written by the script as committed before the run; the commands `explore`, `margins` and
`weights` were added after it. The records replay from the retained maps
under Python 3.14.10, NumPy 2.6.0, SciPy 1.18.1; under another BLAS one star light ratio of `sensitivity.json` moves by one in its last digit:

```sh
cd docs/evidence/tess-tglc-star-model
R=after-gap-second-sector; S=after_gap_second_sector.py
M="$R/maps-read-59.npz $R/maps-read-67.npz $R/maps-far-59.npz $R/maps-far-67.npz"
"$PYTHON" -B $S --self-test
"$PYTHON" -B $S verdict $M --tracks $R/parked-read-67.npz $R/parked-far-67.npz --check $R/verdict.json
"$PYTHON" -B $S explore $M --check $R/explore.json
"$PYTHON" -B $S margins $M $R/plant0-read-59.npz $R/plant15-read-67.npz $R/plant0-far-59.npz $R/plant15-far-67.npz --check $R/margins.json
"$PYTHON" -B $S weights $R/weights-read-original.npz --check $R/weights.json
"$PYTHON" -B $S verdict $R/maps-read-59-original.npz $R/maps-read-67.npz $R/maps-far-59-original.npz $R/maps-far-67.npz --check $R/sensitivity.json
P="$R/plant0-read-59.npz $R/plant0-read-67.npz $R/plant0-far-59.npz $R/plant0-far-67.npz"
"$PYTHON" -B $S verdict $P --check $R/control-planted.json
"$PYTHON" -B $S verdict $R/plant0-read-59.npz $R/plant15-read-67.npz $R/plant0-far-59.npz $R/plant15-far-67.npz --check $R/control-moved.json
```

[inputs.tsv](after-gap-second-sector/inputs.tsv) gives the digests of the tiles, cones and ephemerides. The maps were made on 2026-12-31 from
04:41Z to 07:47Z, those with tile 0 at its first place from 10:24Z to 10:51Z.
