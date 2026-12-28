# Case: a repeated 1 against the time between reads, q147 and the carrier qubits of ibm_kingston

Status: written, under revision, and not ready for approval: a review of 2026-12-28 found that the decision rule can
report a wrong carrier ([below](#open-before-approval)). No job, dry run or quota read has been made. Plan records:
[primorial-q147-persistent-excitation](../../docs/state/plans/open/primorial-q147-persistent-excitation.json) and
[primorial-coherent-device-question](../../docs/state/plans/open/primorial-coherent-device-question.json).

## What it follows

The [two-read control](../../docs/evidence/primorial_cover/q147-remeasure/README.md) measured, on ibm_kingston, a
second read on q147 that repeats a first 1 in 0.815 of shots, and a readout that moves population both ways. A later
offline test on retained shots
([the lifetime record](../../docs/evidence/hardware-residuals/ibm-lifetime/README.md), sha256
`80fcb834a33a2cfb5b05fec26829f24bdb32422150857b8368f2b3b8d09d0b91`)
ends "not identifiable from the retained shots",
withdraws the ground against driven contrast, names qubit 58 as the strongest carrier and puts q147's slope from one
shot to the next at 0.008 (0.006) at 98 us.

## Question and why simulation cannot answer it

Does a repeated 1 decay with the time between the two reads as a level-1 population does (T1), faster, or not at all,
and does an x between the reads move it? The calibration noise model starts each shot from the reset state and
misassigns reads independently, so it predicts no dependence between reads beyond decay of a prepared state.

## Qubits

| Qubit | Reason | Planning slope between consecutive shots of one ground-read PUB (retained state-prep runs) |
| --- | --- | --- |
| 147 | the plan's subject: within-shot persistence 0.815 | 0.055, ground-read fraction 0.004 pooled (0.024 in the two-read job, the value planted), unstable across runs |
| 58 | strongest carrier of the lifetime test and of the state-prep runs | 0.69 |
| 16 | second carrier by covariance in the state-prep runs | 0.56 |
| 62 | third; small ground-read fraction (0.017), so a distinct population scale | 0.54 |
| 145 | fifth by covariance (three runs); q35, fourth, reads 0.20 and is left out for its smaller slope | 0.45 |
| 71 | seventh, repeating across six runs; q85, sixth, is left out with three runs; the arms disagree (0.28 and 0.41) | 0.28 |

The slopes are exploratory and unretained: an ad hoc scan of the ground-read PUBs pooled every repetition delay of those
runs, and no script or record keeps it. They were read from the records that selected the qubits, so the run's slopes are expected to be
smaller. No pooled slope enters a verdict.

## Arms, times and shots

Part W, two reads inside one circuit. The number of measurements is two in every circuit and the statistic is formed
inside one shot, so no circuit order enters. Six circuits without feed-forward, each on all six qubits in one PUB,
16384 shots, repetition delay 20 us, in two jobs: N is static, and F puts a gate after a measurement, which
`local_compute.is_dynamic` classifies dynamic.

| Circuit | Steps | Times tau |
| --- | --- | --- |
| N | measure, delay tau, measure | 0, 4, 32, 128, 384 us |
| F | measure, delay, x, measure | 4 us before the x |

Arm F waits before its x. A ring-down of the readout resonator leaves photons that shift the qubit frequency while
they last, so an x that follows the read at once can fail and read as a carrier the x does not move. No linewidth is
published for Heron r2; the values for other devices put the photon life under 0.1 us (inference, from
[the readout resonator note](../../docs/notes/ibm_quantum/heron-r2-readout-resonator.md)). The delay of 4 us is long
against that and short against a T1 of 350 us, and arm N at 4 us is its control.

Part B, across the reset. One circuit per job, one measurement per shot, the gap set by the repetition delay: the
`state-prep-control` arms `prep0` and `x_history`, each alone in its job, at gaps of 32, 64, 128 and 256 us
(repetition delay = gap minus the circuit: 29.8, 61.8, 125.8, 253.8 us), 32768 shots, eight jobs. A prepared-1 arm
(x, measure) is left out: `state_prep_arms()` refuses `x` alone.

The two circuits of Part B share no job, so the estimator rests on the order of shots inside one PUB. IBM documents
column-wise execution and guarantees no order; with one circuit per job the next shot is the next execution of the
same circuit, and that assumption is stated, not verified.

## Model

With c = 1 - e01 - e10 (e10 = P(1|0), e01 = P(0|1)), p the excited fraction before the first read, m = e10 + c p the
read fraction, s the survival of one read (and reset) and T the lifetime:

- Part W: `D_w(tau) = P(m2=1|m1=1) - P(m2=1|m1=0) = c [c p (1-p) / (m (1-m))] s exp(-tau / T)`, the baseline
  `P(m2=1|m1=0)` reported beside it.
- Part B: `D_b(g) = cov(x_j, x_j+1) / (m (1-m))` with the same factors, its baseline the mean of the product at shot
  offsets of at least 2 ms.

## Decision rule

The thresholds are those of [prediction.md](../../docs/evidence/q147-read-gap/prediction.md), committed before any
power was computed, with its recorded revision of the Part W sign rule. Presence D / se > 3; the lifetime interval from
`A exp(-k t)` over the times of the arm (five in Part W, four in Part B). Part B sign: D / se of `x_history` at 32 us below -3 reads level 1 carries, above +3
a carrier the x does not move. Part W sign: only when `P(m2=1|m1=1)` of N at tau = 4 us exceeds 0.5 by 3 se,
`F1 = P(m2=1|m1=1)` of arm F below 0.5 by 3 se reads level 1 carries and above 0.5 by 3 se a carrier the x does not
move. The x of Part B follows its read with no delay (the `x_history` arm has none), so a positive Part B sign rejects
level 1 only when arm F on the same qubit reads the same.

| Outcome, per qubit | Rejects |
| --- | --- |
| level 1 by the sign rule, T on the T1 scale | a level-2 population and a persistent readout fault as the carrier |
| a carrier the x does not move | level-1 excitation as the carrier |
| Part W present at 0, no sign verdict because the class reads near ground at 4 us | nothing about the level; the lifetime verdict carries the outcome |
| T shorter than 0.6 T1 | decay of a level-1 population; a ring-down of the readout resonator or a level of shorter life stays |
| no decay on the T1 scale | any state decaying on the T1 scale |
| Part W present and Part B absent | a carrier that survives the reset and repetition delay |
| Part B absent on q147 | nothing: see the power below |

Level 2 and a readout fault that persists predict the same in every arm; a pulse on the 1 to 2 transition separates
them and is not part of this case.

## Predicted power

From [power.json](../../docs/evidence/q147-read-gap/power.json)
(`scripts/q147_read_gap_power.py`, 400 replicates per cell, planted values, independent readout errors 0.005 and 0.01,
one carried state per qubit, seed value 503 of the draw):

| Cell | Presence | Correct sign outcome | Correct lifetime verdict |
| --- | --- | --- | --- |
| W q147, level 1, T = 350 us | 1.00 | 1.00 (level 1 carries) | 1.00 |
| W q147, T = 175 us | 1.00 | 1.00 (x does not move) | 1.00 (0.995) |
| W q147, T = 2 us | 1.00 | 1.00 (no verdict) | 1.00 |
| W q147, flat | 1.00 | 1.00 (x does not move) | 1.00 |
| B q58, slope 0.69 | 1.00 | 1.00 | 1.00 |
| B q58, slope 0.345 | 1.00 | 1.00 | 1.00 |
| B q62, slope 0.54 | 1.00 | 1.00 | 0.98 |
| B q147, slope 0.055 | 1.00 | 1.00 | 0.04 |
| B q147, slope 0.008 | 0.01 | 0.00 | 0.00 |

Every W prediction of the 4 us revision in `prediction.md` holds. The Part B predictions hold except one: q147's
presence power at slope 0.055 and ground-read fraction 0.024 is 1.00 against 0.5 to 0.9 predicted. Two earlier records
stay in the history: the first planted a wrong baseline in arm F, so its sign rule could not fail, and the four-time
record left the 2 us ring-down unresolved in 0.67 of replicates. A decay much faster than 1 us leaves nothing at 4 us
and still reads unresolved. Part B gives q147 no lifetime verdict, and at 0.008 no verdict at all; q147's question is
answered by Part W. The cells B q147 and q58 plant one level-1 carrier; a level-1 carrier that survived the reset would
also raise the `x_history` read fraction far above `prep0`'s, which the retained runs do not show (q58: 0.086 against
0.075), an exploratory reading that this case replaces with a fresh one.

## Seconds

By arithmetic, not from a planner: Part W, 16384 shots times the sum over circuits of (tau + two reads of 2.18 us +
20 us, plus the 4 us before the x of arm F), 11 s, plus 2.3 s for each of two jobs; Part B, 32768 shots times 2 arms times 480 us, 31 s, plus 2.3 s for each of
eight jobs. Total about 66 QPU s of the 600 s rolling window of the default account. The 2.18 us read is the
2026-10-27 snapshot's value.

## Open before approval

Found by review and confirmed against the rule; none is repaired here. A repair changes the decision rule, so it takes a
new prediction, a fresh seed and a new power run.

1. **Arm F has no check that its x worked.** The sign rule reads the first-read-1 class alone. An x that fails after the
   4 us wait leaves a level-1 population in 1, so `F1` stays above 0.5 and the rule reads "a carrier the x does not move".
   `P(m2=1|m1=0)` of the same arm shows the failure, and the rule must read it. The 4 us wait itself rests on linewidths
   of other devices.
2. **A thermal population gives the verdicts of a level-1 carrier.** In `D_w(tau)` the equilibrium fraction cancels, so
   thermal excitation at rate 1/T1 decays as reset failure does. The rise of `P(m2=1|m1=0)` with tau tells them apart,
   and the rule only reports it.
3. **`lifetime` tests no goodness of fit.** Rising and oscillating curves read "no decay", and a lifetime of 0.5 us or less
   reads "unresolved" although the difference vanishes by 4 us.
4. **The outcome table is incomplete.** It has no row for an unresolved lifetime, an undecided sign, Part W absent, Part B
   absent on a carrier qubit, both parts present, Part B present alone, or Parts W and B that disagree.
5. **The errors of Part W differ from the prediction.** The script uses binomial errors where `prediction.md` states a
   32-block jackknife. `chain` plants a slope up to 5 percent below its label. The repetition delay leaves out the reset
   time of `init_qubits`. `prediction.md` fits the lifetime over four times; Part W has five since the 4 us revision.

The power table above therefore holds for the rule as simulated, under independent shots and a working x.

## What is missing before a submit

1. Part W has no constructor. `state_prep_circuit` builds `measure, measure` with no delay or middle x, so Part W
   needs two new arms with a delay parameter (before the second read in N, before the x in F), their contracts and tests, in a change that passes the gates of a
   `live_run.py` change.
2. The analysis entry that reads run directories: `scripts/q147_read_gap_power.py` holds the estimator (`slope`) and
   the rule (`lifetime`), and no loader of raw shots.
3. The dry run and the quota read, first after approval.

## Commands, Part B

From `gororoba_quantum/`, `GOROROBA_IBM_ACCOUNT` unset, one job per arm and gap (`ARM` in `prep0`, `x_history`;
`DELAY` in `2.98e-05`, `6.18e-05`, `1.258e-04`, `2.538e-04`). Each is a dry run; the submit goes through
`scripts/approved_run.sh` with a check of arm, qubits, shots and repetition delay, after approval:

```sh
"$PYTHON" live_run.py --family state-prep-control --layout 147,58,16,62,145,71 --state-prep-arms ARM \
  --max-replicas 1 --backends ibm_kingston --shots 32768 --rep-delay DELAY \
  --max-execution-seconds 15 --max-total-execution-seconds 15 --out ../results/live
```
