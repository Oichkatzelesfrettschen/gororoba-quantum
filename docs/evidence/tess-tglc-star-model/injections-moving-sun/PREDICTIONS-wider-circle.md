# Predictions: members from a wider circle about the measured peak

Recorded on 2027-01-02 UTC, before any body was read in sector 73 with a circle wider than 1 pixel.

## Why

[The chain](RESULT.md#the-whole-chain-from-a-measured-peak) loses bodies between the peak of sector 59 and the rank in sector 73. The track of the best member lies 1.2 pixels off the true one in the median, and the rule takes the members within 1 pixel. A wider circle holds the true orbit more often and gives noise more chances. The rank compares the best score of a group with that of the same group at other places, so it should carry the second effect by itself; W2 tests that.

## What was seen before

All scores of the chain at 1 pixel. The members that each circle brings at its recorded peaks, without a score:

| Radius, pixels | Chip 4: median members, Sun at rest and moving | Chip 3 |
|---|---|---|
| 1 | 5 and 3 | 3 and 1 |
| 1.5 | 114 and 98 | 51 and 43 |
| 2 | 312 and 279 | 113 and 103 |
| 3 | 1,081 and 1,083 | 397 and 376 |

A true path brings 84 to 91 over both chips.

## Method

- **The radius is chosen on the bodies already seen:** the 128 spaced ones in both arms, at their recorded peaks, with 1, 1.5, 2 and 3 pixels. The radius at which most of the 256 pass is taken, the smaller one of two alike. If that is 1 pixel, the test ends there and the rule stays.
- **The gain is measured on 128 others,** halfway in rank between places of a finer grid, none of them among the first. Each goes through the whole chain of [PREDICTIONS-search-chain.md](PREDICTIONS-search-chain.md) at 1.0 e/s, and sector 73 is read at 1 pixel, at the chosen radius and at the members near the true path, all in the same images.
- **Noise:** the groups that the new peaks bring at the chosen radius, moved at random over the sixteen further images of each chip, 500 reads for each image, at the unchanged cut of 0.0082. Seed from the quantum draw.
- [wider_circle.py](wider_circle.py) holds the run and the verdicts.

## Predictions

| Id | Prediction | Counts against it |
|---|---|---|
| W0 | Control: at 1 pixel every recorded peak returns its recorded score, rank and number of members | any other; the run stops |
| W1 | The chosen radius passes more of the new bodies than 1 pixel does: the one-sided 95 percent lower limit of the gain is over 0, with the body as the unit | a limit of 0 or less |
| W2 | Noise: on each chip the mean rate is at most 1 percent | a larger mean |
| W3 | The price of a measured peak with the Sun at rest, against the true path, has an upper limit under 15 percent; at 1 pixel it was 20.1 | 15 or more |
| W4 | The moving Sun costs less than 25 percent, by its upper limit | 25 or more |

The chain takes the chosen radius if W1 and W2 hold. I expect 1.5 or 2 pixels and a gain of about 8 points. Without the noise of W2 a gain says nothing.

## Limits known beforehand

One held image for each chip holds all planted bodies, new and old, so the new bodies share their noise with the ones that chose the radius. The choice among four radii can therefore look better on the new bodies than it would on another image. W2 uses other images.

## False alarms of a whole search

They follow from numbers on record. The threshold of sector 59 is the highest peak of its time-reversed search, and the search of the held images leaves four peaks over it. With 0.84 percent of noise passing at a peak, a search with four such peaks has 0.03 false alarms in the mean.
