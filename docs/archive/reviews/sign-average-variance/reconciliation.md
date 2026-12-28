# Reconciliation: shared sign averages across the photonic, Heron, A_5 and TESS programs

Six readers took one brief of five claims at commit e3a9be444 on 2026-12-28: agy (gemini-4-neon-high), grok 4.7 high,
vibe with GLM 5.3 and with Mistral 5.0 Flash, and opencode with Hy4 Flash and with Iceman Free. Two gave "proceed" and
four "fix first". The record is [sign-average-variance](../../../evidence/sign-average-variance/README.md). Each
finding below was checked against the data or the cited file before it was given a disposition.

## The five claims

| Claim of the brief | Finding | Disposition |
|---|---|---|
| 1. One identity underlies all four programs | all six: the operands differ, and Belenos averages meshes, not signs | Fixed: the record states one group average on different objects, and gives Belenos no sign average |
| 2. The mean hides the effect each program seeks | agy, grok: a coherent angle also lowers the contrast at second order (0.263 to 0.314 after the correction) | Fixed: second-order sentence under the first table |
| 2. | agy: the high-sequency subset of Walsh rows is not a full orthogonal family | Boundary: the record speaks of full orthogonal families; the subset is not scored here |
| 3. Averages before the measurement lower the error by 1/k | agy: half blocks keep 47 percent of the squared error, extreme blocks 64 percent; four others: untested on Belenos | Fixed: Result 3 splits the error; the readers' shares use another estimator (mean squared error with the bias, all half blocks) and agree in direction |
| 3. | hy4: falsified because one seed returns one mesh | Refuted: a repeated seed tests no average over different seeds |
| 4. Variance 16 N over random signs | all: exact for two-term operands, false for four-term operands | Fixed: the record limits it to two terms and lists the four-term values |
| 4. | agy: zero over Walsh vectors | Fixed: found here before the report arrived, and proved for every operand in Result 1 |
| 5. The Belenos division and the TESS unit kernel are one error propagation | five: analogy only; the TESS factor was a missing constant, `t_out` is a measured figure | Fixed: the claim is absent from the record |

## Further findings

| Finding | Disposition |
|---|---|
| agy: the sector 59 offset bias sits in the ten bins after the orbit gap | Fixed: replayed with a sliding control, Result 4, labeled exploratory |
| agy: the next shot remembers the last one on IBM and IQM jobs that no residual pass has read | Boundary: replayed (z 33.3 in an IBM job of 2026-11-29, z 8.2 for bit 15 of an IQM Garnet job of 2026-10-25); outside this record, open work |
| agy: the 29.70 Hz line is absent from 26 later IBM jobs; a one-coupler fit does not carry to Belenos | Boundary: not replayed here |
| agy: ask for the effective number of shots and bins of every retained data set | Boundary: open work, with the shot memory |
| GLM: the shuffle covariance and the A_5 anticommutator are one matrix | Fixed: both records are linked in Result 1 |
| GLM: the run that opens the drifting throughput interval has the lowest photon indistinguishability, 75.5 percent | Boundary: value confirmed in the retained file; the link is a lead |
| Mistral: the October packet law is one click divided by a small `t_out` | Boundary: already on record in the mitigation-pair study |
| grok: name the part of each error that is even in the sign | Boundary: the second-order sentence covers IBM; the sector 59 bias turned out to be ten bins, not an even part |
| hy4, Mistral, GLM, agy: the `time` arrays of the score files were unread | Fixed: Results 2 and 4 read them |
| All: missing prior work (cycle benchmarking, detector tomography, Gaussian-process noise, rational reconstruction) | Boundary: suggestions; the identifiers were not all opened |

## State of the run

The agy launcher reported a changed tree. The change was in the shared git configuration, written by other sessions;
its worktree was clean at the reviewed commit. No reader edited a tracked file.
