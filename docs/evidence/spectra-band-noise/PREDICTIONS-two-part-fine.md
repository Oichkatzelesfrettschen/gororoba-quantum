# Predictions: the flat part on a finer grid

Recorded on 2027-01-02 UTC, after the first run of [PREDICTIONS-two-part.md](PREDICTIONS-two-part.md) was scored and before a pulsar of the test was read on the grid below.

## What the first run showed

T1 and T3 fail, the others hold, so the first grid does not replace the power law. Of bent draws 0.90 percent pass their bar on `DR2new` and 4.56 on `DR2full`, where one power law lets 44 and 40 pass. J1713+0747 alone gives 54.5 percent of its draws on `DR2full`, and a grid of half the steps takes 103 of 109 back.

Exploratory, on 100 draws of bent noise each: the best law of a grid lies below the best of a very fine one by this much in log-likelihood, in the mean.

| Grid of two parts | J1713+0747 | J1600-3053 |
|---|---|---|
| One power law | 207.7 | 122.6 |
| First run: slopes by 1, 6 places, amplitudes by 0.15 | 41.8 | 8.3 |
| Slopes by 0.5, 13 places, by 0.075 | 1.4 | 0.9 |
| **Slopes by 0.25, 27 places, by 0.075** | 0.7 | 0.3 |

Draws that no law of the grid fits leave power for a sinusoid, while the bar comes from draws of a law of the grid. So the grid and not the model explains the failure, and that is what this run tests.

## Method

As in the first run, with these changes:

- **Grid:** the bold one, 42,241 laws with the power laws.
- **Bar of the other noise:** from the law that fits all 400 draws best together. On this grid hardly two draws share a best law, so the most frequent one of the first run means little. The rule holds for both models.
- **Seed:** a new one. Both models are drawn and read again.
- No reading on a still finer grid; the gap above stands for it.

## Predictions

For the worse of the two versions, in the mean over the 24 pulsars, unless another unit is named.

| Id | Prediction for two parts | Counts against it |
|---|---|---|
| F1 | At most 2 percent of bent draws pass their own bar | more |
| F2 | At most 5 percent of them in every pulsar | more in one |
| F3 | At most 2 percent of flat draws | more |
| F4 | At most 2 percent of turn draws, slopes 5 and 1.5 together | more |
| F5 | Cut noise stays over 2 percent and hump noise over 3: the model holds neither shape | either at or under it |
| F6 | Random signals of 60: at most 2 points fewer named rightly than with one power law | more |
| F7 | Long signals of 60: at most 15 points fewer | more |
| F8 | At most 2 percent of draws of the fitted law are named | more |

Two parts replace the power law in the joint scan if F1, F2, F3, F6 and F8 hold. F5 says what that does not buy: a name still rests on noise that one of these laws describes. The two open peaks of NANOGrav are read on this grid afterwards, without a prediction.

## The pilot

J1022+1001, outside the test: of bent draws 1.5 and 0.2 percent pass on `DR2new` and `DR2full`, for 9.2 and 14.8 with one power law. Of 200 random signals of 60 it finds 195 and 198, for 196 and 198; of the long ones 26 and 43, for 35 and 81.
