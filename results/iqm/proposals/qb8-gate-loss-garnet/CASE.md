# What does a CZ cost QB8 while it is in 1?

Status: proposal. Nothing is sent. The case is built on the calibration set of 2026-12-25 and is rebuilt on the live set before a job. The job waits for the owner's approval of the digest of that build.

## Where the question comes from

In the coupler check of 2026-12-25, Z-basis circuits that should read alike scatter by 0.03 to 0.05 on QB8, the center of the first Garnet star. The 32 circuits differ in their Pauli frames, so QB8 spends a different number of gates in 1. A line in those counts takes up 0.82 of the variance of its wrong share, the difference between short and long trains included (exploratory: found by looking, after other readings of the same data):

| Before the gate | Wrong share added by one CZ |
|---|---:|
| QB8 in 1, partner in 0 | 0.013 ± 0.002 |
| QB8 in 1, partner in 1 | 0.018 ± 0.004 |
| QB8 in 0, partner in 1 | 0.002 ± 0.002 |
| QB8 in 0, partner in 0 | 0.000 ± 0.004 |

T1 of QB8 (23 microseconds) gives 0.003 over the 74 ns that a gate and its pulses take there.

A first draft of this case tested another reading, that QB8 reads wrong more often when QB13 *ends* in 1 (0.054 ± 0.010 in 12 pairs). With the time QB8 spends in 1 in the fit, that effect falls to 0.020 ± 0.011. The draft was replaced before any review or job.

The [record of the center dropout](../../../../docs/evidence/iqm-garnet-center-dropout/README.md) names a fit in which QB8 leaves its two levels at the gates, and says that fresh shots have to test it. This job is that test.

## Design

One job of 100 circuits, 4,000 shots each: 50 circuits, each in two blocks with their own random order (`scripts/iqm_gate_loss_case.py`).

- **Trains, 36 circuits:** QB8 starts in 1 and takes 8, 16 or 24 CZ gates with one leaf, which stays in 0 or in 1. Each train is read as it stands and after a half turn of QB8.
- **QB8 in 0, 6 circuits:** 16 gates with each leaf in 1.
- **Pulses, 4 circuits:** 16 gates with QB13, with two quarter turns of QB8 that cancel before each gate.
- **Starts, 4 circuits:** levels 0 and 1 without gates, level 1 after a half turn, and level 1 moved to the third level.

As it stands, a shot reads 0 if QB8 fell to level 0. After the half turn it reads 1 if QB8 fell or left the two levels. The difference is what left. This holds only if the third level reads as 1, which the last start checks.

## Rule

Each rate is the slope of a line through the start, in units of the readout contrast, over three leaves and two copies. A rate is **present** if it reaches its least size and stands 4 errors above 0, **absent** if it stays 4 errors below that size, and undecided otherwise. The least size is 0.003 a gate for leaving and 0.004 for falling. T1 gives 0.002 over the 41 ns of a bare gate.

The job is void if the contrast of QB8 is below 0.85, or if fewer than 0.80 of the shots read 1 after the move to the third level.

## Prediction

1. With the partner in 1, QB8 leaves its two levels: leak present.
2. With either state of the partner, falling and leaving together cost at least 0.008 a gate.

What counts against them: "leak absent" with the partner in 1 refutes the first and the leaking fit with it. A sum below 0.008 refutes the second; the regularity of 2026-12-25 then belongs to the pulses, to the frames or to that day.

## Power

Share of 1,000 simulated jobs that read the planted device rightly, with 0.6 of the shots kept (`prediction.json`):

| Planted device | Scatter between circuits 0.004 | Scatter 0.015 |
|---|---:|---:|
| T1 alone | 1.00 | 0.96 |
| falls at 0.013 | 1.00 | 0.97 |
| leaves at 0.011, T1 | 1.00 | 0.93 |
| leaves at 0.024, comes back at 0.17, T1 | 1.00 | 0.96 |
| leaves at 0.005, T1 | 1.00 | 0.89 |
| falls and leaves at 0.006 each | 1.00 | 0.97 |

If the third level reads 1 in only 0.6 of the shots, nearly every simulated job is void, as it should be.

## Limits

- The gates of a train follow one another without a pulse. A coherent leak can add up or cancel between them, so the rate may differ from that in a kernel circuit. The pulsed trains show such a difference; they do not resolve it.
- A slope understates a leak that comes back. The curve over 8, 16 and 24 gates stands in the analysis.
- The leaves are measured and take part in no verdict.

## What the answer changes

- **Leaves:** a kernel circuit on this star is compiled so that QB8 spends fewer gates in 1, and the noise model gains the third level. More shots or Pauli frames do not remove such a loss.
- **Falls:** the loss is a decay beyond T1 and enters the model as damping that depends on the state.
- **Neither:** the leaking fit is dropped, and the pulses are the next suspect.

## Cost and guards

- 5.9 s expected, about 3 credits; ceiling 6.0 of the 13 credits that expire on 2027-01-01.
- **The builder refuses a calibration set in which the readout of QB8 has a contrast below 0.92 or a leakage above 0.05**, or that lacks the pulse to the third level. The set of 2026-12-27 fails with 0.840 and 0.520.
- Garnet has renewed its set about 02:40Z each day.
- The mock calibrates no pulse to the third level, so the case has no mock run.
- One submission. No repeat without a new approval.
