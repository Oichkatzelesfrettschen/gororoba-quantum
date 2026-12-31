# The scatter after the gap of sector 59: a pattern of the pixels that scales with the background, and some noise

[Predictions](PREDICTIONS-after-gap-frame-halves.md), [script](after_gap_frame_halves.py), records under
[after-gap-frame-halves/](after-gap-frame-halves/). Evidence class: measured, sector 59, camera 1, CCD 4. The predictions
and the script are fixed at commit bd64ae0d1, before any tile was read for this question. The test of the pixel weights
and the exploratory section followed the first review; the prediction of the test is commit bc6e342c1, pushed before
any equal-weight amplitude was read.

Over the ten bins after the gap, 89 to 95 percent of the variance of the offset tracks in a half bin comes back in
disjoint cadences of the same bin (74 to 98 percent in single bins). The shared part is local on the
detector: moves of 15 and 25 columns lose it, so it is no pattern of whole rows. It grows with the background level. The part that does not come back is still 1.5 to 35 times the formal variance. The formal error therefore lacks
two things: most of it is image structure, and a smaller part is noise.

## Verdicts

| Prediction | Value | Verdict |
|---|---|---|
| FH-1: "structure" on both splits and squares, pooled share 0.9 or more | far field, time split: 6 bins of 10 at 0.8 or more; far field pooled 0.894 and 0.889 | **fails** |
| FH-2: shared variance 30 or more times the formal one in bins 0 to 2 | 64 to 599 | holds |
| FH-3: pooled share of bins 20 to 49 between 0.2 and 0.8 | 0.314 to 0.395 | holds |
| FH-4: the two splits differ by 0.1 or less in pooled share | 0.011 and 0.005 | holds |
| FH-5: "follows the level" on the parked reading, with no larger residual than on the path | level share 0.94 to 0.95; residual 0.09 to 0.15 against 0.23 to 0.29. This fit also accepts a constant step, so bins 0 to 9 alone are read below: level share 0.86 to 0.92 | holds |
| FH-6: "tied to pixels" on both squares and splits | mean correlation at moves of 15 and 25 columns -0.01 to 0.16 (far field by time 0.16 +- 0.17), jackknife errors 0.15 to 0.18 | holds |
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

## The pixel weights do not make the scatter

`strap_or_scatter.bin_fit` returns the amplitude at equal pixel weights beside the GLS one. The
[registered test](PREDICTIONS-after-gap-frame-halves.md) compares the shared variance S of the two over bins 0 to 9, on
the far field and on field 2 ([weights.json](after-gap-frame-halves/weights.json)).

| Field | Split | Bins with equal over GLS S of 0.5 or more | Pooled ratio | Equal-weight pooled share | Correlation of the two patterns |
|---|---|---|---|---|---|
| Far | interleaved | 10 of 10 | 1.33 +- 0.23 | 0.956 | 0.95 |
| Far | time | 10 of 10 | 1.44 +- 0.32 | 0.941 | 0.97 |
| Field 2 | interleaved | 10 of 10 | 1.8 +- 1.4 | 0.999 | 0.88 |
| Field 2 | time | 10 of 10 | 1.8 +- 1.3 | 0.995 | 0.91 |

Both fields and splits read "the weights do not", as predicted. No bin of either field has a ratio at or under 0.25.
The GLS amplitudes of the far field's rerun equal the committed ones exactly.

Equal weights raise the scatter: the pooled shared part and the pooled share are both larger than under GLS on both
fields. The GLS weights reduce this pattern and do not remove it.

The errors of the pooled ratio of field 2 are as large as the excess over 1, so its verdict rests on the bins, the
lowest at 0.62. Without the 17 offsets -24 to -6, beside its two bright stars, it reads the same, with a pooled ratio of
2.5 +- 1.0 and no bin under 1.1 (exploratory).

The read square is not on the host that ran the test, so it has no equal-weight amplitudes. The retained full-bin scans
of fields 1, 2 and 3 give median ratios of squared scatter, equal over GLS, of 0.94, 0.85 and 1.9, with 9, 10 and 10
bins of 10 at 0.5 or more. These scans mix the shared part with half the noise and are no part of the verdict. The run
took 2026-12-30T22:02:26Z to 22:37:41Z for the far field and to 22:54:16Z for field 2.

## What this says of the cause

- **Excluded:** noise that is independent between cadences as the main cause, in each of the ten bins on the read
  square and the far field.
- **Excluded:** a pattern of whole rows as the main cause, and a term that does not change with the level as the main
  cause.
- **Excluded:** the uneven pixel weights as the main source of the scatter, on the far field and field 2. A column
  pattern, or a background smooth over 16 pixels or more, that scatters the tracks through those weights alone is therefore not
  the main cause there. The read square is not tested.
- **Not excluded by that test:** a background smooth over 3 to 12 pixels. Planted on the synthetic field it scatters
  the tracks at equal weights too, with pooled ratios of 0.56 to 0.59, 0.60 and 0.40 to 0.44 at 3, 6 and 12 pixels
  against 0.13 to 0.17 at 16, 20 and 24 (exploratory). The fields read 1.3 to 1.8, above every planted background, but the plants do not have their weights.
- **Left open:** a response error of the pixels, a residual of the star model that grows with the level, and a background
  shape finer than the patch or up to about 12 pixels wide. All three are local on the detector and follow the level. The path drifts 3 columns over the window, so the halves of
  one bin do not show that the pattern keeps its pixels from bin to bin. Noise
  that stays correlated for longer than a half bin, and structure of the inputs that both halves share (Limits), would
  also count as shared. The synthetic field of the
  predictions shows that the star model alone can leave such a pattern, with a pooled share of 0.35. The test does not
  say why the read square shares more than the far field.
- **Field 2:** two stars of G 9.5 and 10.0 coincide with the nine offset tracks with scores of +274 to +694. The
  retained scans of fields 1 and 2, laid over each other by strap column, correlate at 0.976 with a slope of 0.95
  ([match-01-02.json](strap-or-scatter/match-01-02.json)).

## Added after the first review, exploratory

[window.json](after-gap-frame-halves/window.json) replays from the two retained halves. The registered fit spans bins 0
to 9 and 20 to 49, and the 30 quiet bins anchor its constant, so it also reads "follows the level" for a made-up pattern
that is constant over bins 0 to 9 and absent after. A linear rise over those bins reads a level share of 0.98 in the registered fit, and
"neither" for its residual. On bins 0 to 9 alone the step reads "constant" and the rise "both terms". On bins 0 to 9 alone, parked, over both squares and splits:

- the fit reads a level share of 0.86 to 0.92 and leaves 0.07 to 0.14 of the shared variance;
- a constant alone leaves 0.20 to 0.32;
- the square root of the shared variance of a bin correlates with its level at 0.93 to 0.96.

A made-up pattern that follows the level leaves 0.18 under a constant alone. The self-test holds a constant step, which
a constant alone leaves nothing of, and a rising ramp, whose correlation is -0.98. On the path, bins 0 to 9 alone read
"both terms" on both squares and splits, with a level share of 0.67 to 0.68 and 0.49 to 0.67 left by a constant.

Two readings of the retained arrays have no test yet:

- The constant term of the level fit is mostly -b times the level of the background bins. Adding b times the baseline
  median of the level lowers its shared variance, parked, from 11.8 to 12.3 down to 0.2 on the read square and from 3.9
  to 4.3 down to 0.1 on the far field; on the path from 12.4 to 13.7 down to 0.4 to 0.5 and from 3.0 to 3.5 down to
  0.2. A fit over another gap with a different background level that leaves a shared constant of a comparable size would
  refute it.
- The noise of a half over bins 0 to 9 follows the level over the cadences of a half, at a correlation of 0.88 to 0.97.
  The reading that it is photon noise is refuted if it exceeds the photon variance of the patch amplitude, not computed
  here, twice over. In bins 20 to 49 the interleaved split shares 0.07 more than the time split, on both squares; drift
  inside a bin would do that, and it is refuted if random half splits keep the difference from the time split.

Scaling each bin's error by the offset tracks lowers the weight of the pattern and subtracts nothing. The shared part is
what a subtraction could remove: at most 0.89 to 0.95 of the variance of a half in this window.

**Falsifier of the reading:** a cube on the same physical pixels, camera 1 and CCD 4 at these rows and columns, after an
orbit gap of another sector, with other stars. A response error of the pixels predicts that its shared pattern, on the
parked reading, correlates with the one here. A star residual predicts that it does not. A second field of this sector
tests less: it holds other pixels, so it can show a response common to a whole column and cannot exclude one that
differs from pixel to pixel. The background shape needs a control of its own in either case.

## Limits

- One gap, one sector, one CCD. The 84 tracks lie 0.98 rows apart under 11-row patches, so the errors are coarse.
- One track holds a fifth or more of the sum of squares of a + b in five of the ten bins. The shares use the median
  absolute deviation, which one track cannot lead.
- On the read square 58 of the 84 tracks have a fit in every bin and reading. All its values above use those 58; the far
  field uses 84. The 26 tracks left out, 11 to 36, miss only values of three column moves (-5, -2 and +25).
  Their path and parked readings are complete. With all 84
  tracks of the path and parked readings the read square has a pooled share of 0.930 interleaved and 0.917 by time, 9
  and 10 bins of 10 at 0.8 or more, and bin 0 noise 37.0 and 53.1 times the formal variance (exploratory).
- The jackknife blocks count tracks after that selection. On the read square they are unequal, four of 12 and one of
  10, and the first spans the 26 tracks left out. Its errors are coarser for that.
- The halves share the saturation and bleed mask of the full bins (`data["mask"]`), `full.mask`, the median ePSF grid
  the path, the bin times and the background hours: each half takes its own cadences of the background bins, within the same three hours.
  Structure that any of these fixes counts as shared.
- The column moves have errors of 0.06 to 0.58 each. They exclude a mean of 0.5 and measure no profile.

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

[weights-far1.npz](after-gap-frame-halves/weights-far1.npz) and [weights-f02.npz](after-gap-frame-halves/weights-f02.npz)
hold the GLS and equal-weight amplitudes of each half, measured on the second host from tiles whose digests equal those of
[inputs.tsv](after-gap-frame-halves/inputs.tsv). The two added records replay from
retained arrays:

```sh
cd docs/evidence/tess-tglc-star-model
"$PYTHON" -B after_gap_frame_halves.py window after-gap-frame-halves/halves-read.npz \
  after-gap-frame-halves/halves-far1.npz --check after-gap-frame-halves/window.json
"$PYTHON" -B after_gap_frame_halves.py weigh after-gap-frame-halves/weights-far1.npz \
  after-gap-frame-halves/weights-f02.npz --check after-gap-frame-halves/weights.json
```
