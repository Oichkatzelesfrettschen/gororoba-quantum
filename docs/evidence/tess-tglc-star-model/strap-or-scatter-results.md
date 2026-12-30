# After the gap of sector 59: a signed strap profile, and a scatter 3 to 85 times the formal error

[Predictions](PREDICTIONS-strap-or-scatter.md), [script](strap_or_scatter.py), records under
[strap-or-scatter/](strap-or-scatter/). Evidence class: measured, sector 59, camera 1, CCD 4, on the compute
workstation under the pinned interpreter. Each prediction was pushed before the pixels it names were read. SS-1 to SS-5
and RM-1, RM-2 came before any read; RM-3 followed the control on the read square, SS-6 preceded fields 1 and 2, SS-7
followed them, and RM-4 and SS-8 followed field 3 and a review. That
last addition to the predictions calls the scatter of the offset tracks an understated error; what is tested is the ratio
of the two, and its cause is open.

## Verdicts

| Prediction | Field | Value | Verdict |
|---|---|---|---|
| SS-1: the listed columns stand 0.02 to 0.15 of the level above their neighbors | 1 | 0.072 to 0.078 in the 11 bins of level 50 or more | holds |
| SS-2: the window score far from the strap group is 0.2 or less of the score at the path | 1 | 0.033 below, 0.031 above (score at the path -55.2) | holds: "band" |
| SS-3: the largest score lies on the strap group | 1 | 322.7, window on columns 971.6 to 975.3, group 973 to 982 | holds |
| SS-4: the equal-weight amplitudes of a track add to zero over the scan | 1 | mean over largest -0.0004 | holds, a weak test |
| SS-5: a field 52 columns from every listed column has an offset median under 3 | far | -0.55 at a level of 1060 | holds |
| SS-6: below another strap group the offset median is -3 or lower and the scan reads "band" | 2 | median +2.50; "mixed"; largest score on the group | **fails** |
| SS-7: a strap group carries one profile of the bias | 3 | correlation with field 1 0.989, 0.741 at most with the groups apart; slope 1.12 | holds |
| SS-8: the scatter over the formal error is 3 or more in each of the ten bins, 0.9 to 1.1 elsewhere | 4 | 3.13 to 23.6; 0.99 | holds, narrowly |
| RM-1: a median per column removes the bias | 3 | -16.71 to 0.52 | holds |
| RM-2: that median keeps 0.9 of a planted source | 3 | 0.960 of its S/N, 0.974 of its flux | holds |
| RM-3: without the ten bins the scatter is half or less of that | 3 | median -0.22, scatter 2.72 against 9.44, 0.964 of the S/N | holds |
| RM-4: errors scaled by the offset tracks set the source apart by more than the drop does | 4 | 8.61 offset scatters; "drop" 7.38, no remedy 1.32; median -0.03 | holds |

Field 3 also reads "band" (far shares 0.034 and 0.025, largest score 366.5 on its group). Field 4 lies below a fourth
strap group and passes the screen with -16.08; RM-1 to RM-3 hold on it too, outside their test.

## Two effects

- **The straps give a signed profile over the columns.** In one square, on the same rows and frames, the window
  score is -55 beside the strap group and +323 on it, and its median is within 2 of zero 15 columns or more away.
  The far field has the raw level of field 1 (1060 against 1020) and an offset median of zero within its scatter; its ten bin medians are all negative, -0.5
  to -3.6, against -1.4 to -44.2 in field 3. Light over this part of the CCD
  predicts a bias there too.
- **The offset tracks scatter 3 to 85 times their formal error after the gap, over the whole area.** This holds in all five
  squares and 52 columns from every strap as well (3.8 to 15), and SS-8 predicted it for field 4. In the other bins the
  ratio is 0.98 to 1.04. The fit still gives the ten bins 0.06 to 0.10 of the weight, as if they were quiet. The ratio
  does not say whether the formal error is too small or the rows carry real structure.
- **The sign beside a strap comes from the free level of the fit.** The level makes the weights of a patch add to
  zero, so they are negative at its edge. A strap at the edge lowers the amplitude and a strap at the center raises
  it. That also makes the equal-weight amplitudes of a pattern of columns add to zero over the scan. SS-4 tests this
  weakly: the far positions of field 1 alone pass it (-0.016), and so does the scan with a constant of -50 added
  (-0.051). The identity asks for whole patches and a pattern of columns alone; stars leave
  single tracks off zero. Over the score at the path in place of the largest, the mean is -0.001, -0.18 and -0.03 in fields
  1, 2 and 3.
- **Three strap groups, one profile.** The scans of fields 1, 2 and 3, laid over each other by the distance to the
  first strap column, agree in two peaks and the troughs beside them. The rule of SS-7 was chosen on fields 1 and 2
  (0.976, slope 0.95) and tested on field 3. A defect of columns 973 to 982 is excluded as the one cause. The bound
  of 0.9 also admits a single broad hump, so the three pairs rest on the 0.989 and not on the verdict. The rule compares scans
  laid 20 columns or more apart; it sets no bound at smaller moves.
- **The strap does not fix the sign of a field.** Field 2 has the strap profile and a median of +2.50 with a scatter
  of 36.8. SS-6 took the strap as the only cause at the path, and that is wrong.

A whole-column move keeps the rows, the frames and the subpixel phase. It changes the stars under the patch, the
variance (by a factor of 2.5 to 5 across a scan) and, in field 3, drops 94 of the window values of six tracks. The 84
tracks span about one column in each bin, not the 0.4 the prediction states.

## The remedies

Each cell gives the offset median, the scatter of the 84 offset tracks in brackets, and the S/N of the planted source
over that scatter.

| Variant | Read square | Far field | Field 2 | Field 3 | Field 4 |
|---|---|---|---|---|---|
| none | -13.11 (13.42) 1.10 | -0.55 (5.21) 3.17 | 2.50 (36.83) 0.40 | -16.71 (12.13) 1.29 | -16.08 (11.68) 1.32 |
| columns | -0.92 (9.06) 1.66 | 1.33 (4.18) 3.76 | -1.94 (46.45) 0.30 | 0.52 (9.44) 1.59 | 1.52 (5.69) 2.74 |
| mask | -11.26 (12.25) 1.18 | -0.55 (5.21) 3.17 | 6.70 (41.89) 0.34 | -14.34 (10.78) 1.43 | -12.11 (9.97) 1.51 |
| drop | 0.80 (2.93) 4.83 | 0.13 (2.38) 6.72 | 1.74 (4.50) 3.17 | -0.22 (2.72) 5.52 | -0.12 (2.00) 7.38 |
| scaled | 0.85 (1.95) 6.24 | 0.14 (1.64) 8.69 | 0.74 (1.80) 6.71 | -0.06 (1.65) 7.98 | -0.03 (1.49) 8.61 |

Field 3 is the test of RM-1 to RM-3 and field 4 that of RM-4; the other columns carry no verdict. Fields 3 and 4 are
chosen or reported by a bias of 3 or more, which favors fields where the strap leads. Field 2, which misses the
screen, is the check on that: there "columns" makes the scatter worse, and "drop" and "scaled" still help.

- **Scale each bin's error by what the offset tracks show.** A track above the path takes its ratios from the tracks
  below it, and the reverse, so no track sets its own weight. The rule needs no window, and it is the best of the
  five in every square. By the formal errors it costs the source 0.14 to 0.18 of its S/N (12.8 against 14.8 under
  "drop" in field 4): its gain is all in the scatter that a source has to stand out from. That scatter is measured
  on tracks that did not set the weights. This is the known device of rescaled errors, and it lowers the weight of
  the structure without modeling it.
- **Leaving out the ten bins is the simple form.** It costs 0.03 to 0.04 of the formal S/N and leaves the other bad
  bins in.
- **A median per column removes the net bias alone**, leaves 0.78 of the scatter in field 3, and takes 0.026
  of the source's flux.
- **A mask of the listed columns leaves 0.86 of the bias in field 3.** In the raw profiles the listed columns stand
  7 to 8 percent above the level, the columns between the pairs 3 to 4 percent, and the first column outside 2 to 3
  percent. The mask leaves those in.

Scaling has two limits. The offset scatter stays at 1.49 to 1.95, so a scaled score is read against the offset
tracks and not as a normal deviate; errors that repeat from bin to bin would add up so. And it lowers the weight of a
bin and subtracts nothing, so a bias that all tracks share without scatter survives it (a test holds this case). The
source is planted after the star subtraction, and every track runs along the rows.

## Exploratory, after the tables were opened

- **The pattern over the tracks repeats from bin to bin.** The rank correlation between two bins over the 84 tracks is 0.84
  to 0.96 one bin apart and 0.05 to 0.72 eight apart after the gap. In the quiet bins 20 to 49 after it, where the ratio is
  near 1, it is 0.42 to 0.58 and -0.02 to 0.04. Those are the baseline, and it is not zero: a track drifts 0.3 columns per
  bin, so neighboring bins read nearly the same pixels, and bins eight apart lie 2.5 columns from each other. hypothesis: the
  scatter after the gap is structure on the rows that grows with the background. An error common to neighboring bins
  would repeat too.
- **The excess comes with the start of each orbit.** Outside the ten bins the ratio passes 1.5 in every square in
  the first bins with a fit (3 to 9 of them), in the bins that follow the window (6 to 11, bins 10 to 14 in all
  five), and in bins 51 and 52 after the gap; a few others differ by square. That is where "scaled" gains on "drop":
  on noise in the window alone the two are equal.
- **2010 WD81 stands out more.** In the read square its own track scores 16.0 with an offset median of -13.1 and a
  scatter of 13.4, which is 2.2 scatters above the offsets. "drop" gives 4.9 and "scaled" 6.9. The body was found in
  these data, so this is no new detection.
- **Field 2 has a source of its own.** Nine neighboring tracks, offsets -19 to -11 rows, score +274 to +694, and the
  far positions of its scan reach 49 in magnitude against 13 in field 1. hypothesis: residual light of a star near
  those rows. Its star list was not searched.
- **Neighboring tracks repeat each other.** They lie 0.98 rows apart. Window scores correlate at 0.71 to 0.95
  between neighbors, 0.29 to 0.88 two apart and -0.01 to 0.66 four apart. The 84 tracks hold far fewer independent
  readings, so a scatter over sqrt(84) understates the error of an offset median.

## Open

- The cause of the scatter: star residuals that grow with the background, the shape of the background, the detector, or an
  error that neighboring bins share. Halves of the frames of each bin, or the residual frames, would part them.
- Other CCDs, sectors and directions of motion: all fields lie on one CCD in one sector and move along the rows.
- The cause of the excess in field 2.
- The retained searches of this sector keep their scores; this record rescores none of them.

## Replay

```sh
cd docs/evidence/tess-tglc-star-model
R=strap-or-scatter
"$PYTHON" -B strap_or_scatter.py --self-test
"$PYTHON" -B strap_or_scatter.py verdict $R/scan-03.npz --check $R/scan-03.json
"$PYTHON" -B strap_or_scatter.py match $R/scan-01.json $R/scan-03.json $R/columns-03.json --check $R/match-01-03.json
"$PYTHON" -B strap_or_scatter.py score $R/remedies-04.npz --check $R/remedies-04.json
"$PYTHON" -B strap_or_scatter.py tracks $R/remedies-04.npz --check $R/tracks-04.json
"$PYTHON" -B strap_or_scatter.py far $R/remedies-far1.npz $R/columns-far1.json --check $R/far1.json
```

A position in a scan record names the first offset track in the first bin; the window reaches 3.8 to 4.0 columns
lower. The tiles stay on the workstation: [inputs.tsv](strap-or-scatter/inputs.tsv) gives the digests of the four
new fields, [inputs.tsv](post-gap-fresh-fields/inputs.tsv) those of field 1. [runs.tsv](strap-or-scatter/runs.tsv) gives the commit and
the UTC times of each run beside those of the commit that holds its prediction. The times come from the job logs of the
workstation, and the retained tables carry none.

## Retrospective check for a common amplitude shift

The five binned tables and the median-centered dispersion estimates were read before this note.
Only the following implementation controls are prospective. For each of the ten bins after the
gap and bins 20 through 49, sort the 84 amplitudes and average the two central values. Do the
same with the absolute standardized residuals. This independent order-statistic calculation
should match the median implementation to absolute tolerance 1e-10 after division by 0.67448975.
Adding 1 to every amplitude at fixed variances should leave each dispersion unchanged within
that tolerance. Replacing every amplitude by 1 should give zero. Withhold the check if any bin
is incomplete or any comparison fails.

All three controls specified in commit 94b3278a3e01 pass. In each bin take the median amplitude
of the 84 unmasked offset tracks, subtract it from each amplitude, divide each absolute
residual by its own formal standard error, then divide the median of those ratios by
0.67448975 (the standard normal upper quartile). Bin zero follows the largest time gap.
These are descriptive scales for correlated tracks. SS-8 uses a different statistic: it divides each amplitude by its own
error before it takes the median, so a common shift does change it where the errors differ between tracks. Per field,
the median over bins 0 to 9 of the largest error over the smallest is 4.45 to 27.96. Subtracting the bin median first leaves
the SS-8 scatter at 6.15 or more in every field.

| Field | SS-8 scatter, median of bins 0-9 | After subtracting the bin median |
|---|---:|---:|
| 2 | 50.601 | 60.511 |
| 3 | 13.102 | 13.910 |
| 4 | 9.515 | 9.953 |
| Far | 6.169 | 6.150 |
| Read | 10.019 | 9.690 |

| Field | Minimum in bins 0-9 | Median | Maximum | Median in bins 20-49 |
|---|---:|---:|---:|---:|
| 2 | 17.582 | 60.650 | 94.665 | 0.840 |
| 3 | 6.811 | 13.883 | 25.487 | 0.917 |
| 4 | 3.129 | 9.968 | 26.349 | 0.840 |
| Far | 3.834 | 6.163 | 14.196 | 1.016 |
| Read | 5.548 | 9.682 | 22.745 | 0.787 |

A common additive shift cancels exactly at fixed variances, so that shift alone
cannot explain the elevated dispersion. It may still contribute to the median.
The far field retains excess dispersion. Background gradients, stellar residuals,
detector structure, correlated errors and inaccurate variances remain possible.
The binned tables cannot separate the frames within a bin or test another sector.
The remedy comparison above remains confined to sector 59, camera 1, CCD 4.

Run in Bash from the repository root with PYTHON set. The offline replay checks the five
retained inputs and all ten score and track records, on Python 3.12.16 with NumPy 2.3.5 and on Python 3.14.7 with NumPy 2.5.4.
The worker count stays at one for the inline function.

```bash
set -e
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
export GOROROBA_WORKERS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export PYTHONPATH="$PWD/gororoba_quantum${PYTHONPATH:+:$PYTHONPATH}"
cd docs/evidence/tess-tglc-star-model
sha256sum -c - <<'HASH'
de31328c8f9f81961318567b128aa4b0ac27a2bd65add3c48ac37f25d2e8de71  strap-or-scatter/remedies-02.npz
4c19cb2865f485e192806783086059e2b215d2d4e03398b9b738bcf76fee4df9  strap-or-scatter/remedies-03.npz
1d9c90a76c2266a7388b73bfb6e631e6c6fd874e59d0c19a064a99e9aaced8b6  strap-or-scatter/remedies-04.npz
8fe324f8b71b1e57434a57f113c974fb220af800f3629780adc5aac495eb3cff  strap-or-scatter/remedies-far1.npz
c923bb1bba3966d488b16b2e13c305aa8b38a7dbc0db6ee01d82120a78f98be3  strap-or-scatter/remedies-read.npz
HASH
for field in 02 03 04 far1 read; do
    p=strap-or-scatter
    "$PYTHON" -B strap_or_scatter.py score "$p/remedies-$field.npz" --check "$p/remedies-$field.json"
    "$PYTHON" -B strap_or_scatter.py tracks "$p/remedies-$field.npz" --check "$p/tracks-$field.json"
done
"$PYTHON" -B - <<'PY'
import numpy as np
from parallel import ordered_map

def middle(x):
    s = np.sort(x, axis=-1)
    return (s[..., 41] + s[..., 42]) / 2

def scale(a, v, center):
    z = abs(a - center(a)[..., None]) / np.sqrt(v)
    return center(z) / 0.67448975

def check(field):
    with np.load("strap-or-scatter/remedies-" + field + ".npz") as data:
        t = data["time"]
        k = np.argmax(np.diff(t)) + 1
        a, v = data["tables"][1:85, 0, 0, k:k+50, :].T
    bins = np.r_[0:10, 20:50]
    a, v = a[bins], v[bins]
    if (a.shape != (40, 84) or not np.isfinite(a).all()
            or not np.isfinite(v).all() or (v <= 0).any()):
        raise ValueError(field)
    def median(x):
        return np.median(x, axis=-1)
    r = scale(a, v, median)
    for other in (scale(a, v, middle), scale(a + 1, v, median)):
        np.testing.assert_allclose(other, r, rtol=0, atol=1e-10)
    np.testing.assert_array_equal(scale(np.ones_like(a), v, median), np.zeros(40))
    s = np.sqrt(v[:10])
    m = median(a[:10])[..., None]
    ss8 = [1.4826 * median(abs(z - median(z)[..., None])) for z in (a[:10] / s, (a[:10] - m) / s)]
    ratio = np.median(s.max(axis=-1) / s.min(axis=-1))
    return field, np.round([r[:10].min(), np.median(r[:10]), r[:10].max(),
                           np.median(r[10:]), *np.median(ss8, axis=-1), ratio], 3)

for name, result in ordered_map(check, ("02", "03", "04", "far1", "read")):
    print(name, result)
PY
```
