# Does QB8 read wrong more often when its neighbor QB13 is in 1?

Status: proposal. Nothing is sent. The case below is built on the calibration set of 2026-12-25 and is rebuilt on the live set before a job; the job waits for the owner's approval of the digest of that build.

## Where the question comes from

In the coupler check of 2026-12-25 circuits that should read alike scatter by 0.03 to 0.05 on QB8, the center of the first Garnet star. [A test of retained data](../../../../docs/evidence/iqm-garnet-herald-share/README.md) spoke against time as the source and left the circuit open.

The Z-basis circuits of the two jobs form pairs that agree in the train and in the final bit of QB8 and differ in the Pauli frame and in the final bits of the leaves. Read by those bits (exploratory, chosen after the data were seen):

| QB8 reads wrong more often when | Pairs | Difference | Above 0 |
|---|---:|---:|---:|
| QB13 ends in 1 | 12 | 0.054 ± 0.010 | 11 |
| QB3 ends in 1 | 4 | 0.025 ± 0.030 | 2 |
| QB9 ends in 1 | 8 | −0.018 ± 0.022 | 3 |

It is the largest of the twelve such effects among the four qubits; the others stand in `prediction.json`. It appears for QB8 ending in 0 and in 1 alike.

**A gap in the earlier design.** The four readout patterns of that check, 0000, 0101, 1010 and 1111, give QB13 and QB8 the same bit. They cannot tell whether QB13 disturbs the readout of QB8. No other retained job on this star holds all four combinations.

## Design

One job of 96 circuits, 4,000 shots each, in two blocks with their own random order (`scripts/iqm_neighbor_state_case.py`):

- **Readout, 16 circuits:** every pattern of the four qubits, with one pulse for each 1.
- **Trains, 32 circuits:** four trains of CZ gates from the coupler check. Each runs with QB8 ending in 0 and in 1, in two draws of the Pauli frame. The two circuits of a pair have the same gates in the same order and differ in the last pulses of QB13 alone.

The second block repeats every circuit, so the job also gives the scatter that changes with time.

## Rule

The difference is the wrong share of QB8 with QB13 in 1 less that with QB13 in 0, as a mean over the pairs, with its error from their scatter. It is **present** if it is at least 0.02 and 3.5 errors above 0, **absent** if it lies within 0.02 of 0 by 3.5 errors, and undecided otherwise.

| Trains | Readout | Outcome |
|---|---|---|
| present | absent | in the gates |
| present | present | in the readout at least |
| present | undecided | present, place undecided |
| absent | absent | no effect of this size |
| any other | | undecided |

The job is void if QB8 has a contrast below 0.85 in its own readout circuits.

## Prediction

**In the gates.** A readout that QB13 disturbs would shift the signal of QB8 one way and so raise one of its two errors and lower the other. The retained effect raises both. The hypothesis for the mechanism is a ZZ phase between the two qubits, which turns QB8 only while QB13 is in 1. The job does not test that mechanism.

What counts against it: every other outcome. "No effect of this size" refutes the effect found by looking.

## Power

Rates over 1,000 simulated jobs with 0.6 of the shots kept (`prediction.json`); the scatter of pairs in the retained data is 0.035:

| True effect in trains and in readout | Scatter of pairs 0.015 | Scatter of pairs 0.035 |
|---|---|---|
| 0.05 and 0 | in the gates 1.00 | in the gates 0.92 to 0.97 |
| 0.05 and 0.05 | in the readout at least 1.00 | in the readout at least 0.91 to 0.96 |
| 0.03 and 0 | in the gates 0.93 to 0.99 | in the gates 0.38 to 0.46, else undecided |
| 0 and 0 | none 0.22 to 0.70, else undecided | undecided 0.99; a false "in the gates" 0.003 |

"In the gates" allows a part in the readout below 0.02. With 0.015 there it is read in 0.30 to 0.52 of the jobs.

## What the answer changes

- **In the gates:** later kernel jobs on this star balance the state of QB13 across the frames of a circuit, and the noise model gains a term that depends on it. More shots of one circuit do not help.
- **In the readout:** the readout correction uses all 16 patterns instead of four. That costs 12 more circuits and no new gate model.
- **No effect:** the pattern of 2026-12-25 was chance or belonged to that day.

## Cost and guards

- 5.7 s expected, about 3 credits; ceiling 6.0 of the 13 credits that expire on 2027-01-01.
- **The builder refuses a calibration set in which the readout of QB8 or QB13 has a contrast below 0.92 or a leakage above 0.05.** The set of 2026-12-27 fails both on QB8, with 0.840 and 0.520, and the job of that day ran on it. The four earlier sets in the retained kernel runs of this star, from 2026-11-28 to 2026-12-25, pass.
- Garnet has renewed its set about 02:40Z each day.
- One submission. No repeat without a new approval.
