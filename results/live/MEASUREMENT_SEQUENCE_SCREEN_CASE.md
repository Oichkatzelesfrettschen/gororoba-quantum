# Case: the measurement-sequence run with carryover read from what the next shot inherits

Status: written, under revision, and not ready for approval: the screen null needs a repair
([below](#open-before-approval)), and the pipeline null and the constructor are missing
([design](../../docs/design/measurement-sequence-screen-successor.md#what-is-missing)). No job, dry run or quota read
has been made. Plan record
[measurement-sequence-pinching-device](../../docs/state/plans/open/measurement-sequence-pinching-device.json).

## What it measures and why simulation cannot answer it

The per-measurement departure from ideal pinching, as in
[MEASUREMENT_SEQUENCE_SUCCESSOR_CASE.md](MEASUREMENT_SEQUENCE_SUCCESSOR_CASE.md): the Aer model applies each
measurement as an ideal projector with assignment error and idle relaxation and predicts zero departure. The retained
ibm_fez run returned no verdict because its carryover screen could not pass.

## Proposed run

One dynamic job on ibm_kingston, default account, width 24 or 32 by the layout rule of the calibration of the day,
5600 shots per PUB, repetition delay 20 us, no twirling and no dynamical decoupling: the successor's members with 24
readers that reset twice, and six persistence members. No circuit order enters either screen.

## Decision rule

Screens of the [design](../../docs/design/measurement-sequence-screen-successor.md): reader `A (|D| + z se) < 0.0047`,
persistence upper bound below 0.1, both at 0.05 / W. Then the departure, count and mutation rules of the successor
design, unchanged. The device verdict needs 8 qubits past every screen.

| Outcome | Rejects |
| --- | --- |
| departure inside its limit on at least 8 qubits | a measurement-induced loss above the run's detectable size |
| departure beyond its limit, mutation test passing | ideal pinching per measurement |
| fewer than 8 qubits pass | nothing about pinching; the run reports D and persistence per qubit |

## Power

Screens only ([screen-null.json](../../docs/evidence/measurement_sequence/screen-null.json)): a healthy qubit passes
the reader screen in 0.97 of replicates at the median sensitivity and 0.48 at the largest, and the persistence screen
in every one; at the boundary each passes below 0.004 (95 percent upper bound). The departure's detectable size is the
retained design's, about 0.0044 per step, and is not recomputed here.

## Open before approval

Found by a review of 2026-12-28 and not repaired here.

1. `scripts/msq_screen_null.py` simulates a pooled-variance error in three blocks, where `carryover_reader` weights by the
   P1 pooled over all strata, takes each class's own variance and keeps one stratum per reader. At the boundary
   cells the simulated error is 4 to 7 percent too small, by two replays that differ in this range. The reviewer's run of the designed statistic keeps every boundary bound below 0.01.
2. The script names P(1|0) and P(0|1) the wrong way round, has no rows at width 24, and plants a reset failure of 0.02; at
   the lowest retained value of ibm_kingston, 0.0049, a healthy qubit passes the persistence screen in 0.86 of replicates.
3. The outcome table has no row for a common settle veto, for a settle veto of single qubits that leaves fewer than 8, for a departure whose mutation test fails, or for a pattern row
   that refutes the init proxy.
4. The detectable size, about 0.0044 per step, is taken from the retained design; the design asks for the value at the
   width the run selects.

## Seconds

An estimate by scaling, not a plan: the ibm_fez width-24 job of 101 PUBs billed 31 s. Twelve more readers, their
second reset and six persistence PUBs at 5600 shots add about 5 s, so about 36 s at width 24. The planner's ceiling at
the dry run governs.
