# One virtual Z removes most of the frame shifts on qubits 53 and 39 of ibm_kingston

**Verdict: corrects. The control holds, and the phase is found.** The [case](../2026-12-27T215837.343640Z/CASE.md) fixed the readings and four predictions before the run; all four hold. One job, 78 circuits of 4,096 shots, 17 s charged, sent on the owner's approval of 2026-12-27.

| Reading at qubit 53 | Measured | Predicted |
|---|---:|---:|
| Direct: angle per cz from 0, 4 and 16 repeats | **-0.1405 ± 0.0010 rad** | -0.27 to -0.07 |
| Least value of the parabola through V | 0.135 rad | 0.07 to 0.27 |
| Fall: V with correction over V without | **0.23** | at most 0.7 |
| V at 0.16 rad above V without correction on both controls | yes | yes |

Theta, the fit of the kernel shifts, decides nothing and reads 0.14 rad with a damping of 0.97.

| Placement, by center | V at 0 | 0.08 | 0.16 | 0.24 rad | Direct Z phase, rad per cz | ZZ phase |
|---|---:|---:|---:|---:|---:|---:|
| 53 | 0.206 | 0.058 | 0.047 | 0.134 | -0.1405 | -0.004 |
| 67 (control) | 0.015 | 0.017 | 0.093 | 0.501 | -0.0360 | -0.001 |
| 109 (control) | 0.005 | 0.023 | 0.134 | 0.601 | -0.0056 | -0.002 |

Errors of the direct reading are 0.001 rad, from shots alone. An offset of 20 kHz in the frequency of the qubit would move it by 0.01.

## What it means

- **The phase belongs to the gate.** Repeating the cz with idle neighbors gives the same angle as the shifts of a kernel circuit in seven random frames. The two readings share the job and the calibration, not the circuits or the analysis.
- **It outlasted a calibration.** The search on the job before the calibration of 2026-12-27 gave -0.14 rad too. The stated error of the gate moved from 0.0019 to 0.0046 meanwhile. Two dates are not a law; a phase of this size can go with any calibration.
- **A gate that takes no time takes it off.** The mean contrast of the kernel circuit rises from 0.263 to 0.314.
- A phase of 0.14 rad alone is an average infidelity of about 0.004 (theta squared over 5), close to the stated 0.0046. That the stated error is mostly this phase is an inference, untested.
- A rest of V of 0.04 stays at 53 with the best correction, ten times that of the control at 109. It has no name.
- **Exploratory:** the direct reading also finds -0.036 rad on qubit 67 at its cz with 66, where V had shown nothing. Twelve circuits and 1.5 s read three couplers at once.

## Limits

One job, one coupler with a large phase, one circuit family. The direct circuits ran at the start of the job. They do not see a phase of qubit 39.

`phase_correction.json` holds the reading; `"$PYTHON" scripts/kernel_phase_correction_rule.py RUN --check RUN/phase_correction.json` recomputes it.
