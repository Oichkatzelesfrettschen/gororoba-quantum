# The after-gap offset bias of sector 59 follows the strap columns

[Predictions](PREDICTIONS-strap-or-scatter.md), [script](strap_or_scatter.py), records under
[strap-or-scatter/](strap-or-scatter/). Evidence class: measured, sector 59, camera 1, CCD 4, on the compute
workstation under the pinned interpreter. Every prediction was pushed before the pixels it names were read; the last
two additions followed the control and fields 1 and 2.

## Verdicts

| Prediction | Field | Value | Verdict |
|---|---|---|---|
| SS-1: the listed columns stand 0.02 to 0.15 of the level above their neighbors | 1 | 0.072 to 0.078 in the 11 bins of level 50 or more | holds |
| SS-2: the window score far from the strap group is 0.2 or less of the score at the path | 1 | 0.033 below, 0.031 above (score at the path -55.2) | holds: "band" |
| SS-3: the largest score lies on the strap group | 1 | 322.7 at column 975.3, group 973 to 982 | holds |
| SS-4: the equal-weight amplitudes of a track add to zero over the scan | 1 | mean over largest -0.0004 | holds |
| SS-5: a field 52 columns from every listed column has an offset median under 3 | far | -0.55 at a level of 1060 | holds |
| SS-6: below another strap group the offset median is -3 or lower and the scan reads "band" | 2 | median +2.50; "mixed"; largest score on the group, 302.7 at column 847.4 | **fails** |
| SS-7: a strap group carries one profile of the bias | 3 | correlation with field 1 0.989, 0.741 at most with the groups apart; slope 1.12 | holds |
| RM-1: a median per column removes the bias | 3 | -16.71 to 0.52 | holds |
| RM-2: that median keeps 0.9 of a planted source | 3 | 0.960 of its S/N, 0.974 of its flux | holds |
| RM-3: without the ten bins after the gap the scatter is half or less of that | 3 | median -0.22, scatter 2.72 against 9.44, 0.964 of the S/N | holds |

Field 3 also reads "band" (far shares 0.034 and 0.025, largest score 366.5 at column 1204.4, group 1195 to 1204).

## What the verdicts show

- **The bias follows the listed columns.** One square, the same rows and the same frames give a score of -55 beside the
  strap group, +323 on it, and a median within 2 of zero 15 columns or more away. The far field has the same raw level
  after the gap (1060 against 1020) and no net bias. Light over this part of the CCD, or a variance understated in every
  bin after the gap, predicts a bias at those places too.
- **The sign comes from the free level of the fit.** At equal pixel weights the amplitude is a sum of patch values under
  weights that add to zero. A strap inside the patch and off its center raises the level and lowers the amplitude; a
  strap under the center raises the amplitude. The scan therefore adds to zero, which SS-4 measures.
- **Three strap groups, one profile.** Laid over each other by the distance to the first strap column, the scans of
  fields 1, 2 and 3 show peaks about 2 and 9 columns above it and troughs on both sides. The rule of SS-7 was chosen on
  fields 1 and 2 (0.976, slope 0.95) and tested on field 3 alone. A defect of columns 973 to 982 is excluded as the
  one cause.
- **The strap does not fix the sign of a field's median.** Field 2 has the strap profile and a median of +2.50 with a
  scatter of 36.8. SS-6 took the strap as the only cause at the path, and that is wrong.

## The remedy

| Variant | Read square | Far field | Field 2 | Field 3 | S/N kept, field 3 |
|---|---|---|---|---|---|
| none | -13.11 (13.42) | -0.55 (5.21) | 2.50 (36.83) | -16.71 (12.13) | 1 |
| columns | -0.92 (9.06) | 1.33 (4.18) | -1.94 (46.45) | 0.52 (9.44) | 0.960 |
| drop | 0.80 (2.93) | 0.13 (2.38) | 1.74 (4.50) | -0.22 (2.72) | 0.964 |
| mask | -11.26 (12.25) | -0.55 (5.21) | 6.70 (41.89) | -14.34 (10.78) | 0.987 |

Each cell gives the offset median and, in brackets, the scatter of the 84 offset tracks. Field 3 is the test: field 2
misses the screen of 3, so by the rule it scores no remedy. The other columns are reported and carry no verdict.

- **Leave out the ten bins after the gap.** It is the one variant that lowers both the median and the scatter, in all
  four squares. Its cost follows from the count of bins: 160 of 170 bins of equal weight keep sqrt(160/170) = 0.970 of
  the S/N, and 0.964 is measured.
- **A median per column removes the net bias alone.** It leaves 0.78 of the scatter in field 3 and takes 0.026 of the
  source's flux.
- **Masking the listed columns leaves 0.86 of the bias**, although the listed columns carry it. hypothesis: the band is
  wider than the list, since the read square shows excess two columns beyond it.

The remedy holds for tracks along the rows of this CCD in this sector. A sector whose background after a gap falls more
slowly needs its own count of bins. The planted source meets the remedy and the fit; the star model, which every
variant shares, is not tested.

## Exploratory, after the tables were opened

- **Field 2 has a source of its own.** The first two bins after the gap have medians of -28.7 and -24.6, near those of
  the read square (-35.3 and -33.4); from the fourth bin on they are positive. Nine neighboring tracks, offsets -19 to
  -11 rows, score +274 to +694, and the far positions of its scan reach 49 in magnitude against 13 in field 1. hypothesis:
  residual light of a star near those rows. Its star list was not searched.
- **Neighboring tracks repeat each other.** Offset tracks lie 0.98 rows apart. Window scores of neighbors correlate at
  0.70 to 0.92, two apart at 0.29 to 0.75, four apart at -0.02 to 0.43. The 84 tracks hold far fewer independent
  readings, so a scatter divided by sqrt(84) understates the error of an offset median.

## Open

- What fixes the sign and size in field 2, by its star list and the residual frames of its rows.
- Other CCDs and sectors: the far fields and all three strap groups lie on one CCD in one sector.
- The other retained searches of this sector were scored with the ten bins in; this record rescores none of them.

## Replay

```sh
cd docs/evidence/tess-tglc-star-model
"$PYTHON" -B strap_or_scatter.py --self-test
"$PYTHON" -B strap_or_scatter.py verdict strap-or-scatter/scan-03.npz --check strap-or-scatter/scan-03.json
"$PYTHON" -B strap_or_scatter.py match strap-or-scatter/scan-01.json strap-or-scatter/scan-03.json --check strap-or-scatter/match-01-03.json
"$PYTHON" -B strap_or_scatter.py score strap-or-scatter/remedies-03.npz --check strap-or-scatter/remedies-03.json
"$PYTHON" -B strap_or_scatter.py tracks strap-or-scatter/remedies-02.npz --check strap-or-scatter/tracks-02.json
"$PYTHON" -B strap_or_scatter.py far strap-or-scatter/remedies-far1.npz strap-or-scatter/columns-far1.json --check strap-or-scatter/far1.json
```

The verdict records written on the workstation are reproduced byte for byte on a second host. The tiles stay on the
workstation: [inputs.tsv](strap-or-scatter/inputs.tsv) gives the digests of the three new fields, and
[inputs.tsv](post-gap-fresh-fields/inputs.tsv) those of field 1. A field took 2 to 5 minutes for the scan and about 5
for the remedies on 8 workers. The scans and tables of all fields ran at commit 8446f2d21, and SS-7 is scored by
0d3c81ff8 from them.
