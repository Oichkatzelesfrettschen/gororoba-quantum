# Predictions: false alarms at the members of a measured peak

Recorded on 2027-01-02 UTC, after the bodies of [the whole chain](RESULT.md#the-whole-chain-from-a-measured-peak) were scored and before any group below was read in an image without a planted body.

## Question

The false-alarm rate of the rank, 0.72 and 0.81 percent, comes from groups of members near a true path, 84 to 91 in the median. A measured peak brings 6 or 3, and often a single one. Three readers asked what noise does there. Bodies that pass only at the measured peak count as gains in S3 and S4, so a high rate would turn part of them into false alarms.

## Method

- **Groups:** the distinct sector 59 peaks of the 320 planted bodies, each with the sector 73 members that the chain took. Peaks without a member are counted and not read; the chain never passes them.
- **Images:** the sixteen further fields of each chip of [the earlier test](PREDICTIONS-more-images.md), fetched again and held to their recorded sha256. No body is in them.
- **Reads:** 1,000 for each image. A group is drawn at random and moved by a random offset, as the null tracks of the earlier test were, and ranked at the cut of 0.0082. Seed from the quantum draw. [chain_null.py](chain_null.py).
- **Limits:** the mean over the sixteen images with one-sided 97.5 percent limits, the image as the unit, as before.

## Predictions, for each chip

| Id | Prediction | Counts against it |
|---|---|---|
| N0 | Control: every peak returns the number of members and the mark of a lone nearest member that bodies.json records | any other; the run stops |
| N1 | The lower limit of the rate over all groups is at most 1 percent | a larger one: the rank lets more noise pass at a measured peak than it states |
| N2 | The mean over all groups is at most 1 percent | a larger mean |
| N3 | The lower limit over groups of one member is at most 1 percent | a larger one |

In simulated noise a group of 1 by 3 members reaches 1 percent at a cut of 0.0100 on chip 4 and 0.0093 on chip 3, so about 0.8 and 0.9 percent are expected. If N1 or N3 fails, the 41 and 37 percent of the chain carry that excess, and the cut needs a value of its own for few members, fixed on other images.
