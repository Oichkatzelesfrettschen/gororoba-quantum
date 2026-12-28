# Belenos and Tuna-17: state on 2026-12-27 and the next run of each

Design only: nothing is submitted, booked or approved, and every job waits for the owner's approval of a written case
([AGENTS.md](../../AGENTS.md#hardware-services)). Values marked **read** come from the provider, **run** from retained
runs, **computed** from [power.py](../evidence/belenos-tuna-next/power.py) (record
[result.json](../evidence/belenos-tuna-next/result.json), `--check` replays it) and **assumed** from no measurement.

## Recommendation

- **Tuna-17:** a CZ count ladder on one star, after the device returns and after the Garnet ladder it repeats has read.
- **Belenos:** the [retained runs](../evidence/belenos-mitigation-pair/README.md) show that on 2026-11-28 the server's
  default divided each mode's count by the calibration's `t_out`. Whether today's server still does is the question of
  the [mitigation pair](../design/belenos-mitigation-pair-case.md), written and not approved.

## Machine state (read 2026-12-27, UTC)

| Item | Belenos | Tuna-17 |
|---|---|---|
| Status | `running` at 19:52; a plan needs `--admit-status running` | `offline` at 19:53 and 20:01 |
| Queue | own: 0 running, 0 waiting; limits 1 and 1 | own: 0; all users: 6 jobs, waiting 53,260 to 312,432 s (19:53) |
| Last calibration | no time is published | none readable: the T1 and readout panels return no series over 48 h |
| Figures | HOM 88.2 %, g2 1.1 %, transmittance 5.57 %, largest dark count 43.6 /s | none published; dashboard notice of 2026-10-22 withholds them |
| Job limits | 300 s; 24 modes, 12 source modes | 131,072 shots, 300 s, 5 jobs a batch |
| Next event | maintenance 2027-01-07, 08:30 to 11:30 (the record gives both `Z` and Europe/Paris) | none published |

Ascella reads `maintenance` and no availability since 2026-12-23.

**Quota.** The public offer list, read at 20:01, gives the free plan 600 QPU seconds a month on QPUs. The three December
runs retained under [results/quandela/runs](../../results/quandela/runs) report 109, 139 and 43 s, so 291 s are used and
309 s are left, as far as this account token sees. The month's zone is not stated; the earlier candidate ends it at
2026-12-31T23:00. Tuna-17 charges 0 credits in the retained
[ledger](../evidence/quantum_inspire/usage.json) of 2026-11-29; the newest job the service lists is of 2026-11-24, and
the live ledger read did not answer within 150 s.

## What the retained data already answer

| Question | Answer | Record |
|---|---|---|
| Three-photon suppression law on Belenos | suppression as the indistinguishable forecast predicts | [case](../design/belenos-suppression-law-case.md) |
| Two-photon overlap inside compiled circuits | unresolved: the spread between served meshes swamps it | [case](../design/belenos-associator-visibility-case.md) |
| Does a seed return its mesh and its error | yes over 51 h: share slopes 0.96 to 1.06, correlations 0.975 to 0.995 (exploratory) | [recurrence](../evidence/quandela/seed_recurrence.json) |
| Did routing return after 2026-11-28 | yes on the circuits of December | [gauge ring](../evidence/quandela/gauge-quench/README.md), [input override](../design/belenos-input-override-case.md) |
| Does a rank or nullity question need Belenos | no: all 29 ledger rows read are closed to it | [candidates](../design/belenos-a5-job-candidates.md) |
| Do the Ascella A_5 slice data separate A_5 from A_4 | no | [crosschecks](../evidence/a5-photonic-crosschecks/README.md) |
| CZ cost on a Tuna-17 superposition | retention 0.9654 a gate at depths 1, 5, 9; not split by qubit state | [Tuna-17](quantum_inspire/tuna-17.md#box-kite-t0-depth-ladder) |
| A 50 Hz line in the shot record | detected in 72 of 159 jobs before 2026-10-18; cause inferred | [Tuna-17](quantum_inspire/tuna-17.md#shot-order-a-50-hz-line) |
| Readout depends on the other qubits' state | yes on q13 | [Tuna-17](quantum_inspire/tuna-17.md#readout-context) |

The other shot-record questions (other lines, state carried from shot to shot, contrast resolved by line phase) read
retained lists and need no job.

## Tuna-17: what does a CZ cost a qubit whose partner is 1

**Question.** With its partner in 1, does a qubit lose more excitation to a CZ than to the same time at rest?

**Why it matters.** On Garnet, bare gates cost the center qubit 0.019 a gate where pulsed trains give 0.05 (branch
`iqm/coupler-copies`, commit ccba96773, `docs/evidence/iqm-garnet-shared-errors/README.md`; one star, two days,
exploratory). A second chip with other couplers separates a property of the gate from one of that star. A found rate
enters the Tuna noise model, which now holds one retention number a gate.

**Circuits.** Center q4, couplers 4-1, 4-7, 4-8. Gate counts 0, 1, 2, 4, 8, 16 as in the Garnet plan. Four settings:
coupler 4-1 bare; 4-1 with pulses between the gates; three couplers with pulses; a wait of 3 cycles (60 ns) in place of
each gate as the control. Partners start in 1 in every circuit, so no arm reads a partner in 0. The center ends in 0
and in 1, and each circuit runs twice in reversed order: 42 distinct circuits (the settings coincide at count 0), 84
runs, 8,192 shots, raw shots kept. The pulse sequence is the
Garnet builder's (`scripts/iqm_gate_loss_case.py` on that branch); its cancellation of the loss phase on Tuna's
pulse set needs a two-qutrit check before the case is built (**assumed** below).

**Prediction.** In at least one pulsed setting (4-1 alone, or the three couplers together) the center loses 0.007 or
more a gate beyond the wait setting. **Control:** the wait setting. The three-coupler setting does not name a coupler.
**Falsifier:** in both pulsed settings the loss plus 3 standard errors
stays below 0.007, in a job that is not void. A loss that is only undetected leaves the question open. With the errors
of the table this needs an offset near 0.015; at 0.03 it seldom refutes one, even when the gates lose nothing. **Void:** the center's prepared-1
reading under 0.8, or a scatter between copies above 0.05.

**Power** (**computed**; normal approximation, detection at 3 errors, false positive 0.0027 a test and up to 0.0054 for the two; the offset is an
**assumed** scatter beside shot noise, 0.03 being the depth-9 batch-to-batch scatter of the box-kite follow series; T1
22.9 us and P(1\|1) 0.959 are **run**). "Batch" averages the offset over all four copies of a point; "circuit" keeps it
through the repeat, which a fixed offset of a circuit does:

| Loss a gate | Offset | Pulsed, batch | Pulsed, circuit | Bare, batch |
|---:|---:|---:|---:|---:|
| 0.003 | 0.015 | 0.74 | 0.34 | 0.12 |
| 0.007 | 0.015 | 1.00 | 1.00 | 0.19 |
| 0.007 | 0.03 | 0.88 | 0.48 | 0.14 |
| 0.014 | 0.03 | 1.00 | 1.00 | 0.19 |

Equal bare gates add their loss amplitudes or cancel them by an unknown phase, so the bare setting decides nothing alone.

**Limits.** Tuna-17 reads two levels and has no pulse to level 2, so the run measures a total state-dependent loss and
cannot name the way out.

**Cost.** 0 credits. A batch of 5 (`wave-v1`) holds 3 ladder circuits and the readout pair: 28 batches, 140 jobs, about
970 s of execution by the fit of 2.6 s plus 0.53 ms a shot, and ten waves with a 60 s pause (**computed** from the run
fit). The device queue after an outage sets the wall time.

**Free data first.** Of 7,315 retained `.cq` files under `results/quantum_inspire`, 871 hold two or more CZ and none
of those is made of X, CZ, wait and measure alone, so no retained file is a CZ train on a basis state (a scan of gate
names; circuits stored in another form are not covered). The Garnet ladder job is the gate: a loss that vanishes there
leaves this run nothing to repeat.

**Rejected for now: known Pauli frames to reveal one gate's phase.** The finding is one exploratory job on one
`ibm_kingston` placement (same branch, `docs/evidence/kingston-frame-angle`). Its next check is the coupler it names, or
retained IBM kernel jobs without shots. On Tuna-17 one-phase models of the null offset have not been adequate
([line phase](quantum_inspire/tuna17-null-rotation-scan-line-phase.md),
[phase scan](quantum_inspire/tuna17-null-phase-scan-2026-11-21.md)).

## Belenos: does the default mitigation set the size of the mesh error

**Free data first: does a mesh keep its error.** The weekly maintenance is on Thursday
([capabilities](quandela/belenos-capabilities.md)), so the retained runs of 2026-11-28 and 2026-12-22 already span
three scheduled windows, and recurrence is a question for retained counts, not for a new job. Meshes 14a96ca6 and
29dc6ef8 (input 20) ran on 2026-10-18 (belenos_mesh job-16), 2026-11-28 (job16 replay, its nine settings after the
first) and 2026-12-22 (input override). The distance from ideal (total variation on the light cone) reads 0.106 to
0.131 in November ([replay findings](../design/belenos-job16-replay-case.md#findings-run-of-2026-11-28)) and 0.064 to
0.082 in December ([input override](../design/belenos-input-override-case.md)), so something moved.
An exploratory computation of 2026-12-23 on these counts, without a retained script, answers half of the question:
outside the two brightest modes the errors of November and December correlate at 0.997 and 0.996, and December's are 0.61
and 0.62 times November's. By a reader's recomputation the two meshes share one pattern (correlation 0.999), so they are
one line of evidence, and modes 22 and 23, beside the lit modes 20 and 21, hold 88 % of November's dark light; without
them the slopes are 0.95 and 1.04. So **two outputs shrank and the rest kept its size**. The next step retains the table
by mode. The [persistence case](../design/belenos-mesh-persistence-case.md) holds that this two-output circuit
shows little of a mesh error; patterns that do not resolve from shot noise end this line.

**Read since, without a job (2026-12-27).** The [retained-run read](../evidence/belenos-mitigation-pair/README.md) replays
the computation above, finds the shrinkage in modes 22 and 23, and reads the default mitigation off the `[]` job of
2026-11-28 as a division by `t_out`. The [case](../design/belenos-mitigation-pair-case.md) replaces the design below.

**Question of the job.** On one served mesh, does DetectorBalancing (the server default) change the dark light? The
retained jobs omit the `mitigations` key, so all ran the default, and no retained pair on these meshes separates it.
The laptop cannot: the balancing runs in the service, on detector figures of the day. A difference would make a change
of mitigation or service version a rival to a change of the chip between November and December. The photons are single,
so the run shows classical-wave interference and claims nothing quantum.

**Circuits.** The retained circuit, input 20 and seeds of the input-override job, 10,000 samples a setting, three
settings a mesh. The opening setting is dropped, so one mesh has two judged settings and the other three. One seed, circuit and input return
one served mesh within and across jobs; a returned mesh that differs voids the arm. The mitigation list is shared by a
job, so two jobs run back to back: `mitigations: []` and the key omitted. The default arm returns corrected estimates
with drawn noise, not detector records.

**Prediction.** The dark light of the two arms differs by a factor under 1.3 on each mesh. **Falsifier:** 1.3 or more on
both meshes (**assumed** threshold). **Control:** the `[]` arm, and the routing-health gate.

**Power** (**computed**, to second order in the angles, coupler error 0.060 rad on every coupler as the
[noise model](../evidence/quandela/noise-model/README.md) directs, 10,000 samples a setting):

| Mesh | Light outside the two lit modes | Its shot error | RMS distance, error recurs | RMS distance, drawn anew |
|---|---:|---:|---:|---:|
| 14a96ca6 | 0.029 | 0.0017 | 0.0024 | 0.0154 |
| 29dc6ef8 | 0.030 | 0.0017 | 0.0024 | 0.0179 |

A factor of 1.3 on 0.029 is about 0.009, over three standard errors of a difference of two settings; the retained runs
of December read more dark light, 0.042 and 0.040. The pair tests the default of its own day: arms that agree do not
exclude a change of the service since November. The computation
holds mesh error and shot noise alone: dark counts, leaked light, detector drift and the noise the balancing draws add
to both, so the thresholds are design values and the retained comparison calibrates them first.

**Cost.** About 43 s a job by the retained job of the same shape, under 100 s for both, inside one month's 600 s and
inside the 309 s left of December. **Condition:** results are licensed for internal use under the terms read by the
procedure, so a new run stays in private storage until Quandela answers the publication question or the owner decides
otherwise.

**Why not the other ideas.** Coherent against distinguishable photons on a signed block: the ideal is a laptop's answer,
suppression-law data already show interference at the forecast level, and the in-situ overlap case was lost to mesh
spread. A CZ or T1 question has no meaning on this chip.

## Decisions for the owner

1. Decided 2026-12-27: the mitigation pair is prepared as a case, kept private, and waits for its own approval.
2. Tuna-17 ladder: have a session write the case now (recommended: it needs no device and no approval to write), or wait
   for the Garnet result. Where it stands behind other Tuna-17 work waiting on the device is the owner's order.
