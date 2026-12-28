# Measurement-sequence successor: carryover screens read from what the next shot inherits

Status: design with a screen-level null; no constructor, no pipeline null. It succeeds the carryover screen of
[measurement-sequence-envelope-successor.md](measurement-sequence-envelope-successor.md) and keeps everything else of
that design. The `msq_*` modules of the retained run stay unchanged; this screen needs versioned successor code.
Written case: [MEASUREMENT_SEQUENCE_SCREEN_CASE.md](../../results/live/MEASUREMENT_SEQUENCE_SCREEN_CASE.md).

## What the retained run showed

On ibm_fez every analyzable qubit failed the carryover screen
([result](../../results/live/MEASUREMENT_SEQUENCE_SUCCESSOR_FEZ_RESULT.md), measured): the reader bounds one
measure-and-flip reset, median 0.019, while the next shot starts after that reset, the repetition delay and
`init_qubits`, and reads 0.00061 (0.00008) on the pattern-passing qubits. A reset-immune subpopulation (persistence up
to 0.63 on Kingston carriers) survives both.

## Reader screen

Each reader member runs its predecessor, the terminal reset, an idle of the 20 us repetition-delay floor, **a second
reset**, and a read into the register `reader`. The second reset stands for `init_qubits`. The statistic, its
stratification by predecessor block, its contrast divisor and its margin stay as designed: a qubit passes when
`A (|D| + z se) < 0.0047`, z at 0.05 / W. Shot j of the reader reads the end state of shot j of its own circuit, so no
PUB order enters.

Assumption, unverified: an in-circuit reset acts on the carried state as `init_qubits` does. The pattern rows'
cross-shot estimate stays a diagnostic that can only refute it, and it rests on the submitted order.

## Persistence screen

Six members on every layout qubit: `x; measure; reset; measure; reset; idle 20 us; reset; measure`, on registers
`pre`, `failed`, `final`. Persistence is P(final = 1 | failed = 1): the second read finds the first reset failed, and
the last read asks whether that state survives a reset, the idle and the init proxy. A qubit passes when the one-sided
Clopper-Pearson upper bound at 0.05 / W lies below 0.1, the level that defines a carrier in the retained run. The
ground baseline of the last read (0.0028 on ibm_fez) stays inside the statistic, which makes the screen stricter.
Shots of one circuit only enter, so no PUB order enters.

## Screen null

[screen-null.json](../evidence/measurement_sequence/screen-null.json) (`scripts/msq_screen_null.py`, 20000
replicates, 5600 shots, independent shots, predictions in
[prediction.md](../evidence/q147-read-gap/prediction.md)):

| Cell | Pass rate | 95 percent upper bound at the boundary |
| --- | --- | --- |
| reader, 12 readers, A = 1.59: boundary / healthy | 0.0033 / 0.66 | 0.0040 |
| reader, 12 readers, A = 2.31: boundary / healthy | 0.00005 / 0.014 | 0.0002 |
| reader, 24 readers, A = 1.59: boundary / healthy | 0.0025 / 0.97 | 0.0032 |
| reader, 24 readers, A = 2.31: boundary / healthy | 0.0022 / 0.48 | 0.0028 |
| persistence: carrier at 0.1 / healthy 0.022 | 0.0010 / 1.00 | 0.0015 |

These rates hold for the statistic the script simulates, whose error is 4 to 7 percent smaller than that of
`carryover_reader` ([open items](../../results/live/MEASUREMENT_SEQUENCE_SCREEN_CASE.md#open-before-approval)). Every
boundary bound lies below 0.01. The design takes 24 readers: with 12 a healthy qubit at the retained run's
median sensitivity passes two times in three. At the largest sensitivity half the healthy qubits fail at 24.

## What is missing

The pipeline null (departure, count rule, mutation test, settle veto and equilibrium row under these screens) is not
run. It needs, in order: the two members in a versioned successor constructor; a successor of
`msq_successor_null_batch.py` that draws reader and persistence counts from the joint model; a rehearsal dry run on the
calibration of the day, which reads a Target and waits for approval; then the arms at 299 issued verdicts with every
Clopper-Pearson upper bound below 0.01. The screen null above does not bound the pipeline's false-fire rate.

## Falsifiers

A pattern-row cross-shot value above the reader bound at the Bonferroni z refutes the init proxy. Fewer than 8
qubits past both screens withholds the device verdict.
