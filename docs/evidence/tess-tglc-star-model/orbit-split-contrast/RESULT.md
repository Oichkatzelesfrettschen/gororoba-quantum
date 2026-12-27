# Result: the orbit contrast separates sets of peaks and decides no single peak

Sector 19, 15 by 15 search (V4 background), camera 1 CCD 3, camera 1 CCD 4 and camera 3 CCD 2; for the injections
of camera 1 CCD 4 the 7 by 7 lists, by the amendment. Record and amendment: [PREDICTION.md](PREDICTION.md). Rows of
snr 5.5 or more: [tables/](tables/), `peaks-NAME.tsv`; statistics: [contrast.tsv](tables/contrast.tsv), which
`orbit_contrast.py table tables --check` recomputes. No card and no random input.

Correction of 2026-12-27T12:18Z. The first form of this result read the failed bands as a contrast far from a unit normal
variable. The record had the wrong unit: the robust score of the engine is not a unit normal variable under its
null, and the engine divides it by the spread of its reversed null to print the snr. The ratio of robust score to
snr of a row, 1.28 to 1.41 at the median of a set, is that spread, and it is the unit of the contrast as well. The
scored outcomes below stand as registered; the scaled columns and the reading after them use the corrected unit.

## Registered outcomes

| | Prediction | Measured | Outcome |
|---|---|---|---|
| control | r equals its orbit parts to 0.002 on every row | every row of the four tables | holds |
| C1 | reversed peaks: mean within 0.2, sd 0.85 to 1.15 | mean +0.02, -0.32, -0.34; sd 1.45, 1.52, 1.56 | fails on every CCD |
| C2 | reversed peaks at 77.8 au and more: sd 0.80 to 1.20; 1.3 or more counts against | sd 1.46, 1.57, 1.73 | counts against on every CCD |
| C3 | injection peaks: mean within 0.25, sd 0.85 to 1.20 | mean -0.25, -0.24, -0.63; sd 1.18, 1.24, 1.23 | holds on CCD 3; fails on the other two |
| C4 | reversed against injections, Kolmogorov-Smirnov p above 0.05; under 0.01 counts against | p 0.016, 0.46, 0.009 | fails on CCD 3, holds on CCD 4, counts against on camera 3 |
| C5 | the cut at 2.5 keeps 97 percent of injections and removes 4 percent or fewer reversed peaks; the largest reversed peak passes | keeps 95.7, 95.5, 91.7 percent; removes 7.1, 10.5, 11.6 percent; the largest passes on each CCD | fails in its two shares; R does not move |
| C6 | the four forward peaks above R on camera 3 CCD 2 have a contrast within 2.5, and (213, 1966) within 1.5 | -1.47, +2.28, -0.15, +0.67 | holds |

The order of the CCDs in a cell is camera 1 CCD 3, camera 1 CCD 4 (15 by 15 for the reversed peaks, 7 by 7 for the
injections), camera 3 CCD 2. On the 7 by 7 lists of CCD 4 the reversed peaks give mean -0.31 and sd 1.46 (1.50 at
77.8 au and more).

Three limits of the record:

- **The unit.** C1, C2 and the shares of C5 fail by the unit alone. In the corrected unit the reversed peaks have a
  standard deviation of 1.06, 1.07 and 1.11 (1.07, 1.11 and 1.24 at 77.8 au and more), the cut at 2.5 removes 1.5,
  1.6 and 3.9 percent of them and keeps 99.1, 98.5 and 99.6 percent of the injection peaks.
- **The sign.** The reversed pass runs the bins backwards, so its first orbit is the second orbit of the sector.
  C4 compares the two sets without that flip. The reading below uses e, the excess of the sector's first orbit:
  e = c on the forward and injection passes and e = -c on the reversed pass.
- **C6 could not fail at two peaks.** The orbit scores of the admission table, seen before the record, fix the
  contrasts of (213, 1966) and (1684, 950) at -1.47 and +2.28. C6 was open at the other two peaks alone.

## What the lists show (exploratory, read after the table)

Scaled e, in units of the null spread of each row:

| CCD | reversed peaks: mean, sd | forward peaks: mean, sd | injection peaks: mean, sd |
|---|---|---|---|
| camera 1 CCD 3 | -0.01, 1.06 | -0.01, 1.07 | -0.19, 0.86 |
| camera 1 CCD 4 | +0.22, 1.07 | +0.21, 1.12 | (7 by 7) -0.19, 0.97 |
| camera 3 CCD 2 | +0.25, 1.11 | +0.28, 1.02 | -0.44, 0.86 |

- **The derivation holds to first order.** A reversed or forward peak has a contrast of standard deviation 1.02 to
  1.12, and an injection peak 0.86 to 0.97. The split in time is close to the unit normal variable the record
  derived, once the unit is the engine's.
- **Noise peaks lean to the first orbit on two CCDs.** The reversed and the forward peaks agree in the sector's own
  orbits: +0.22 and +0.21 on camera 1 CCD 4, +0.25 and +0.28 on camera 3 CCD 2, and zero on camera 1 CCD 3. Two
  passes with opposite time order giving one sign point at the data of the first orbit and away from a population
  of sources.
- **Sources lean to the second orbit.** Injections of constant flux read -0.19, -0.19 and -0.44. On camera 3 CCD 2
  the unscaled ratio e / r is -0.043 to -0.054 at each of the four injected distances and -0.031 to -0.062 at each
  of the four fluxes: about a tenth of the flux missing from the first orbit, the same at 33 as at 80 au.
- **Injection peaks are narrower than noise peaks**, 0.86 to 0.97 against 1.02 to 1.12.
- **A one-sided cut has some power and is not registered.** Scaled e above 1.5 holds 8 to 14 percent of the noise
  peaks and 1.6 to 3.5 percent of the injection peaks. The largest reversed peak of each CCD stays under it (0.21,
  -1.35 and 1.28), so R does not move on any of the three; the cut removes the second reversed peak of camera 3 CCD
  2 (1.82). The cut was chosen on these lists and tests nothing on them.

## Mechanism, as a hypothesis with its test

If the noise of the first orbit exceeds the single variance the engine gives a pixel for the whole sector by a
fraction d, and that of the second falls short by d, the contrast and the score of a noise peak correlate, and a
peak of snr q has a mean scaled e of d q. A lean of 0.25 at snr 5.8 needs d of 0.043: a first orbit about 9 percent
above the second in variance, 4 percent in spread. The Huber score clips a source more where the noise is larger,
which gives a source the opposite lean. Both leans then come from one cause, and a variance per pixel and orbit
would remove both. The test that comes first costs no card time: the spread of the stage 3 residual of each pixel
in the two orbits, with the odd and even bins as the control ([PREDICTION.md](PREDICTION.md), second read).

## The forward peak at (213, 1966)

Its scaled e is -1.05: the first orbit is short of its share, on the side where the injections of that CCD lie
(mean -0.44, sd 0.86) and away from the forward noise peaks (mean +0.28, sd 1.02). The two normal densities at
-1.05 stand at about 2 to 1 for the injection side, from sets chosen after the fact and with the peak inside the
forward set. The peak at (1684, 950) reads +1.51, on the noise side at about 1 to 5. Neither ratio decides a peak:
the time split of this sector leaves (213, 1966) open, and the peak needs other data or a statistic that is not a
time split.

## Limits

- Two orbits, peaks of snr 5.5 and more, and lists of 200 peaks a core; the contrast of the bulk of tracks is not
  in the lists.
- The injection peaks are the largest listed peak within 2 px of each place, and 2 to 55 of 256 injections have
  none at 5.5 (two on camera 3 CCD 2, 24 on camera 1 CCD 3, 55 on the 7 by 7 lists of CCD 4).
- Every statement under "What the lists show" was read after the table and names its own test.
