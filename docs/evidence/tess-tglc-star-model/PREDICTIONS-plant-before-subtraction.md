# Predictions: a source planted before the star subtraction, sector 59

Written before [the script](plant_before_subtraction.py) runs on any field. The comparison of the bin error rules
([result](bin-error-scaling-results.md)) plants its source after the star model has been subtracted, so the source never
meets the star model. Here the same source enters the bin frames first.

## Material and rule

The far field of sector 59, camera 1, CCD 4, square (1103, 1342), with its 84 offset tracks and its orbit gap. A source of constant
flux with the kernel of the fit lies on each offset track, four tracks to a cube, 16 rows or more apart. The star model, its mask and
the ePSF grid are made again from the planted frames. Fluxes: 0.91 e/s, the one of the published plant, and 9.1 e/s.

Three rules score each track: "none", plain formal errors; "drop", without the ten bins after the gap; "scaled", each bin's error raised
to the scatter of the offset tracks on the other side of the path. The factors come from the frames without a source.

- **Recovered fraction:** the flux of the planted track less that of the bare track, over the planted flux.
- **S/N over scatter:** the median S/N that the source adds, over the offset scatter of the bare S/N.
- **Verdict:** "scaled is best" if its log ratio over "none" and over "drop" each passes two jackknife errors (blocks of 12 tracks) at 0.91
  e/s; else "undecided", with the leader named. The calibration of that error is not known for this field, and on three others it was
  1.29 to 1.60 times too large.

## Seen before this page

The published plant after the subtraction, from the retained `strap-or-scatter/remedies-far1.npz`: recovered fraction 1.00 under every rule,
and S/N over scatter 3.17 for "none", 6.72 for "drop" and 8.69 for "scaled", on the 170 bins that the real track also holds. Nothing planted
before the subtraction has been read.

## Predictions

| Id | Prediction | What counts against it |
|---|---|---|
| PB-0 | Control: the bare table and the plant after the subtraction reproduce the retained ones within 0.01 formal errors, on the same bins | any departure; no verdict is read then |
| PB-1 | The star model takes at most 10 percent: the median recovered fraction lies between 0.90 and 1.00 under each rule | a value outside |
| PB-2 | The rules agree on the recovered fraction within 0.03 | a larger difference |
| PB-3 | The order of S/N over scatter is scaled, drop, none, and "scaled" wins over "none" by the rule of two errors | another order, or no win |
| PB-4 | "scaled" over "drop" reads "tie", so the verdict is "undecided, scaled leads" | "wins" or "loses" |
| PB-5 | The recovered fraction at 9.1 e/s lies within 0.02 of that at 0.91 e/s | a larger difference: the star model is not linear in the source |

## Limits fixed beforehand

One field, one gap, one kernel. The source sits at the place of the bin and is not smeared over its three hours. A loss on a bright star's
wing is averaged with the rest of a track.
