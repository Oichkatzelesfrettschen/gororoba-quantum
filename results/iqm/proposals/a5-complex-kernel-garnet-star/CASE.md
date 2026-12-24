# IQM Garnet: the A_5 complex kernel circuits on a second star, with gate-error probes

Status: written case awaiting the owner's approval. Nothing is submitted, the `garnet:mock` twin included. The bytes are built
on Garnet calibration set `092df1e6-353e-47ee-bec8-700b0bde5bd5` (read 2026-12-24T03:28Z). Garnet replaces its set about
daily, and a new set means a rebuild, a new digest and a fresh approval.

- Case directory: [a5-complex-kernel-garnet-star](../../cases/a5-complex-kernel-garnet-star/cases.json), built by
  `scripts/iqm_complex_kernel_star.py`.
- `cases.json` sha256 `1572e08c940520e6366e300e8703d39e84b187e1f2e607bce3aede34cbbd2fa1`; `prediction.json` sha256
  `30bce88ee1ecd0d0cca74f6e9232788de0fcb2cb8e8b1fa19394d73a99fbeca1` (bound as `prediction_sha256`).
- Backend `iqm:garnet`, 0.50 credits per second. Balance 30.00 credits, expiring 2027-01-01T00:00Z (December 31, 4:00 PM
  Pacific), read 2026-12-24.

## Question

Ledger row A5-669 and its replicate read the complex nullity of e_1 + i e_18 (operand s124, exact value 4) above 4 on one star
of four qubits (QB13, QB3, QB8 and QB9). Do the same pulses read it above 4 on a star that shares no qubit with the first one?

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
- Garnet's `drag_crf_sx` implementation plays a quarter turn as one SX pulse and every other angle as two SX pulses with Z frames
  (`docs/notes/iqm/docs/iqm-pulse/api/iqm.pulse.gates.prx.PRX_CustomWaveformsSX.md`). The coherent audit of
  `iqm_complex_kernel_case.py` scales the angle of each PRX instead, so its rows, those of `coherent_audit` here included, misstate the effect of a
  pulse error. Computed on the new star before the subtraction, a uniform error of -2 percent moves s124 by -0.32 with SX pulses and by +0.83 with scaled
  angles; +2 percent moves it by +0.14 and -0.38.
- Exploratory (no prediction made beforehand, outside this repository's records): SX over-rotation per qubit, Z rotation per qubit and coupler,
  conditional phase per coupler and a free CZ loss were fitted to the outcome counts of each run without s124. They predict s124 after the subtraction at 3.56
  for the first run (4.70 +- 0.13 measured) and at 4.56 for the second (4.79 +- 0.17). Leakage of the center or the leaf changes neither by more than 0.13. Every fit leaves a
  chi-square per degree of freedom of 12 or more, so no error model here is good enough to correct a reading, and the rule uses none.

## Design

- **Kernel circuits**: the 80 circuits of the replicate in its order, qubit n of its star replaced by qubit n of the new
  star. Angles, phases, gate order and layout stay byte-equal. A recompile is excluded: the builder now returns other gate
  sequences for s124 and s412 than the retained files hold (both cases, both hosts, 2026-12-24; cause open).
- **Star**: of the 20 stars that share no qubit with the first one, the smallest planned standard error of the subtracted s124 reading.
  The build picks QB16 with leaves QB11, QB17 and QB20.
- **Probes**: ten circuits before the kernel circuits and their partners of opposite sign after them in reverse order. They are reported and decide nothing.
  - Trains of 21 and of 23 quarter-turn pulses on the four qubits at once, for the over-rotation of each SX pulse.
  - Per coupler, trains of 16 CZ gates between two quarter turns, whose last one has phase +90 or -90 degrees: the Z rotation per CZ of the leaf (center in 0), the same with the
    center in 1 (adds the conditional phase), and that of the center (leaf in 0).
  - Half the difference of the two signs gives the size through an arcsine, so a readout offset cancels; half their sum is reported against its modeled value.
- 100 circuits at 5,000 shots, heralding `zeros`, one active-reset cycle (`iqm_signed_probe.OPTIONS`).

## Preregistered rule

Bound in `prediction.json` (`s124`) and implemented by `decide`. The thresholds are those the replicate's case stated.

- **No reading** when the null exceeds 0.08, the sentinel's drift exceeds 5 standard errors or the s124 visibility is unresolved.
- **Recurs** when the reading lies at least 3 standard errors above 4 both before and after the null subtraction.
- **Does not recur** when both lie within 2 standard errors of 4.
- **Unresolved** otherwise, a reading far below 4 included.
- Reported, deciding nothing: the A5-669 verdict on the three strata and the probes.

## What each outcome changes

| Outcome | Change |
|---|---|
| recurs | The boundary of `iqm-garnet-a5-complex-kernel-nullities` states that the displacement appears on two disjoint stars, so the tolerance of 2.0 stays the finest reading this circuit supports on Garnet |
| does not recur | The boundary names the first star as the seat of the displacement, and a finer reading of N_c on another star becomes admissible |
| unresolved or no reading | The boundary stays as it stands |

In each case the probes give the first retained Z rotation and conditional phase per CZ on Garnet, which the audits of the retained Garnet cases assume. No
later A_5 case on Garnet is planned, and the balance expires on December 31.

## Prediction and power

- The calibration model reads 3.88 before and 3.92 after the subtraction: "does not recur; within the measured errors".
- Planned standard errors are 0.17 and 0.21 at the kept-shot floor of one half, and about 0.13 and 0.16 at the 0.89 kept in both retained runs.
  A repeat of the first run's displacement lies about 6 and 4 standard errors above 4. A repeat of the second run's 0.41 before the
  subtraction lies 3.1 above, near the threshold, so a displacement of that size may read "unresolved".
- Planted checks (`tests/test_iqm_complex_kernel_star.py`): the model device reads "does not recur"; a shift of the s124 circuits reads "recurs" or "unresolved" by
  its size; a moved null or a lost visibility gives no reading; the probes recover planted errors up to 0.035 and 0.05 with a readout offset of 0.03; a circuit without one CZ fails the exact check.

## Why a simulation cannot answer it

A simulation holds the errors it is given, and no model above fits the retained counts. Only the chip shows whether the reading stays on one star.

## Cost

- Expected execution 7.59 s and runtime 8.03 s (`size_job`, billing v4): 9 or 10 billed seconds, 4.5 to 5 credits.
- Ceiling 10.5 credits (21 s, cancel at 20 s), which clears 2.2 times the expected runtime by 2.3 s. `garnet:mock` costs 0.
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
- A gate error of the new star can displace s124 by itself: a Z rotation of 0.03 rad per CZ on every qubit moves it by +0.27 before the subtraction and
  by 0.00 after it. "Recurs" therefore reads "again on other qubits", never "from one common cause".
- A drift with a maximum at the center of the job passes the sentinel up to 5 standard errors and can move s124; the mirrored order cancels a linear drift alone.
- Three of the new star's qubits (QB11, QB16 and QB17) read a non-linear PRX train on set a18a947f of 2026-10-25.
- The PRX trains run on the four qubits at once, so they include the crosstalk of simultaneous pulses. Leakage stays unmeasured.
- No same-day control runs on the first star; its two readings are 26 and 24 days old.
