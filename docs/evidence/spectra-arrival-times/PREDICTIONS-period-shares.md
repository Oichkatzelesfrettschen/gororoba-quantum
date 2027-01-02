# Predictions: wrong periods against the share that the timing fit leaves

Recorded on 2027-01-02 UTC, before any trial was run or any share of these pulsars was printed. Script: [period_shares.py](period_shares.py).

## Question

A timing model absorbs a sinusoid near one year, half a year and the length of the record. Does the scan then name a wrong period, or none?

## Method

- **Pulsars:** twelve of the 46 of [period-sets-fresh.json](period-sets-fresh.json), every third of the first 36 in its order. They have been read before; the trials here use simulated noise and not their residuals, so they answer for the method and not for a signal.
- **Share:** the least part of a sinusoid's weight, over its phases, that stays after the timing parameters are fitted with white errors. Eight ranges, with edges 0, 0.05, 0.1, 0.2, 0.4, 0.6, 0.8, 0.9 and 1.
- **Trials:** 500 for each pulsar, range and strength, at periods drawn from that range, with fresh noise of the timing file's model. A range that a pulsar does not have is left out of its rows.
- **Strengths:** "left" has a mean statistic of 60 after the fit, so only the share varies. "Emitted" has 60 against the same noise with only an offset fitted, so the fit takes its part, as it does with a real signal.
- **Answers:** the highest peak; that peak where it is over the least statistic that 1 percent of 2,000 noise draws reach; and the name of the period sets, with the drop on record and that least statistic. An answer is wrong when it lies more than one resolution element, 1/span in frequency, from the truth.
- **Error:** the standard error between pulsars of the ratio of sums.

## Amendment before the run

Recorded on 2027-01-02 UTC, after the shares of two pulsars were printed and before any rate was. In J1843-1113 and J0613-0200 no period leaves a share over about 0.15 (0.20 on a finer grid read later), since the timing model fits the dispersion of every epoch anew and that takes most of any sinusoid, whatever its period. The ranges from 0.2 up would stay empty. The share is therefore divided by its median over 1,000 periods even in frequency, so 1 stands for what the pulsar leaves of a sinusoid in general, and the edges stay: the last range takes everything from 0.9 up. The predictions keep their words with this share.

## Second run

Recorded on 2027-01-02 UTC, after the first run was scored and before this one. The first run (`3363b00b2`) took its seed from no registered draw, which the rules of the repository ask for, and T1 to T4 held in it. The same trials run again with the seed of a quantum draw, and that run decides. It also records the amplitudes and where the small shares lie. The predictions stay, and a verdict that changes is reported as unstable. Two limits of the predictions were seen in between: fewer than 5 percent of the emitted trials get a name in the first two ranges, so T2 cannot fail there, and half of the candidate periods are drawn near a year, half a year and the span, to fill the ranges of small shares.

## Predictions

| Id | Prediction | Counts against it |
|---|---|---|
| T1 | Left: in each range from a share of 0.1 up, at most 5 percent of the names are wrong | a range over 5 |
| T2 | Emitted: in every range, at most 5 percent of the trials get a wrong name. A signal that the fit takes brings silence and no error | a range over 5 |
| T3 | Emitted, share under 0.05: the bare highest peak is wrong in at least half of the trials | under half |
| T4 | Left: names at a share under 0.05 are wrong more often than at 0.9 and over | as often or less |

T1 and T2 together say that the share costs names and does not make them wrong. T3 is the contrast that makes T2 mean something: where it fails, the fit hid nothing. T4 is the open one. A sinusoid that the fit nearly takes needs a huge amplitude to reach 60, and what is left of it can look like a neighbor.

## What was seen before

On the same pulsars, at random frequencies and at 300 days, about 1 percent of the names were wrong. Near one year the first scan found nothing in 10 of 10 pulsars.
