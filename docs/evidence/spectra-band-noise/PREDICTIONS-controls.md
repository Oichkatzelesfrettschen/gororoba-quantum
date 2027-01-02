# Predictions: both orders under one bar, and noise of another shape

Recorded on 2027-01-02 UTC, after a reader of this page had compared the two orders under one bar on `DR2new` and had drawn noise of other shapes for a few pulsars, and before [controls.py](controls.py) ran. What the reader saw: with a bar from refitted draws the noise-first scan names 94.2, 84.5 and 54.2 percent of the random periods at 60, 40 and 25, and 0.5 percent of the long ones at 60. `DR2full` was not compared that way.

## Question

1. How much of the gain of the joint fit stays when both orders meet the same share of false names?
2. Does a bar that holds for a power law hold for noise of another shape?

## Method

- **Same draws for both orders.** The joint scan of [joint_scan.py](joint_scan.py) returns the best law of each vector without a sinusoid. The noise-first scan takes that law, from the same grid of 1,741, and scans under it. Both orders read the same noise, signals and laws, and each gets its own drop and least statistic from the same 1,000 draws, fitted again in every draw.
- **Trials** as before: 24 pulsars, 200 for each strength and kind, on `DR2new` and `DR2full`, with a new seed.
- **Other noise:** 400 draws for each pulsar and shape. *Flat:* amplitude 1e-13, slope 0. *Bent:* slope 5 at 10^-13.5 and slope 0 at 10^-13.5 together. *Cut:* slope 1 at 1e-13, without the waves shorter than 300 days. A search knows no true law, so its bar comes from the grid law that is the most frequent best fit of these 400 draws. The bar of the law of the published residuals is read beside it.

## Predictions

| Id | Prediction | Counts against it |
|---|---|---|
| C1 | `DR2full`, 60, random: the joint fit names at least 2 points more rightly than noise first | less |
| C2 | `DR2full`, 60, long: at least 20 points more | less |
| C3 | Flat noise passes the bar of its own fit in at most 2 percent of all draws, both orders, both versions | more |
| C4 | Bent noise passes the bar of its best power law in more than 2 percent of all draws of the joint fit on `DR2full` | 2 percent or less |

## A pilot

J1022+1001 of `DR2new`, which is outside the test, ran with this script first. Flat noise passes its own bar in 5 of 400 draws for both orders, bent noise in 24 for the joint fit and 19 for noise first, cut noise in 3. Of the strong random periods the joint fit names 194 of 200 and noise first 186; of the long ones 35 and none.
