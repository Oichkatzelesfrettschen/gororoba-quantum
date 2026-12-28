# On two Garnet stars, one job does not settle whether pulses beside a gate add loss

**The prediction is not borne out, and the job does not refute it.** The rule fixed before the run reads "pulses beside a gate" as absent on QB8. That rule takes its error too small, and with the right error the verdict is undecided. The job is not void (span 0.90). IQM job `01a2baff-f1b4-734c-aac9-be41ede95971`, 100 circuits of 4,000 shots, 3 credits, sent on the approval of the owner of 2026-12-28. The rule and the prediction are those of the [case](CASE.md).

| Contrast, beyond the published errors | Least size | QB8 | QB16 |
|---|---:|---:|---:|
| gates | 0.05 | 0.006 ± 0.015, absent | −0.047 ± 0.017, absent |
| pulses | 0.05 | 0.038 ± 0.019, absent | −0.039 ± 0.020, absent |
| **pulses beside a gate** | 0.05 | **0.026 ± 0.025, absent** | 0.035 ± 0.026, undecided |
| first gate | 0.03 | 0.007 ± 0.014, absent | 0.001 ± 0.016, absent |
| couplers | 0.05 | 0.017 ± 0.014, absent | 0.002 ± 0.014, absent |
| sequences of the frames | | alike | alike |

Absent means that 3 errors do not reach twice the least size.

**The error of the rule is too small.** It gives each circuit a fixed offset of 0.02 and averages that offset over all entries of a cell. The entries with 0, 1 and 2 gates repeat one circuit, so they share one offset. Codex found this after the run. The verdicts of the rule stand above as fixed; `analysis.json` holds the reading with one offset a circuit beside them:

| Contrast with one offset a circuit | QB8 | QB16 |
|---|---:|---:|
| **pulses beside a gate** | **0.026 ± 0.025, undecided** (3 errors reach 0.101) | 0.035 ± 0.027, undecided |
| first gate | 0.007 ± 0.022, undecided | 0.001 ± 0.025, undecided |
| gates, pulses, couplers | absent | absent |

The planned power of the case rests on the same error and is too high for the first gate.

## Reading

- **The loss of 0.05 a gate did not come back, and the job does not say why.** Tonight 16 gates with pulses over three couplers bring the wrong share of QB8 from about 0.05 to 0.23, near 0.013 a gate, and gates alone on one coupler cost about 0.005. The set of 2026-12-25 has better published figures for QB8 than this one (pulses 0.99947 against 0.99907, CZ 0.9940 to 0.9956 against 0.9930 to 0.9949), so they do not explain it.
- **The circuits differ.** Those of 2026-12-25 play quarter turns on the two qubits of a gate and change the levels of the center and the leaves between gates; these play half turns on all four qubits, which stand in 1 at every gate. The figure of 0.05 also puts the whole loss on the gates that find QB8 in 1. A test needs both kinds of circuit in one job.
- **The means over both ends hide something.** In trains of gates alone over three couplers QB8 reads wrong in 0.238 at end 0 and 0.142 at end 1. A [test with its own prediction](../../../../docs/evidence/iqm-garnet-level2-by-end/README.md) traces it to level 2, and two older jobs show the same. The contrasts of this case average the ends and cannot see it.
- **Whether the stars disturb each other is open.** The covariance of two errors, averaged over the 16 pairs between the stars, stays below 0.0003 in size in every cell. Pairs of opposite sign cancel in that mean: QB8 with QB16 reads 0.0108 ± 0.0033 in one circuit. No test pair by pair was made.

## Limits

One job on one set. The other contrasts and the second star carried no prediction.

`analysis.json` of the [run](../../../../results/iqm/runs/2026-12-28T045422Z-garnet-loss-by-setting-garnet-settings) holds the reading.
