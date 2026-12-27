# The share of shots that the herald keeps, and the scatter between circuits on Garnet

**Both predictions failed, and the second failure narrows the question they asked.** On 2026-12-25 the scatter between the coupler circuits, which [the center dropout record](../iqm-garnet-center-dropout/README.md) leaves open between circuit and time, points to the circuit: equal circuits repeat minutes apart, and the share of shots that the herald kept flags nothing. That record already saw the kernel circuits agree; the size of what time leaves is new here.

The herald stands before the circuit, so a circuit cannot set the share that it keeps. A share that goes with wrong readings would therefore show a cause in time. [PREDICTION.md](PREDICTION.md) was committed before the two runs of the coupler check were read for this question; `herald_share.py` gives `result.json`.

| Test, both runs pooled | Predicted | Measured |
|---|---|---|
| Correlation of the kept share with the wrong readings of QB3 and QB9 | at most −0.4 in each run | 0.18 and 0.14; pooled 0.16 |
| Correlation with the wrong readings of QB8 | below 0 | 0.05 |
| Share of the excess variance of QB8 that a line takes away | at least 0.25 | none |

The limit written before the test, a pooled correlation above −0.2, refutes the claim for that check.

## Equal circuits repeat

64 circuits, the kernel and the readout circuits, stand byte for byte in both checks, which ran minutes apart in different orders. [PREDICTION-equal-circuits.md](PREDICTION-equal-circuits.md) was committed before their differences were computed. It expected them to move with the kept share.

| | QB13 | QB3 | QB8 | QB9 |
|---|---:|---:|---:|---:|
| Correlation of the difference in ones with the difference in kept share | 0.00 | −0.01 | 0.00 | 0.26 |
| Mean square difference over that of the shots | 1.08 | 1.83 | 1.10 | 1.35 |
| Scatter of one circuit beyond the shots | 0.000 | 0.004 | 0.002 | 0.003 |

The p-value is 0.21 for QB3 and QB9 together, where the prediction needed less than 0.05, and 1.0 for QB8. The coupler circuits scatter by 0.04 on QB8 within their pairs. Time gives 0.002 on the repeated circuits. If it acts on the coupler circuits as on these, at least 0.99 of the variance stands with the circuit. ibm_kingston shows the like for the labels of one kernel circuit: there a new Pauli frame redraws the error and a new copy does not. On both devices more shots of one circuit therefore do not repair its error.

A detail of the test changed before its first number appeared: the s808 circuits do not read QB9, so QB9 has 36 circuits and not 64.

## Where it came from (exploratory)

The run of 2026-12-27 played 22 circuits in four copies each. Copies of one circuit should read alike.

- Their kept share runs from 0.465 to 0.777, and copies of one star circuit kept 1,890 to 2,910 of 4,000 shots.
- Copies scatter beyond their shots on every qubit: by 0.013 to 0.018 where the shots give 0.004 to 0.007.
- Copies with a low kept share read worse on QB3 and QB9 (correlation −0.57 within circuits) and less clearly on QB8 (−0.36). A line in the kept share takes 0.31 to 0.33 of the excess variance on the two leaves and 0.15 on QB8.

On that day a part of the scatter between equal circuits therefore moves with time, and the herald flags a part of that.

## Limits

- The test had little power. The two circuits of a pair in the coupler check read complementary outcomes in different Pauli frames, and pairs scatter by 0.04, against 0.015 between copies on 2026-12-27. An effect as large as on 2026-12-27 would give a correlation near −0.2 there, so the predicted −0.4 was too bold. The result refutes the herald as the cause of that scatter and not a smaller effect.
- The two days ran on different calibration sets.
- The coupler circuits themselves ran once each per job, in different frames, so the step from the 64 repeated circuits to them assumes that time acts on both alike.
- The two coupler circuits of a pair differ in frame and in outcome. Which of the two sets the scatter is not separated.
- On 2026-12-27 copies did scatter, by 0.013 to 0.018. A job on this device therefore still needs copies or a check that they agree.
