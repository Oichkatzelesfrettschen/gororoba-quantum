# A source planted before the star subtraction, sector 59: record of the runs

The predictions and the rule are those of [PREDICTIONS-plant-before-subtraction.md](PREDICTIONS-plant-before-subtraction.md).

## The first run fails its control, and no verdict is read

The run of 2026-12-31T08:00Z to 09:55Z fails PB-0. The bare table departs from the retained one by up to 3.07 formal errors, on the
same bins, where 0.01 is allowed; the median departure is 0.012. Its frames planted before the subtraction were not read.

**Cause: the first of the four tiles was cut one column away.** The run took its tile centers from the WCS of one full frame, the
retained run from a probe cutout. The centers differ by under one arcsecond. `read_field` takes the WCS of the square from tile 0
alone. On the far field tile 0 starts at column 1099, and at 1100 in the cutout that replays the retained table. On the read square, where the
original tile survives, it starts at 939 in place of 940, and the two WCS place the same pixels up to 0.0034 pixels apart. Bin times and
median levels are equal in both.

| Change to the inputs of the far field | Largest departure, formal errors |
|---|---|
| none | 3.0657 |
| star cone about the center of the probe plan | 3.0657 |
| the same, and tile 0 cut at the center of the probe plan | 0.000004 |

The star cone was the first suspect and is refuted: another cone leaves the departure as it was to the last digit.

## What the second run changes

Written 2026-12-31T10:11:49Z, before the second run starts. The folder takes its plan and cone from `tno2_forced_recovery.plan` on the retained
ephemeris, and its tile 0 from that plan. The other three tiles, the script, the predictions and every threshold stay. PB-0 is read first again.
