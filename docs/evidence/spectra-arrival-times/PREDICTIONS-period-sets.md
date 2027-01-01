# Predictions: which periods the arrival times leave open

Recorded on 2027-01-01 UTC, before any pulsar of the fresh set was scanned.

## Why the first scan named wrong periods

Exploratory, on the pulsars already read. Three causes, one mechanism: over a short span a 300-day sinusoid looks like an annual one and a trend. The two differ by one cycle in 4.6 years, so a record shorter
than that cannot hold them apart, and the timing model takes out most of both.

- **J1745+1017 (4.55 years):** the floor of 0.1 percent refused every period from 262 to 332 days, so the scan could not give the right answer.
- **J1630+3734 and J0509+0856 (3.5 years):** without any noise a wrong period comes within a few units of the statistic at the true one, and noise decides.
- **J1022+1001 (5.55 years):** without noise nothing comes near. The published residuals hold power of their own that adds to the planted signal at 196 days for some phases.

## Method

The script is [period_sets.py](period_sets.py).

- The floor falls to 1e-6, which guards the arithmetic alone.
- The answer is a **set**: every period whose statistic lies within a drop of the highest. The drop is the 95th percentile, over 1,000 simulated signals at random periods in the noise model of the pulsar, of how far the true period falls below the peak.
- One period is **named** only when the whole set lies within one resolution element of the peak. Otherwise the scan says that it cannot tell.
- A trial adds a sinusoid with an expected statistic of 60 to the published residuals: 200 at random periods and 200 at 300 days with random phases, for each pulsar.

A scan that never names a period is never wrong, so every trial without a name counts against P3 and P4.

## Data

Every pulsar of the NANOGrav 15-year narrowband release except the 20 already read and the three loaded while the module was written. Files with a telescope suffix repeat part of another file and are left out.

On the 20 pulsars already read, where the method was chosen, the scan names 85 percent of the random periods and 79 percent at 300 days; of the names 0.5 and 1.1 percent are wrong. With 6 years or more it names 98 and 100 percent, none wrong. A
period counted as covered there only at the nearest grid step; here within one resolution element, as a name is judged.

## Predictions

| Id | Prediction | Counts against it |
|---|---|---|
| P1 | The set holds the true period in at least 95 percent of trials, at random periods and at 300 days | fewer in either |
| P2 | Of the periods named, at most 5 percent are wrong, in either kind of trial | more in either |
| P3 | A name is given and right in at least 90 percent of the trials at 300 days (the first scan: 34 of 40, 85 percent) | fewer |
| P4 | The same at random periods in at least 90 percent | fewer |
| P5 | At most 1 pulsar in 10 has more than 10 percent wrong names in either kind of trial | more |
| P6 | Mechanism: the pulsars under 5 years get a name less often than those over 6, by at least 10 percentage points in the trials at 300 days | a smaller gap, or fewer than three pulsars under 5 years (then not decided) |

The trials of one pulsar share its residuals, so the pulsar is the unit: the error of each pooled share is the spread between pulsars. The method is accepted for naming an unknown period when P1 to P5 hold, at this strength of signal and for periods from 30 days to the span.
Weaker signals and signals that are not sinusoids are not tested.
