# IQM Garnet: the A_5 complex kernel circuits on a second star, with gate-error probes

Status: written case awaiting the owner's approval. Nothing is submitted, the `garnet:mock` twin included. The bytes are built
on Garnet calibration set `092df1e6-353e-47ee-bec8-700b0bde5bd5` (read 2026-12-24T03:28Z). Garnet replaces its set about
daily, and a new set means a rebuild, a new digest and a fresh approval.

- Case directory: [a5-complex-kernel-garnet-star](../../cases/a5-complex-kernel-garnet-star/cases.json), built by
  `scripts/iqm_complex_kernel_star.py`.
- `cases.json` sha256 `e5a5649e7b1db11778cfda6e0f9e8fee23e53482c0f2ed9285c324fbc094e8e2`; `prediction.json` sha256
  `438eab73297bf880e5e29c61b2bfe6c4d673394f72c32242886019dc456a3169` (bound as `prediction_sha256`).
- Backend `iqm:garnet`, 0.50 credits per second. Balance 30.00 credits, expiring 2027-01-01T00:00Z (December 31, 4:00 PM
  Pacific), read 2026-12-24.

## Question

Ledger row A5-669 and its replicate read the complex nullity of e_1 + i e_18 (operand s124, exact value 4) above 4 on one star
of four qubits (QB13, QB3, QB8 and QB9). Do the same pulses read it above 4 on a star that shares no qubit with the first one,
and do the coherent gate errors measured in the same job account for the reading?

| Run | s124 before the null subtraction | s124 after it | s808 null (exact 8) |
|---|---:|---:|---:|
| 2026-11-28, set a8782702 | 4.83 +- 0.11 | 4.70 +- 0.13 | 8.13 +- 0.08 |
| 2026-11-30, set 3dc26f68 | 4.41 +- 0.14 | 4.79 +- 0.17 | 7.62 +- 0.09 |

The second run's displacement after the subtraction rests in part on its null reading of 7.62, which lifts every operand (s412
reads 12.74 there). Before the subtraction the displacements are 7.5 and 2.9 standard errors, so the rule below reads both.

## What is known without a new run

- The circuits are exact: without noise the 80 retained circuits read 16, 12, 4 and 8 (`moved_operand` requires each selector
  difference to 1e-9). The encoding is no candidate mechanism.
- The calibration model (depolarizing gates, idle relaxation, readout) reads s124 at 3.88 to 3.95, below 4, on both stars.
- Exploratory (outside this repository's records, no prediction made beforehand): one fixed over-rotation per qubit, one fixed
  Z rotation per qubit and coupler and one fixed conditional phase per coupler, with a free CZ loss, were fitted to the retained outcome counts of
  each run without s124. They predict s124 at 3.6 and 4.1 after the subtraction against 4.7 and 4.8 measured, and leave a chi-square per degree of
  freedom of 23 and 14. The fits ask for 2.5 to 3.8 times the calibrated CZ loss.
- A uniform PRX under-rotation of 1 percent raises s124 by about 0.4 (audit of the first case), so an unmeasured gate error
  would leave a repeated displacement without a reading. The probes measure it in the job.

## Design

- **Kernel circuits**: the 80 circuits of the replicate in its order, qubit n of its star replaced by qubit n of the new
  star. Angles, phases, gate order and layout stay byte-equal. A recompile is excluded: the retained cases no longer rebuild
  byte for byte under the present pins (qiskit 2.6.2).
- **Star**: of the 20 stars that share no qubit with the first one, the smallest planned standard error of the subtracted s124 reading.
  The build picks QB16 with leaves QB11, QB17 and QB20.
- **Probes**: ten circuits before the kernel circuits and the same ten after them in reverse order.
  - One train of 21 quarter-turn PRX pulses on the four qubits at once: 1 percent of over-rotation moves P(1) by 0.14 to 0.15.
  - Per coupler, three trains of 16 CZ gates between two quarter turns, which read the Z rotation per CZ of the leaf (center in 0), the same with the
    center in 1 (adds the conditional phase), and that of the center (leaf in 0). A phase of 0.01 rad per CZ moves P(1) by 0.06 to 0.07.
- 100 circuits at 5,200 shots, heralding `zeros`, one active-reset cycle (`iqm_signed_probe.OPTIONS`).

## Preregistered rule

Bound in `prediction.json` (`s124`) and implemented by `decide`. The thresholds are those the replicate's case stated.

- **No reading** when the null exceeds 0.08 or the sentinel's drift exceeds 5 standard errors.
- **Displacement** against the exact 4: *recurs* when the reading lies at least 3 standard errors above 4 both before and after the null
  subtraction; *does not recur* when both lie within 2; otherwise *unresolved*.
- **Account** against the reading that the calibration model gives with the measured gate errors: *beyond the measured errors* at 3 or more in both;
  *within* when both lie within 2; otherwise *unresolved*.
- Reported, deciding nothing: the A5-669 verdict on the three strata, and each probe's size recomputed at three times the calibrated CZ loss.

## What each outcome changes

| Outcome | Change |
|---|---|
| does not recur | The boundary of `iqm-garnet-a5-complex-kernel-nullities` names the first star as the seat of the displacement; later A_5 cases on Garnet leave that star or carry a second one |
| recurs, within the measured errors | The displacement is a coherent gate error; later cases carry the probes and compensate PRX amplitude and Z frames before they compile |
| recurs, beyond the measured errors | The displacement follows the 29-CZ circuit on two disjoint stars; later cases shorten that circuit or twirl its CZ gates, and no further star is tried |
| unresolved or no reading | The boundary stays as it stands, and the case is not repeated on this balance |

## Prediction and power

- The calibration model reads 3.88 before and 3.92 after the subtraction: "does not recur; within the measured errors".
- Planned standard errors are 0.17 and 0.20 at the kept-shot floor of one half, and about 0.13 and 0.15 at the 0.89 kept in both retained runs.
  A repeat of the first run's displacement lies 6.5 and 4.6 standard errors above 4. A repeat of the second run's 0.41 before the
  subtraction lies 3.2 above, near the threshold, so a displacement of that size may read "unresolved".
- Planted checks (`tests/test_iqm_complex_kernel_star.py`): the model device reads "does not recur; within"; a device with planted PRX, Z and
  conditional-phase errors has each one recovered and reads "recurs; within"; a shift of the s124 circuits alone reads "recurs; beyond"; a moved null
  gives no reading; a circuit without one CZ fails the exact check.

## Why a simulation cannot answer it

A simulation holds the errors it is given. The model with the calibrated errors and the exploratory fits both miss the retained readings, so
the cause lies in something they omit, and only the chip shows whether it stays on one star.

## Cost

- Expected execution 7.89 s and runtime 8.32 s (`size_job`, billing v4), billed as 9 s: 4.5 credits.
- Ceiling 10.5 credits (21 s, cancel at 20 s), which clears 2.2 times the expected runtime by 1.7 s. `garnet:mock` costs 0.
- The first run billed 8 s against an expected 7.5 s and the replicate 6 s against 5.1 s.

## Steps before a submission

1. `check` in `iqm-pin` on the compute workstation.
2. Owner approval of the digest for `garnet:mock`; `submit --dry`, submit, `collect`: acceptance and the compile estimate only.
3. Owner approval of the same digest for `garnet` with `--max-credits 10.5`; `submit --dry`, submit, `collect` at once.
4. A new calibration set means `build --live`, a new digest and a new approval.

## Retention plan

The run directory, its analysis and the case directory enter `docs/state/research_state.json` in the change that retains them. The claim
and any change of the A5-669 boundary follow in a later change.

## Residual risk

- One second star separates "this star" from "not only this star". It gives no rate over the chip.
- Three of the new star's qubits (QB11, QB16 and QB17) read a non-linear PRX train on set a18a947f of 2026-10-25. The PRX train here reads one length, so a
  non-linear over-rotation enters as its mean over 21 pulses.
- The probes read each coupler alone. Crosstalk between gates that run at the same time, and leakage, stay unmeasured and read as "beyond the measured errors".
- A probe slope assumes the calibrated CZ loss. At three times that loss the sizes grow by up to 25 percent, which the analysis reports.
- No same-day control runs on the first star; its two readings are 26 days old.
