# Predictions: the CCD 3 search near its threshold and at the edge of its box

Recorded on 2027-01-02 UTC, before any of the bodies below was scored.

## Question

[RESULT.md](RESULT.md#reading) leaves two things open for the CCD 3 search. Near the threshold four passes were lost with the moving Sun and none gained, among 16 bodies. And at the near edge of the box one body of one had no member of the family left.

## Method

[nbody_injections.py](nbody_injections.py), set ccd3, with images, family, null offsets and limit unchanged.

- **Threshold:** 64 new bodies, halfway in rank of distance between places of a finer grid and none of them among the 16. Flux 1.0 and 1.25 e/s, the Sun at rest and moving. A body passes at p of 0.01 or less.
- **Edge:** 32 points spread over the three other coordinates of the box, each at its nearest admitted distance, as the first edge body was. Those on the strips of both sectors count. Only the members within 2 pixels are counted, without a score.
- **Control:** two of the 16 bodies at 1.5 e/s return their rows of [ccd3.json](ccd3.json).
- The search for members takes its distances on the card now. On 3 million orbits of the family and 65 bodies it returned the same members as before.

## Predictions

| Id | Prediction | Counts against it |
|---|---|---|
| K0 | Control: joint score within 0.01, p and number of members equal, in both arms | any row off; the run then decides nothing |
| K1 | At 1.25 e/s the moving Sun costs less than 25 percent of the 64 bodies, by the one-sided 95 percent upper limit | a limit of 25 or more: undecided if the loss is under 25, failed if it is over |
| K2 | At 1.25 e/s the mean paired change of the joint score has a lower limit over -0.5 | -0.5 or less |
| K3 | With the Sun at rest at least 30 and at most 90 percent pass at 1.25 e/s, so that K1 can see a loss | a share outside |
| K4 | Edge: at least 90 percent of the bodies have a member with the Sun at rest | fewer |
| K5 | Edge: with the Sun moving more than 25 percent have none | 25 percent or fewer |

If K1 fails, the cross-sector read of CCD 3 is due again with the moving Sun. K5 measures the size of a hole that is known to exist. The flux of 1.0 e/s is read beside it and decides nothing.
