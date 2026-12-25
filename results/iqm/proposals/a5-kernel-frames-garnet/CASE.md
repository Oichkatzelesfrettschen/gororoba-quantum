# IQM Garnet: the A_5 kernel circuits in random Pauli frames on two stars

Status: the two jobs of the first star ran on 2026-12-25 (UTC; owner approval by question tool, 2026-12-24 Pacific). Both operands read quiet, so by the rule the second star is not sent.

- Case directory: [a5-kernel-frames-garnet](../../cases/a5-kernel-frames-garnet/cases.json), built by `scripts/iqm_kernel_frames.py`.
- `cases.json` sha256 `3c7fb4fd50cd7cb5e20024182cac5d450da72c5a3155e2911608797e4793d94c`; `prediction.json` sha256
  `e085fbee4f4cc1c4ea855b9b78509343c2b14f580739640982caa64e36d8f883` (bound as `prediction_sha256`).
- Calibration set `7e0a2ceb-14e5-4a6f-aa82-072e9751a054`, rebuilt live on 2026-12-25 (UTC) after the daily pause. The circuits equal those of the first build, `e046394e3427...`. The CZ fidelities of QB8-QB13 and QB8-QB9 moved from 0.948 and 0.935 to 0.995 and 0.996.
- Backend `iqm:garnet`, 0.50 credits per second. Balance 27.00 credits, expiring 2027-01-01T00:00Z (December 31, 4:00 PM Pacific), read 2026-12-24.
- Design, reviews and simulated rates: [pauli-frame-spread.md](../../../../docs/design/pauli-frame-spread.md).

## Question

Before any subtraction the reading of s124 lay 0.83, 0.41 and 0.43 above its exact value 4 in three runs, and the reference s808 lay 0.13 above, 0.38 below and 0.41 above its value 8. Does such a bias belong to
the compiled circuit, so that the mean over equivalent circuits removes it, or does every equivalent circuit carry it?

## Jobs

Four jobs, `first-a`, `second-a`, `second-b` and `first-b`, each 100 circuits x 4,800 shots on one star: first QB13, QB3, QB8, QB9; second QB11, QB17, QB16, QB20. A job holds two copies of the
eight compiled selector circuits and ten random frames of each, new in every job, in two shuffled blocks. One frame of s124 is sent in both blocks. The seeds are indices 41 to 44 of an ANU draw. Heralding on zeros and one active reset cycle, as in the
earlier runs.

The builder refuses a circuit pair whose noiseless selector difference is not the exact one. All frames of a circuit have one pulse pattern.

## Rule, fixed before the run

Per star and operand, from two jobs: O is the reading of the pooled copies and F the mean over 20 frames, both less the exact value, with variance 1.54 times shot noise and, for F, the scatter of the frames
where that is larger. Equal circuits that scatter beyond 1.54 widen the noise of both readings by the same factor. Each is displaced at 3 standard errors and at least 0.3.

| O | F | Frames | Verdict | Meaning |
|---|---|---|---|---|
| not displaced | not displaced | any | quiet | no bias of 0.3 or more resolved |
| displaced | not displaced | differ | frame-dependent | the compiled circuit is biased; the mean over frames is not, within 3 standard errors or 0.3 |
| displaced | not displaced | no difference seen | unresolved | |
| displaced | displaced, same side | any | shared | the mean over frames is biased, as the compiled circuit is |
| not displaced, or on the other side | displaced | any | hidden | the mean over frames is biased, and the reading of the compiled circuit does not show it; two errors can cancel in it |
| contrast of either below 5 standard errors | | any | unread | no reading |

The analysis reports two answers beside the verdict: whether the mean over frames is biased by 0.3 or more, and whether the frames of one job differ. A contrast below 5 standard errors is "unread". Equal circuits (the copies and the repeated frame)
that disagree beyond 1.54 per degree of freedom at level 0.001 void that operand on that star. Frames whose contrast changes sign, or lies below 5 standard errors in one frame, are "unread" too: F is the ratio of the pooled frames,
and it stands for the mean of their readings only without such a change (0.07 apart at most in the simulated devices).

**Prediction.** O of s124 lies between +0.3 and +0.9 on the first star, and its frames spread by 0.3 to 0.5 on both. The verdict is open. An O of s124 on the first star that is not displaced counts against
the stability of the displacement.

## Why a simulation cannot answer it

A simulation returns the verdict of the errors planted in it: leakage reads "hidden", a common bias "shared", a phase error "frame-dependent" where it displaces O. No model fits the retained counts of any star.

## Cost

- The first star alone: 6 to 8 credits, ceiling 13. The rest is spent only on a resolved verdict.
- Three jobs of 80 to 100 circuits on these stars billed 6 to 8 s. Expected here: 6 to 8 s a job, **12 to 16 credits together**. The runtime model gives 7.96 s a job.
- Ceiling 6.5 credits a job (13 s, cancel at 12 s), 26 together. It clears 1.5 times the modeled runtime. `garnet:mock` costs 0.

## Steps before a submission

1. Owner approval of the digest.
2. `garnet:mock`, one job: acceptance and the compile estimate only. The four jobs differ in seeds and qubits alone.
3. `garnet`, the two jobs of the first star, `first-a` and `first-b`, each collected before the next is sent, then the analysis. The jobs of the second star follow only when s124 or s808 on the first star reads frame-dependent, shared or hidden;
   they then ask whether the class holds on another star. A cancelled or failed job, a billing above 8 s, or a changed calibration set stops the sequence.
4. A new calibration set means `build --live`, a new digest and a new mock run. The approval of the first star covers that within the same limits; it ends if a qubit or coupler of the star drops out or the mock estimates more than 12 s.

## Mock run

Job `first-a` ran on `garnet:mock` on 2026-12-25 (UTC) in `results/iqm/runs/2026-12-25T005319Z-garnet_mock-a5-kernel-frames-garnet-first-a`: 100 circuits completed, 0 credits, compile estimate 8.29 s against 7.96 s
in the runtime model. The estimate of the mock runs above that of the chip: for the second-star case 8.12 s against 5.35 s, billed 6 s. The analysis refuses the run, as it must. The case rebuilt on the later calibration set passed its own mock run, `first-b` in `2026-12-25T041751Z-garnet_mock-a5-kernel-frames-garnet-first-b`, 11 s before the first paid job: completed, 0 credits, the same estimate. The vendor returns no compiled form, so one pulse
sequence for all frames rests on the submitted form and the vendor's published rule. The mock uses its own calibration set and keeps 25 percent of the shots, as its earlier runs did, so its counts say nothing about the chip.

## Result

Jobs `first-a` and `first-b` completed on calibration set `7e0a2ceb-14e5-4a6f-aa82-072e9751a054`: 6 s billed each, 6.00 credits together, 21.00 left. The rule was committed before the first job. Analysis: `analysis.json` in the run directory of `first-b`.

| Operand | O, compiled | F, frame mean | frame means by job | frames differ (level 0.005) | verdict |
|---|---:|---:|---:|---|---|
| s124 (exact 4) | -0.12 +- 0.26 | -0.41 +- 0.15 | -0.48, -0.34 | no (p = 0.0053) | quiet |
| s808 (exact 8) | -0.05 +- 0.13 | +0.08 +- 0.07 | +0.10, +0.06 | no (p = 0.086) | quiet |

- **The prediction failed.** O of s124 was predicted between +0.3 and +0.9 and reads -0.12, within one standard error of the exact value. By the rule stated before the run this counts against a stable displacement: the circuits are those that read
  +0.83 on 2026-11-28 and +0.41 on 2026-11-30, which lie 3.3 and 1.8 combined standard errors above this reading. The test is weak: at this run's error O lies 1.6 standard errors below the lower end of the prediction. "Not seen again" holds, "gone" is not shown. If the bias of November is gone, it belonged to a state of the chip or to a cause that
  this calibration removed; the run does not tell these apart.
- The registered error of F is that of the plain mean of the ten readings a job, while F is the ratio of the pooled counts. The error that belongs to that ratio is 0.147 for s124 and 0.067 for s808 (`pooled_error` in [contrast.json](contrast.json)): F of s124 is then 2.8 errors low instead of 2.7. The plain mean of the readings, -0.44 and +0.07, over the registered error gives 2.8 and 1.1. No
  verdict changes in either pairing. The registered numbers stay in the table; a later case registers the error of the ratio.
- **Averaging did not help here.** The compiled circuit lies nearer the exact value than the frame mean does. F of s124 is 2.7 standard errors low, below the threshold of 3.
- Controls: equal circuits agree (chi-square 9.4 on 20 and 12.3 on 12 degrees of freedom), and the kept share of frames scatters as that of equal copies does (ratio 1.07, p = 0.47).

Exploratory, read after the verdict:

- **The raw counts of the frames differ on both operands.** The registered test reads the spread of the ratio on 18 degrees of freedom. The selector counts of the ten frames of each circuit and job have 72: chi-square 189.8 for s124 (p = 10^-11.8) and 312.9 for s808 (p = 10^-31.0) at shot
  noise, 10^-3.8 and 10^-13.7 with the factor 1.54. Equal circuits, which stand among other neighbors, agree (4.9 and 12.3 on 12). The frames shift a selector probability by 0.010 (s124) and 0.014 (s808) beyond noise. Frames have one pulse sequence in the submitted form, so an error that
  depends on phases or on the state acts on this star. The published errors, relaxation among them, would spread the sent frames by 0.004 and 0.001 only. The test was chosen by a reader after the data; a confirming run registers it beforehand. Record: `frame_counts` in [contrast.json](contrast.json).
- "Frames differ" for s124 misses its level by 0.0003; leaving out one frame moves p between 0.003 and 0.043 (reader's computation). The factor 1.54 on the noise came from the November runs, and equal circuits show no excess here (0.47 per degree of freedom for s124). At shot noise alone the difference has p = 0.000007. The two sendings of one
  frame agree within 0.07 in both jobs, while frames range from -1.9 to +0.6. Frames of s124 therefore probably differ by about 0.5; a new run with a level set for its own noise would have to show it.
- The contrast of the compiled s124 circuits is 0.35, against 0.66 in both November runs (s808: 0.59 against 0.82 and 0.84, the first of them on another compiled form). That doubles the error of O and makes this run weaker than planned. **The published calibration does not explain it**
  (`scripts/iqm_kernel_contrast.py`, record [contrast.json](contrast.json)): a model with the gate, coherence and readout figures of each run and no fitted number gives 0.70 and 0.66 for the November runs, which measured 0.66 and 0.66, and 0.63 for this one, which
  measured 0.35. The fall of the listed CZ fidelities from 0.990-0.993 to 0.986-0.989 is inside that model. The extra loss is a factor 0.55 for s124 and 0.69 for s808. The herald also dropped more shots (0.78 kept against 0.89). Reset and herald settings equal
  those of 2026-11-30, and the calibration was younger than on that day (2 hours against 19).
- **Candidate: couplers that change between calibrations.** The set of the day before listed QB8-QB13 at 0.948 and QB8-QB9 at 0.935 (interleaved CZ fidelity). With that set the same model gives 0.12 for s124 and 0.58 for s808; the runs read 0.35 and 0.59, between the two sets. s124 plays 14 CZ on
  QB8-QB13, 10 on QB8-QB9 and 5 on QB3-QB8; s808 plays 4, 0 and 5. This is a hypothesis: two operands do not name the coupler. The set of the day before does not fit as it stands: with its values on QB8-QB13 and QB3-QB8, s124 reads 0.26 at most, whatever QB8-QB9 does. A loss on QB8-QB9 alone does not fit either, since s808 plays no gate there and fell too. Its test is a short CZ sequence on each of the three couplers in the same job. The second star read low as well on 2026-12-24 (0.41 and 0.68 against 0.60 and 0.79 in the model).

## Residual risk

- The verdict names a class and no mechanism.
- Coherent errors of the retained size read "frame-dependent" on s124 in 0.22 of the simulated stars; most others read "quiet", since the compiled circuit then happens to lie near its value.
- Four jobs run within minutes to hours. A change of the chip between them widens the error of O, shows in the frame means of the two jobs, and does not count as a difference between frames.
- The kept share of a circuit follows the circuit that ran before it (R squared 0.70 to 0.85 in the retained runs), so an excitation outlives the reset. The order is shuffled in every job, and equal circuits with different neighbors agree within 1.42 times shot noise there.
- A job cancelled at 12 s can bill up to 14 s (7.0 credits) with the documented stop latency. The sequence then ends, so the total stays below 27.
- A job that stops the sequence leaves one star with half its frames; that star is then reported without a verdict.
