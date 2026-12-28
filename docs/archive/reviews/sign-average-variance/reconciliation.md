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
| agy: neighboring shots correlate on IBM and IQM jobs that no residual pass has read | Boundary: replayed (z 33.3 in an IBM job of 2026-11-29, z 8.2 for bit 15 of an IQM Garnet job of 2026-10-25); outside this record; a slow drift or a memory of the last shot would both give it |
| agy: the 29.70 Hz line is absent from 26 later IBM jobs; a one-coupler fit does not carry to Belenos | Boundary: not replayed here |
| agy: ask for the effective number of shots and bins of every retained data set | Boundary: open work, with the shot memory |
| GLM: the shuffle covariance and the A_5 anticommutator are one matrix | Fixed: both records are linked in Result 1 |
| GLM: the run that opens the drifting throughput interval has the lowest photon indistinguishability, 75.5 percent | Boundary: value confirmed in the retained file; the link is a lead |
| Mistral: the October packet law is one click divided by a small `t_out` | Boundary: already on record in the mitigation-pair study |
| grok: name the part of each error that is even in the sign | Boundary: the second-order sentence covers IBM; the sector 59 bias turned out to be ten bins, not an even part |
| hy4, Mistral, GLM, agy: the `time` arrays of the score files were unread | Fixed: Results 2 and 4 read them |
| All: missing prior work (cycle benchmarking, detector tomography, Gaussian-process noise, rational reconstruction) | Boundary: suggestions; the identifiers were not all opened |
| agy, grok: k frames divide the variance by k, and the error by its root | Fixed: "variance" in the closing section |
| agy: rows of the Cayley-Dickson sign table give variances 8 N, 4 N and 2 N or 10 N | Boundary: not replayed; the record names Walsh and random signs only |
| agy: stale calibration figures are a defect shared by Belenos, IBM and TESS | Boundary: part E shows it for Belenos `t_out`; the IBM and TESS halves stand in their own records |
| agy: unread multi-click states and `noise` fields of Quandela runs; status traces of Quantum Inspire | Boundary: open work |
| agy: the contact-order and the 90 percent velocity predictions are the weakest open ones | Boundary: both belong to other records; reported to the owner |
| GLM: the Pauli twirl and the Walsh control are one group average | Fixed: the shared arithmetic says so |
| GLM: higher moments of the sign family are unscored; the identity frame has the largest variance; track linearity is unmeasured | Boundary: open questions of the TESS and IBM records |
| Mistral: IQM level-2 leakage may be frame variance; mains pickup may join IBM and Tuna-17 | Boundary: the first has no framed job to test it, and the second has no shot clock on Tuna-17 |
| hy4: test one coherent angle against the failing A_5 labels; read `scheduler_timing` | Boundary: open work |
| grok: ordered bitstrings are unread; 0.975 names two different quantities | Boundary: the first is open work; the record uses 0.975 for the IBM share only |
| Advisor: the `t_out` rule rests on one day | Fixed: part E, committed before its run, replaced the rule by a hypothesis |
| Advisor: an all-dark outcome contradicts the zero-state count of the mitigation-pair study | Refuted: that study counts listed outcomes with a count of 0, not the all-dark outcome |
| Advisor: scope of the kernel test, four-term counterexamples, gap rule read from source, unscripted share, proof digest | Fixed: all five in the record |

## Second pass, on the finished change

agy (gemini-4-neon-high) read the change at 35f5efd39, reran each script and gave "fix first".

| Finding | Disposition |
|---|---|
| Serial loops over independent operands take 25 s | Fixed: `ordered_map` over the first index |
| The sector 73 cut removed bins without data, and two gaps met a one-window control | Fixed: bins without data are dropped first, and each gap has its own cut |
| Division by `t_out` removes 28 percent under one of its two readings | Fixed: `same_slot_by_reading` in the record, and the text states both |
| The error bars of 14 blocks ignore shared slots | Boundary: stated as likely too small; clustered by slot the reader finds the fall at about 2 standard errors |
| The 16 jobs rerun two mesh sets | Fixed: counted in the record and stated as the limit of part E |
| `other_days.py` pairs settings by position and trusts the mode pair | Fixed: circuit parameters, seed and lit modes are checked for each half-share setting, the only ones used |
| A 17th job with an empty list, 2026-10-21, is left out | Boundary: part E names 2026-10-22 to 2026-10-24; the reader finds a raw error of 0.096 there, in line with the rest |
| Two citations name the wrong file; three numbers have no script | Fixed: both links, and the numbers are in the JSON records |
| The proof commit differs from the pin of this repository | Refuted: a citation names its own commit and digest, and that commit is on main of gororoba-math |
| Unequal weights break the variance law; the graph-state law is unproved in general; the sign s = -1 was not run | Fixed: scope, open step and both signs |
| ED138 sector 39 reads 0.73 without partly empty bins | Boundary: inside its error of 0.07 |

## Third pass, on the repaired change

opencode (DeepSeek v4.1 Flash, high) read the change at 66e2d135f, reran each script and gave "fix first".

| Finding | Disposition |
|---|---|
| The coherent share measures track means and not correlation; a shuffle in time inside each track leaves it as it was | Refuted as an error: the share is built from each track's sum, which no shuffle changes, and an offset common to a track is covariance of its bins. Fixed in the text: the share carries no distance in time. The reader's shuffle lowers the one-day part from 0.89 to 0.34, which supports that reading |
| The control windows leave out every window that overlaps the ten bins | Fixed: the column and the text say so; a window that holds some of the same bins is no control |
| ED138 sector 66 is not outside a control with overlaps | Fixed: nothing is read from it |
| The 28 percent does not differ from zero, and the two readings of `t_out` differ in blocks, jobs and shots | Fixed: both stated |
| 28 points are six output slots; the regressor comes from the same counts | Fixed: both named |
| The 2026-10-23 change stands under the limits of another day | Fixed: named as other jobs |
| 0.092 rounds 0.0915; the ratio 1.48 is a mean and tests no later job | Fixed |
| The entries of S have both signs; one random table does not make the law unique; "only" is wider than the operands tried | Fixed: all three sentences |

## Hosted round

Codex read 034cbd991 and left one finding.

| Finding | Disposition |
|---|---|
| `ordered_map` runs serially below 64 items, so the loops named as fixed in the second pass were still serial | Fixed: `min_items=1` on the three calls |

## State of the run

The agy launcher reported a changed tree. The change was in the shared git configuration, written by other sessions;
its worktree was clean at the reviewed commit. The second agy run ended the same way: branch tracking entries of other
sessions, and a clean worktree. No reader edited a tracked file.
