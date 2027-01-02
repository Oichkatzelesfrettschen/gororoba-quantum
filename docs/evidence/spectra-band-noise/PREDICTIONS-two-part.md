# Predictions: a law of red noise with a flat part

Recorded on 2027-01-02 UTC, before [two_part.py](two_part.py) read a pulsar of the test. What was seen before: the results of [controls.py](controls.py), where bent noise passes the bar of its best power law far too often, and the pilot below.

## Question

Does a flat part beside the power law bring the false names of bent noise down to the rate that the bar promises, and what does it cost in signals found?

## Method

- **Two models on the same draws.** *One:* the 1,741 power laws of the joint scan. *Two:* the same laws and 1,260 more, each with slope 1 to 7 and a flat part that overtakes the steep one at one of 6 places between the first wave and the last. Each model gets its own drop and least statistic from 1,000 draws of its own best law, fitted again in every draw.
- **Signals:** 200 for each strength (60, 40, 25) and kind (random, long), added to the published residuals of 24 pulsars, on `DR2new` and `DR2full`. Their size follows the best law of the first model for both, so a strength means the same.
- **Noise of other shapes:** 400 draws each. *Flat*, *bent* and *cut* as in controls.py. *Turn:* slopes 5 and 1.5 at 10^-13.5 together, a bend that the second model does not hold. *Hump:* flat at 1e-13 between 100 and 300 days alone. The bar is that of the most frequent best law of the 400 draws.
- **Grid:** the weak random signals and 200 draws of bent noise are read again on a grid of half the steps, under the same bar.
- **Arithmetic:** one matrix product in single precision. In the pilot all counts equal those of double precision.

## Predictions

Each holds for the worse of the two versions, in the mean over the pulsars.

| Id | Prediction for the second model | Counts against it |
|---|---|---|
| T1 | At most 2 percent of bent draws pass their own bar | more |
| T2 | At most 2 percent of flat draws pass | more |
| T3 | At most 3 percent of cut draws and of turn draws pass | more |
| T4 | More than 3 percent of hump draws pass: the flat part does not mend this shape | 3 percent or less |
| T5 | Random signals of 60: at most 2 points fewer named rightly than with the first model | more |
| T6 | Long signals of 60: at most 15 points fewer | more |
| T7 | At most 2 percent of draws of the fitted law are named | more |

The second model replaces the first in the joint scan if T1, T2, T5 and T7 hold. T3, T4 and T6 state its limits and its cost.

## The open peaks

The two open peaks of NANOGrav are read under both models afterwards. No prediction is made for them.

## The pilot

J1022+1001, which is outside the test.

| | `DR2new`, one | two | `DR2full`, one | two |
|---|---|---|---|---|
| Bent draws over the bar, percent | 6.2 | 0.2 | 15.5 | 0.2 |
| Turn | 2.2 | 1.5 | 2.2 | 1.8 |
| Hump | 14.8 | 15.0 | 2.8 | 2.8 |
| Random signals of 60 found, of 200 | 190 | 190 | 197 | 194 |
| Long signals of 60 found, of 200 | 22 | 8 | 73 | 48 |
