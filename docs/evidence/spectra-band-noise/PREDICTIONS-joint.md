# Predictions: red noise and the sinusoid fitted together

Recorded on 2027-01-02 UTC, before the period scan of any `DR2full` pulsar but J1022+1001. Script: [joint_scan.py](joint_scan.py).

## Question

The whole-band fit of [README.md](README.md) fits the noise first, and the noise takes the signal: part of every one, and all of it over 1,000 days. Does a fit of both together give the long periods back, without loss at the short ones?

## Method

- **Statistic:** for each frequency twice the gain in log-likelihood of a power law and a sinusoid fitted together over a power law alone. The laws come from a grid of 1,741, the same for every vector.
- **Data:** the 24 pulsars of `DR2full` besides J1022+1001, up to 24.5 years each. Their timing was fitted for the EPTA record and their residuals were never scanned. Ten of those years are also in `DR2new`, on which the earlier test ran.
- **Trials:** as there, with 200 for each pulsar, strength (60, 40, 25 under the law of the published residuals) and kind (random frequencies; periods from 1,000 days to the span, even in the logarithm).
- **A name** as there. Drop and least statistic come from 1,000 draws each, and law and sinusoid are fitted in every draw. Seed from the quantum draw, another than before.

## Predictions

| Id | Prediction | Counts against it |
|---|---|---|
| K1 | Strength 60, random: at least 90 percent named rightly | fewer |
| K2 | Strength 25, random: at most 5 percent of the names wrong | more |
| K3 | Strength 60, long: at least 25 percent named rightly, where the earlier fit named none | fewer |
| K4 | Strength 60, long: at most 10 percent of the names wrong | more |
| K5 | At most 2 of the 24 published sets pass at 1 percent | 3 or more |

## What was seen before

- **A pilot on J1022+1001**, which is not in the test: in `DR2full` 98 percent of the strong random periods and 40 percent of the long ones were named rightly, none wrongly. The limits leave room for pulsars with stronger noise. In pilots on `DR2new`, J0030+0451 and J1022+1001 passed the 1 percent bar with 66 and 52 percent of long periods.
- **The two open peaks of NANOGrav are no prediction.** The record of the earlier fit bounds them: J0023+0923 cannot pass 15.8 by much and J1125+7819 not 11.7, for a bar near 21. They are run for the number alone.
- **The share of noise over the bar** is 1 percent by construction here, so it is printed and is no test.
- **Known weakness:** several `DR2full` sets differ from the published fit in arrivals or scatter. Noise that the model lacks can raise a published peak and break K5.
