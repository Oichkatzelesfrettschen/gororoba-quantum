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

## Amendment before the run

Added after two reviews, before any pulsar of the fresh set was scanned. The spans were read from the time column alone: of the 46 pulsars 9 lie between 3.4 and 4.8 years, one at 5.7, and 36 between 6.3 and 15.9. A pooled share could pass on the long ones, so the two
groups are judged apart. Each of the 36 is also cut to its last 3.5 and 4.5 years, which changes the span and leaves the pulsar, its noise and its receivers the same.

| Id | Prediction | Counts against it |
|---|---|---|
| P3a | Over 6 years: a name is given and right in at least 95 percent of the trials at 300 days | fewer |
| P3b | Under 5 years: at least 50 percent, and of the names at most 5 percent are wrong | fewer, or more wrong |
| P7 (void, see the second amendment) | Span is the cause: cut to 3.5 years, the share of right names at 300 days falls by at least 15 percentage points in the median of the 36 | a smaller fall |

The control is a repeat of the 20 pulsars read before, on the machine of the run: the count of names and of right names differs from [the reference](period-sets-reference.json) by at most one trial in 200 for each pulsar. If it does not, the fresh set is not scanned.

The first version of the Kaggle run (commit 36cc222cd) held an error in the cut: it dropped the position, the proper motion and the orbit of a pulsar, whose columns are small in their units. A trial on J2229+2643, one of the pulsars read before, showed it. The uncut records do not pass
through that code. Version 2 replaces the run before anything of version 1 was read, and the output of version 1 stays unread.

Version 2 (commit 3b770882c) stopped at its control, as the rule asks, and scanned no fresh pulsar: J1745+1017 had 175 names where [the first record](period-sets-first.json) has 171. The timing package returns the epoch-noise columns in an order that follows the hash seed of the
process, so one seed gave two noise draws. The columns now have an order of their own, and two runs under different hash seeds give the same bytes. The statistic of the published residuals does not depend on that order.

The repair showed that 1,000 simulated signals fix the drop poorly: for J1745+1017 another draw moved it from 7.6 to 9.2, and the names at 300 days from 175 to 124 of 200. The drop now comes from 10,000. The reference was made again with both changes, on the 20 pulsars read before. Every
prediction and the tolerance of the control stand as written, and the fresh set is still unscanned.

## Second amendment, before any output of the fresh set was read

Recorded while version 3 of the run was under way. Everything here comes from the 20 pulsars read before.

- **How well 10,000 signals fix the drop.** Between two seeds the drop still moves by up to 0.6, and the names at 300 days by up to 25 of 200 (J0605+3757, 71 and 96). The trials of the second seed have other phases, so that figure holds their scatter too.
- **P7 is void as a test of the span.** Fifteen of the 20 pulsars share a gap of 477 to 511 days that begins near MJD 57975, and the last 3.5 years of each of the seven long records contain it. With the gap, 0 to 39 of 200 trials at 300 days get the right name; in the first 3.5 years of the same
  pulsars, whose longest gap is 89 to 200 days, 69 to 200 do, in the median 185. The two short pulsars that confuse periods most without noise, J0509+0856 and J0406+3039, hold the same gap. P7 would pass and say nothing of the span. Its number is reported without a verdict.

Two predictions take its place. They need the first 3.5 years of each long pulsar, which version 3 does not measure, and a fourth run that repeats version 3 and adds them.

| Id | Prediction | Counts against it |
|---|---|---|
| P8 | The gap: among the long fresh pulsars whose last 3.5 years hold a gap over 400 days and whose first hold none over 250, the first 3.5 years give more right names at 300 days, by at least 30 percentage points in the median | a smaller difference, or fewer than five such pulsars (then not decided) |
| P9 | The span without the gap: in those first 3.5 years the share of right names at 300 days lies less than 25 percentage points under that of the whole record, in the median | a larger fall: the span then matters by itself |

Added on 2027-01-01 at 03:07 UTC, still before any output of the fresh set was read:

- **Where the gap comes from.** The release names it: its configuration files leave out the PUPPI data of Arecibo from MJD 57984 to 58447 for "a bad LO at Arecibo" (`narrowband/config/J2229+2643.nb.yaml`, `J1923+2515.nb.yaml`). The pulsars were observed then. Checked over all 76 timing records of the release at 2027-01-01T04:36Z: 34 records have a gap over 400 days there in their last 3.5 years, and the configuration of every one leaves out this range. Of the 33 pulsars so configured only B1937+21 and J1713+0747 lack the gap in their combined record, whose arrivals lie at most 37 days apart. So data of another telescope fill it.
- **Which run is the record.** The kernel `nanograv-period-sets` decides P1 to P6 and `nanograv-period-gaps` decides P8 and P9. Both measure the whole records and the two last-years cuts from the same seed, so these fields are compared first and a difference is reported. The second kernel went out without a review of its own.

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
