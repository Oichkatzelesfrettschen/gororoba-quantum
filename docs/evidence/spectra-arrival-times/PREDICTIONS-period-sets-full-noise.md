# The period sets with red noise over the whole band and a least statistic

Recorded on 2027-01-01 UTC, before any trial of this run. Two checks after the first test ([README](README.md#what-the-predictions-did-not-ask)) changed the method, and a reader pointed out that the changed method had not been tested by a prediction. This record does that.

**The method, now fixed.** For each of the 46 pulsars of [period-sets-fresh.json](period-sets-fresh.json):

- the noise model holds the white and epoch noise of the timing file, and for the red noise the median power law of the release's noise chain at every multiple of 1/span up to a period of 30 days;
- the drop is the 95th percentile of the fall of the true period below the peak, over 10,000 planted signals in that noise;
- a name also needs the highest statistic to be over the 99th percentile of the highest statistics of 1,000 noise draws.

**Amplitudes stay as they were.** Each sinusoid is planted with the amplitude that gives a statistic of 60 under the timing file's noise, as in the first test. Under the fuller noise its statistic is lower, so a loss of names shows here, and the two tests compare like with like. 200 trials at random frequencies and 200 at 300 days, planted in the published residuals, with new seeds.
False names are counted on 1,000 further noise draws a pulsar.

| Id | Prediction | Counts against it |
|---|---|---|
| Q1 | The set holds the true period in at least 95 percent of trials of either kind | fewer |
| Q2 | At most 5 percent of the names are wrong, in either kind | more |
| Q3 | A name is given and right in at least 90 percent of the trials at 300 days | fewer |
| Q4 | The same at random frequencies | fewer |
| Q5 | At most 1 pulsar in 10 has over 10 percent wrong names in either kind | more |
| Q6 | Pure noise gets a name in at most 1 percent of the 46,000 draws | more |
| Q7 | J1730-2304 has at most 10 percent wrong names in both kinds (first test: 19 and 37 percent) | more in either |

The changed method replaces the first when Q1 to Q6 hold. Q7 tests the explanation: the missing red noise, and not the larger amplitude of the exploratory run, removed its wrong names.

## What was seen before

The pulsars are not fresh: their residuals were scanned in the first test and in the checks, and the change was made after seeing them. New are the signals, the noise draws and the amplitudes under the fuller noise. In the exploratory run, with larger amplitudes, 93.8 percent were named rightly, 0.5 percent of the names were wrong, 0.6 percent of noise draws got a name, and J0023+0923 alone had over 10 percent wrong names. The median of the chain and the power law past 30 frequencies are choices made then and stay. The script was tried on two pulsars for its run time and the names of its fields; the counts of that trial were not read.
