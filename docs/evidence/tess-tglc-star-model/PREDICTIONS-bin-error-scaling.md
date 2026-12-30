# Predictions: per-bin error scaling on three fields outside the CCD that chose it

[strap-or-scatter-results.md](strap-or-scatter-results.md) picks "scaled" (each bin's error raised to the scatter of
the offset tracks on the other side of the path) over "drop" (the ten bins after the gap left out) and no remedy. All
its fields lie on camera 1, CCD 4 of sector 59. [bin_error_scaling.py](bin_error_scaling.py) scores the choice on
three retained gls-gap arrays outside that CCD: 2010 WD81 sector 73 and ED138 sectors 39 and 66. This record is
committed before any scaled or dropped score of the three is computed.

## Statistic

The amplitude of a bin is linear in the pixels, so a source of constant flux F adds F to the amplitude of each bin and
leaves its variance. The inverse-variance S/N of a track is sum(a/var) / sqrt(sum 1/var), so the source adds
F sum(1/var) / sqrt(sum 1/var) = F sqrt(sum 1/var). The contrast of a treatment is this gain, as the median over the
84 offset tracks, over the offset scatter s (1.4826 times the median distance from the median of the offset S/N):
C = F sqrt(sum 1/var) / s. The ratio of C between two treatments holds neither F nor a planted source. The identity
is exact for a source of the fit's own kernel; it says nothing about the star model.

Check on sector 59 (`bin_error_scaling.py calibrate`, run before this commit): on
[strap-or-scatter/remedies-04.npz](strap-or-scatter/remedies-04.npz) the planted gain over F sqrt(sum 1/var) is 1.000
as a median over tracks under "none", "drop" and "scaled", against a tolerance of 0.90 to 1.05 set before the run, and
the path reproduces the published scatters 11.68, 2.00 and 1.49.

## Treatments

- **none**: every bin with a fit.
- **drop**: the ten bins after every gap longer than 0.5 day left out, gaps and windows as `bin_order.py` finds them.
  A bin that no offset track holds is dropped first, under every treatment, as `bin_order.py` does.
- **scaled**: `strap_or_scatter.scaled`, unchanged.
- **shifted** (control): the factors of "scaled", one vector per side of the path and one for the forward and reverse
  tracks, rolled circularly by half the held bins.

The held bins are 102 (segments of 82 and 20), 137 (71 and 66) and 136 (57 and 79) in sectors 73, 39 and 66, so each
field has one gap between held bins and "drop" removes ten bins. In sector 73 the raw array has a second gap after
five bins that no track holds.

The control has a limit. In ED138 sector 39 the gap is close to mid-sector and the shift is 68 bins: factors of bins 0
to 9 land on bins 68 to 77, seven of which follow the gap, and those of bins 71 to 80 land on bins 2 to 11. Where the
loud bins sit at both the start and the gap, the control keeps part of the gain. The self-test holds this case. In
sector 66 (shift 68, gap at 57) and sector 73 (shift 51, gap at 82) the windows after the gap and at the start do not
land on each other.

## Known before

Published on the pages of this directory, for these three arrays:

| Field | Offset scatter, none | Forward, reverse (calibrated) | Huber offset scatter | Offset scatter of bins away from edges |
|---|---|---|---|---|
| 2010 WD81 sector 73 | 3.851 | 3.65, -0.01 | 2.09 | 1.09 |
| ED138 sector 39 | 2.627 | 11.94, -1.40 | 1.58 | 1.97 |
| ED138 sector 66 | 5.324 | 8.22, 0.69 | 2.57 | 2.23 |

[gls-gap/robust.tsv](gls-gap/robust.tsv) gives the first three columns of numbers and
[bin-order/edges.json](bin-order/edges.json) the last, with the offset variance of edge bins against the rest (17.2
against 1.4, 8.8 against 4.4, 22.9 against 6.6). [bin-order/spent.json](bin-order/spent.json), on the sister runs
without the four-sample rule, puts the ten largest bins of the leading offset component at the sector start in sectors
73 and 39 and at bins 3 to 12 after the gap in sector 66, and gives offset medians of -0.97, -1.37 and -0.71 with the
ten bins after the gap moving them to -1.03, -1.39 and 0.33.
[strap-distance-results.md](strap-distance-results.md) reads a background of 17 at most after the gap of sector 73,
against 1030 in sector 59, and [gls-gap/contrib.txt](gls-gap/contrib.txt) gives post-gap bins of sector 73 0.10 to 0.31
of the median variance.

Read in this session before the commit: the bin times, the finite masks and the segments above; the offset scatter
without a remedy, which reproduces 3.851, 2.627 and 5.324; the sector 59 check; synthetic arrays. No scaled or dropped
score of the three fields is computed.

## Predictions

The low background after the gap of sector 73 suggests little to gain there. The published edge readings point the
other way: its excess sits at the sector start, which "drop" does not reach and "scaled" does. The prediction follows
the edge readings.

Offset scatter:

| Field | none (known) | drop | scaled | shifted |
|---|---|---|---|---|
| 73 | 3.85 | 3.0 to 4.3 | 1.2 to 2.4 | 3.0 to 5.0 |
| 39 | 2.63 | 2.3 to 2.9 | 1.4 to 2.2 | 2.0 to 3.2 |
| 66 | 5.32 | 3.0 to 4.8 | 1.8 to 3.0 | 4.0 to 6.5 |

Contrast over that of "none":

| Field | drop | scaled | shifted |
|---|---|---|---|
| 73 | 0.85 to 1.10 | 1.4 to 2.8 | 0.6 to 1.05 |
| 39 | 0.90 to 1.15 | 1.05 to 1.7 | 0.7 to 1.15 |
| 66 | 1.05 to 1.7 | 1.5 to 2.8 | 0.6 to 1.05 |

The offset median stays under 2 in magnitude in every field and treatment. Field verdicts: sector 73 "best", ED138 39
"tie", ED138 66 "best". Overall: "holds". Each interval and each verdict is scored on its own.

## Uncertainty and verdict rule

Neighboring offset tracks correlate at 0.71 to 0.95, so the error of a log contrast ratio comes from a jackknife over
seven blocks of 12 adjacent offset tracks. Each replicate leaves a block out of the whole computation, factors included,
and takes the ratio inside the replicate. The fourth block holds six tracks on each side of the forward track, so its
tracks are not all adjacent. Seven blocks give a coarse error for a ratio of median-based scales. A ratio "wins" when
its log exceeds two standard errors, "loses" below minus two, and ties between.

- A field reads **loses** when "scaled" loses to "none" or to "drop".
- A field reads **best** when "scaled" wins against "none" and against "shifted" and its contrast is at least that of
  "drop".
- A field reads **tie** otherwise. A tie says that the field does not separate the treatments: it counts neither for
  nor against, and in sector 73 it is what a field with nothing to gain gives.

Scaling **stays the best** when no field loses and two or more read best. It is **refuted** when a field loses, and
**undecided** otherwise. A control that "scaled" does not beat, in a field where "scaled" beats "none", marks the gain
as open to the reading that any down-weighting of that size gives it; in sector 39 the limit above is one such cause.

## Run

```sh
cd docs/evidence/tess-tglc-star-model
R=bin-error-scaling
"$PYTHON" -B bin_error_scaling.py --self-test
"$PYTHON" -B bin_error_scaling.py calibrate --out $R/calibrate.json
for F in tno2-73-gls-gap ed138-39-gls-gap ed138-66-gls-gap; do "$PYTHON" -B bin_error_scaling.py field $F --out $R/$F.json; done
"$PYTHON" -B bin_error_scaling.py overall $R --out $R/overall.json
```

The exploratory rescoring (`rescore`) runs after the verdicts and carries none.

## Correction after the run

2026-12-30. The registered text above stays as committed. Two of its sentences are wrong or too wide. The range 0.71 to
0.95 is that of window scores, not of neighboring offset tracks, which correlate at 0.58 to 0.66. The amplitude is
linear in the flux only at fixed pixel variance and background. The [results](bin-error-scaling-results.md) give both
measurements.
