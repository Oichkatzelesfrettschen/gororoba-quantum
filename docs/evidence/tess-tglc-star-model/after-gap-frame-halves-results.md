# The scatter after the gap of sector 59: a pattern of the pixels that scales with the background, and some noise

[Predictions](PREDICTIONS-after-gap-frame-halves.md), [script](after_gap_frame_halves.py), records under
[after-gap-frame-halves/](after-gap-frame-halves/). Evidence class: measured, sector 59, camera 1, CCD 4. The predictions
and the script are fixed at commit bd64ae0d1, before any tile was read for this question.

Over the ten bins after the gap, 89 to 95 percent of the variance of the offset tracks in a half bin comes back in
disjoint cadences of the same bin (74 to 98 percent in single bins). The shared part is fixed to the detector pixels and
grows with the background level. The part that does not come back is still 1.5 to 35 times the formal variance. The formal error therefore lacks
two things: most of it is image structure, and a smaller part is noise.

## Verdicts

| Prediction | Value | Verdict |
|---|---|---|
| FH-1: "structure" on both splits and squares, pooled share 0.9 or more | far field, time split: 6 bins of 10 at 0.8 or more; far field pooled 0.894 and 0.889 | **fails** |
| FH-2: shared variance 30 or more times the formal one in bins 0 to 2 | 64 to 599 | holds |
| FH-3: pooled share of bins 20 to 49 between 0.2 and 0.8 | 0.314 to 0.395 | holds |
| FH-4: the two splits differ by 0.1 or less in pooled share | 0.011 and 0.005 | holds |
| FH-5: "follows the level" on the parked reading, with no larger residual than on the path | level share 0.94 to 0.95; residual 0.09 to 0.15 against 0.23 to 0.29 | holds |
| FH-6: "tied to pixels" on both squares and splits | mean correlation at moves of 15 and 25 columns -0.01 to 0.15 | holds |
| FH-7: a star of G 11 or brighter within 5 rows of offsets -19 to -11 of field 2 | G 9.54 at -12.2 rows and G 10.02 at -16.5 rows | holds |

By the registered rule the interleaved split reads "structure", the time split "both", and the whole "both".

## Shares

The share is S / (S + N) for one half of a bin. A full bin averages the noise of both halves.

| Square | Split | Pooled share, bins 0-9 | Bins at 0.8 or more | Pooled share, bins 20-49 |
|---|---|---|---|---|
| Read | interleaved | 0.948 +- 0.014 | 10 of 10 | 0.386 +- 0.050 |
| Read | time | 0.937 +- 0.035 | 10 of 10 | 0.314 +- 0.070 |
| Far | interleaved | 0.894 +- 0.039 | 8 of 10 | 0.395 +- 0.062 |
| Far | time | 0.889 +- 0.043 | 6 of 10 | 0.325 +- 0.041 |

The four bins of the far field under 0.8 on the time split hold 0.74 to 0.79, with errors of a bin near 0.1. The failure
of FH-1 is a miss of the threshold and no sign of a noise-dominated bin: no bin of the window reads 0.2 or less.

The noise of a half, over the formal variance of a half, falls from 14 to 35 in bin 0 to 1.5 to 3.3 in bin 9. Its median
over bins 20 to 49 is 0.3 to 0.6. A formal error that is too large at low background is too small at high background.

## What this says of the cause

- **Excluded:** noise that is independent between cadences as the main cause, in each of the ten bins on both squares.
- **Excluded:** a pattern of whole rows, and a term that does not change with the level.
- **Left open:** a response error of the pixels, a residual of the star model that grows with the level, and a background
  shape at the scale of a pixel. All three are fixed to the pixels and follow the level. The synthetic field of the
  predictions shows that the star model alone can leave such a pattern, with a pooled share of 0.35.
- **Field 2:** the nine offset tracks with scores of +274 to +694 lie on a pair of stars of G 9.5 and 10.0, so their
  scores come from star residuals. Field 2 reads no evidence for or against a strap.

Scaling each bin's error by the offset tracks lowers the weight of the pattern and subtracts nothing. The shared part is
what a subtraction could remove: at most 0.89 to 0.95 of the variance of a half in this window.

**Falsifier of the reading:** a cube of another field on the same columns after the same gap whose shared pattern, on
the parked reading, does not correlate with the one here. A response error of the pixels predicts that it does; a star
residual predicts that it does not. That test parts the first two open causes and needs a second field on these columns.

## Limits

- One gap, one sector, one CCD. The 84 tracks lie 0.98 rows apart under 11-row patches, so the errors are coarse.
- One track holds a fifth or more of the classical covariance in five of the ten bins. The shares use the median
  absolute deviation, which one track cannot lead.
- On the read square 58 of the 84 tracks have a fit in every bin and reading. All its values above use those 58; the far
  field uses 84.
- The two halves share the hours of their background bins, so structure fixed inside those hours counts as shared.
- The column moves have errors of 0.1 to 0.6 each. They exclude a mean of 0.5 and measure no profile.

## Record

[halves-read.npz](after-gap-frame-halves/halves-read.npz) and [halves-far1.npz](after-gap-frame-halves/halves-far1.npz)
hold the amplitudes, variances, levels and cadence counts of each half. The verdict replays from them alone:

```sh
cd docs/evidence/tess-tglc-star-model
"$PYTHON" -B after_gap_frame_halves.py --self-test
"$PYTHON" -B after_gap_frame_halves.py verdict after-gap-frame-halves/halves-read.npz \
  after-gap-frame-halves/halves-far1.npz --check after-gap-frame-halves/verdict.json
```

[inputs.tsv](after-gap-frame-halves/inputs.tsv) gives the digests of the tiles. The read square was measured on the
compute workstation. The far field and the star list were measured on a second x86-64 host under the same pinned
interpreter, from tiles fetched again from TESScut on 2026-12-30: an archive names the time of its request, so its
digest differs from that of the first fetch. Tile 0 of both fetches holds equal pixels in all 11,142 cadences; the other
tiles were not compared. [stars-field2.json](after-gap-frame-halves/stars-field2.json) needs the tiles of field 2.
