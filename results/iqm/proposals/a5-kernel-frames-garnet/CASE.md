# IQM Garnet: the A_5 kernel circuits in random Pauli frames on two stars

Status: built, awaiting the owner's approval. Nothing is submitted.

- Case directory: [a5-kernel-frames-garnet](../../cases/a5-kernel-frames-garnet/cases.json), built by `scripts/iqm_kernel_frames.py`.
- `cases.json` sha256 `4d6b3d9fda34b4f103a5c3711fa6b82c9c0470edd07bf132509f258f9d73c276`; `prediction.json` sha256
  `833a9300c3cbc6907d2f1241f9499300e6d19661a320ecf3ca1d985e3c9d83e7` (bound as `prediction_sha256`).
- Calibration set `092df1e6-353e-47ee-bec8-700b0bde5bd5`, the set of the second-star run of 2026-12-24.
- Backend `iqm:garnet`, 0.50 credits per second. Balance 27.00 credits, expiring 2027-01-01T00:00Z (December 31, 4:00 PM Pacific), read 2026-12-24.
- Design, reviews and simulated rates: [pauli-frame-spread.md](../../../../docs/design/pauli-frame-spread.md).

## Question

Before any subtraction the reading of s124 lay 0.83, 0.41 and 0.43 above its exact value 4 in three runs, and the reference s808 lay 0.13 above, 0.38 below and 0.41 above its value 8. Does such a bias belong to
the compiled circuit, so that the mean over equivalent circuits removes it, or does every equivalent circuit carry it?

## Jobs

Four jobs, `first-a`, `second-a`, `second-b` and `first-b`, each 96 circuits x 5,000 shots on one star: first QB13, QB3, QB8, QB9; second QB11, QB17, QB16, QB20. A job holds two copies of the
eight compiled selector circuits and ten random frames of each, new in every job, in two shuffled blocks. The seeds are indices 41 to 44 of an ANU draw. Heralding on zeros and one active reset cycle, as in the
earlier runs.

The builder refuses a circuit pair whose noiseless selector difference is not the exact one. All frames of a circuit have one pulse pattern.

## Rule, fixed before the run

Per star and operand, from two jobs: O is the reading of the pooled copies and F the mean over 20 frames, both less the exact value, with variance 1.54 times shot noise and, for F, the scatter of the frames
where that is larger. Each is displaced at 3 standard errors and at least 0.3.

| O | F | Verdict |
|---|---|---|
| not displaced | not displaced | quiet |
| displaced | not displaced, frames scatter at level 0.005 | frame-dependent |
| displaced | not displaced, no scatter | unresolved |
| displaced | displaced, same side | shared |
| not displaced, or on the other side | displaced | hidden |

Copies that disagree beyond 1.54 per degree of freedom at level 0.001 void that operand on that star.

**Prediction.** O of s124 lies between +0.3 and +0.9 on the first star, and its frames spread by 0.3 to 0.5 on both. The verdict is open. An O of s124 on the first star that is not displaced counts against
the stability of the displacement.

## Why a simulation cannot answer it

A simulation returns the verdict of the errors planted in it: leakage reads "hidden", a common bias "shared", a phase error "frame-dependent" where it displaces O. No model fits the retained counts of any star.

## Cost

- Three jobs of 80 to 100 circuits on these stars billed 6 to 8 s. Expected here: 6 to 8 s a job, **12 to 16 credits together**. The runtime model gives 7.94 s a job.
- Ceiling 6.5 credits a job (13 s, cancel at 12 s), 26 together. It clears 1.5 times the modeled runtime. `garnet:mock` costs 0.

## Steps before a submission

1. Owner approval of the digest.
2. `garnet:mock`, one job: acceptance and the compile estimate only. The four jobs differ in seeds and qubits alone.
3. `garnet`, the jobs in order, each collected before the next is sent. A cancelled or failed job, a billing above 8 s, or a changed calibration set stops the sequence.
4. A new calibration set means `build --live`, a new digest and a new approval.

## Residual risk

- The verdict names a class and no mechanism.
- Coherent errors of the retained size read "frame-dependent" on s124 in 0.30 of the simulated stars; most others read "quiet", since the compiled circuit then happens to lie near its value.
- Four jobs run within minutes to hours. A change of the chip between them shows in the copies.
- A job that stops the sequence leaves one star with half its frames; that star is then reported without a verdict.
