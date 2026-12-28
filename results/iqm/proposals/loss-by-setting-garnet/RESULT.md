# The loss beside a gate did not come back on the set of 2026-12-28

**The prediction failed.** "Pulses beside a gate" reads absent on QB8, and the job is not void (span 0.90). IQM job `01a2baff-f1b4-734c-aac9-be41ede95971`, 100 circuits of 4,000 shots, 3 credits, sent on the approval of the owner of 2026-12-28. The rule and the prediction are those of the [case](CASE.md).

| Contrast, beyond the published errors | Least size | QB8 | QB16 |
|---|---:|---:|---:|
| gates | 0.05 | 0.006 ± 0.015, absent | −0.047 ± 0.017, absent |
| pulses | 0.05 | 0.038 ± 0.019, absent | −0.039 ± 0.020, absent |
| **pulses beside a gate** | 0.05 | **0.026 ± 0.025, absent** | 0.035 ± 0.026, undecided |
| first gate | 0.03 | 0.007 ± 0.014, absent | 0.001 ± 0.016, absent |
| couplers | 0.05 | 0.017 ± 0.014, absent | 0.002 ± 0.014, absent |
| sequences of the frames | | alike | alike |

Absent means that 3 errors do not reach twice the least size. For the predicted contrast that is a close call, 0.099 against 0.1: an effect of 0.05 is one error away.

## Reading

- **The large loss belongs to the calibration, not to the kind of circuit.** On 2026-12-25 a gate that found QB8 in 1 cost about 0.05. Tonight 16 gates with pulses over three couplers bring its wrong share from about 0.05 to 0.23, near 0.013 a gate, and gates alone on one coupler cost about 0.005. The published error of the pulses on QB8 fell from 0.08 to 0 between the sets of 2026-12-27 and 2026-12-28.
- So a kernel circuit on this star should be judged by the set of its hour. The case can be rebuilt on a set to see this before a job.
- **The means over both ends hide something.** In trains of gates alone over three couplers QB8 reads wrong in 0.238 at end 0 and 0.142 at end 1. A [test with its own prediction](../../../../docs/evidence/iqm-garnet-level2-by-end/README.md) traces it to level 2. The contrasts of this case average the ends and cannot see it.
- The two stars do not disturb each other: joint errors between them stay below 0.0003, and each star alone reads as it does beside the other.

## Limits

One job on one set. The other contrasts and the second star carried no prediction.

`analysis.json` of the [run](../../../../results/iqm/runs/2026-12-28T045422Z-garnet-loss-by-setting-garnet-settings) holds the reading.
