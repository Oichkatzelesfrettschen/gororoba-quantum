# Erratum: the CCD 3 V4 cube holds 189 time bins, not 140 (written 2026-12-22, after the full T4 result)

The T1 to T4 records take 140 as the bin count of the searched cube. The cube holds 189. PREDICTION-T1-T3.md read 140
from the bins column of [stamps.tsv](../blind-s19-ccd3/V4/shape/stamps.tsv), which counts the bins of each stamp: 304
of its 322 rows read 189 and 2 read 140. Later records carried the number forward. The dated records keep their text.

Evidence: the cube's bin record and mosaic hold 189 bins (1,124 accepted frames), and a rerun of unit 37 unsigned at
core 5,2 on that cube reproduces the retained peak table in core, rank, statistic and value on every row. The pilot and
the cross-card control ran on the same cube.

## What changes

| Statement | At 140 bins (as recorded) | At 189 bins |
|---|---|---|
| Bins without a partner, units 9, 37, 83, 121 | 4, 12, 12, 12 | 3, 3, 61, 61 |
| Supported score images lost at core 5,2 (145 bins have one) | not measured | 0, 3, 45, 45 |
| Units the half rule admits | 127 (1 to 127) | 255 (1 to 255; the smallest live count is 122) |
| Null core maxima of one family per CCD-level test | 8,128: 1/128 per test, 0.0625 over 8 tests | 16,320: 1/256 per test, 0.03125 over 8 tests |
| Nonzero units that keep every bin | 1, 2, 3 | none, since 189 is odd |

- Under the premise that one family is exchangeable, the larger count would meet the 0.05 budget. The full T4 run
  rejects that premise for both families, so the count grants no use.
- The dropped-bin route to lower maxima is stronger than recorded: units 83 and 121 lose 45 of 145 supported images.
  Their unsigned fractions below the reference are 0.786 and 0.732, against 0.714 for unit 9, which loses none, and
  0.625 for unit 37. Unit 9 runs low without losing an image, so lost images alone do not explain the shift.

## What stands

- The 448 scores, the k_c counts, both means (0.714 and 0.723) and both verdicts use no bin count.
- The number of ties that [the reading](AMENDMENT-T4-full-reading.md) asks for is 0 in each family.
- T3: the leakage of a constant source is exactly 0 at 189 bins for every nonzero unit, as at 140 and 128.
- The modeled widths of [PREDICTION-T4-full-2adic.md](PREDICTION-T4-full-2adic.md) (0.87 to 0.93, and 0.999 for unit
  127) come from a run whose bin count that record does not state. They are not recomputed here.

## The stage-order route

[RESULT-T4-full.md](RESULT-T4-full.md) names a second route: the reversed pass reverses the cube before the background
stage, and the shuffles act after it. On cores 0,1 and 5,2 the V4 background of the reversed cube equals the reversed
background of the forward cube bit for bit, in values and in support. The background window depends on |t - t'| alone
and asks the same support of both sides, so reversal exchanges the sides and keeps every median. The reversed pass is
therefore itself a reordering of finished score images, and stage order does not separate it from the shuffles on
these cores. The two still differ in the time axis: the reversed pass evaluates its tracks at mirrored bin times,
while a shuffle keeps the forward times.
