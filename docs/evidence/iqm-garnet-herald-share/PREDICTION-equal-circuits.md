# Prediction: equal circuits of the two coupler checks

Written on 2026-12-27 after the first test failed ([PREDICTION.md](PREDICTION.md)) and before the differences below were computed.

64 circuits stand byte for byte in both check-a and check-b, minutes apart and in another order. For each take the difference b − a of the kept share h and of the share of ones on each qubit. Against the first test this removes the difference between two circuits of a pair.

- **Claim:** the share of ones moves with the kept share, as it did between the copies of 2026-12-27. The kernel circuits read ones and zeros in different shares, so the sign of the movement is not fixed; the test takes the size.
- **Statistic:** the squared correlation of the two differences, each less its mean over the 64 circuits, summed over QB3 and QB9; and for QB8 alone. The p-value comes from 10,000 permutations of the differences in h.
- **Predicted:** p below 0.05 for QB3 and QB9.
- **Against it:** p above 0.05. Then the kept share is no flag on 2026-12-25, and the effect of 2026-12-27 stays a finding of one run.
- **Also reported, without a prediction:** the scatter of equal circuits between the two jobs over the scatter that the shots give, which says how much of the scatter is time.
