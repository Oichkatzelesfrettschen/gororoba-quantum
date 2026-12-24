# Pauli frames: A_5 on Garnet and Kingston, Grover on Kingston

Status: plan. Nothing is approved or submitted. It replaces the depth-law case of results/live/2026-12-23T182812.294608Z.

## The problem, from first principles

A circuit on a chip returns the ideal value, plus a bias from errors, plus shot noise. Shots shrink the noise alone. A repeat of the same circuit repeats the bias. The bias of a reading can be

- **shared**: every way of compiling the circuit shows it, as with relaxation;
- **dependent on the compiled form**: a wrong angle or phase enters with a sign that the surrounding gates set, so an equivalent circuit shows another bias.

The two call for different remedies. Averaging over equivalent circuits removes the second and leaves the first.

## What the retained Garnet runs show

Readings 8 + 8 r before any subtraction, with shot errors, from `scripts/pauli_frame_plan.py`:

| Run | s808, exact 8 | s124, exact 4 | s412, exact 12 | s016, exact 16 | chi-square per degree of freedom between copies |
|---|---:|---:|---:|---:|---:|
| first star, 2026-11-28 | 8.13 +- 0.06 | 4.83 +- 0.09 | 12.12 +- 0.08 | 15.94 +- 0.08 | 1.42 |
| first star, 2026-11-30 | 7.62 +- 0.07 | 4.41 +- 0.11 | 12.36 +- 0.11 | 15.98 +- 0.10 | 1.17 |
| second star, 2026-12-24 | 8.41 +- 0.09 | 4.43 +- 0.18 | 13.25 +- 0.17 | 16.12 +- 0.11 | 1.14 |

- **The errors are stable.** Copies of one circuit agree within 1.14 to 1.42 times shot noise. Models of the gate errors, 15 to 91 parameters, miss the same counts by 8 or more (exploratory fits).
- **No gate-error model at hand names the cause.** The 15-parameter model misses the second star, which passed its test, by 24 per degree of freedom, against 22 and 15 for the first.
- **The reference is displaced too.** s808 should read 8 and reads 7.62 and 8.41 in two runs, five standard errors off. Subtracting it moved the second star's s124 from 4.43 to about 4.0. Before the subtraction s124 reads high in all three runs, by
  0.83, 0.41, 0.43. The statement that the displacement stays on the first star therefore rests on the subtraction.

## The method

`scripts/pauli_frames.py` sends a circuit in random Pauli frames. All frames play the same quarter turns and CZ gates at the same times and differ in the phases of the quarter turns alone. They share
the ideal law, and a Pauli channel after a CZ gives them one measured law, since it commutes with a frame up to a sign. An error that depends on phases or on the state differs from frame to frame.

Both operands are framed. Each is judged against its own exact value, without a subtraction and without a model of the errors.

## Three experiments

| | A_5 on Garnet | A_5 on Kingston | Grover on Kingston |
|---|---|---|---|
| Question | does the bias of the first star depend on the compiled form? | does the same hold on another chip? | how far does one compiled circuit differ from its frames? |
| Compiled circuits of s124 and s808 | 8, two copies a job | 8, two copies | none |
| Frames | 9 random and the identity frame of each of the 8, new draws in every job | the same | marks 1011 and 0100, one iteration, 8 frames, 2 copies |
| Readout | four prepared basis states | none | none |
| Circuits x shots | 100 x 5,000 a job, **four jobs** | 96 x 4,000 | 32 x 4,000 |
| Stars | the first star | three disjoint stars; every circuit runs on all three at once | the same three |
| Order | shuffled within two blocks a job, each with one copy | the same | two blocks, shuffled |
| Cost | 3.00 credits a job of this size on 2026-12-24, so about 12; 27 expire 2027-01-01T00:00Z | one job with the Grover part: 512,000 executions, 140 s by a fit on jobs with fewer circuits; ceiling 160 s | in that job |

On IBM two neighboring quarter turns of one phase would merge into a half turn. The circuits go out translated and unoptimized, with a barrier between the two quarter turns, and the job is refused
unless every frame shows the same sequence of instructions in the submitted form.

## Verdict for each operand, fixed before the run

O is the reading of the pooled copies, F the mean over random frames, both less the exact value. The error of O and the noise of a single frame carry the disagreement of the copies.

| Verdict | Rule |
|---|---|
| not displaced | O within 3 standard errors of 0 |
| frame-dependent | O displaced; the frames scatter beyond noise at level 0.005; F keeps less than half of O |
| shared | O displaced; F keeps at least half of O, on the same side, and lies 3 standard errors from 0 |
| unresolved | O displaced, and neither rule holds |

The verdict names a class, not a mechanism. Coherent errors and crosstalk are frame-dependent on both operands; leakage is shared on s124 and frame-dependent on s808. The identity frame has the pulses of
the random frames and the logic of the compiled circuit: with O displaced and the identity frame not, the pulse pattern matters.

**Prediction.** On the first star O of s124 lies between +0.3 and +0.9 and its frames spread by 0.3 to 0.5. The verdict is open: the offsets of s808 change sign between runs, which favors "frame-dependent"; all
offsets of s124 and s412 are positive, which favors "shared". An O of s124 within 3 standard errors of 4 counts against the stability of the displacement.

## Simulated rates

48 devices a cause, 200 runs each ([pauli-frame-spread.json](pauli-frame-spread.json); exploratory). The errors of the first row reproduce the size of the retained offsets.

Garnet, four jobs:

| Planted cause | operand | rms error, compiled | rms error, frame mean | spread | "frame-dependent" | "shared" | "unresolved" |
|---|---|---:|---:|---:|---:|---:|---:|
| coherent errors, 0.05 rad per CZ phase | s124 | 0.59 | 0.22 | 0.47 | 0.46 | 0.05 | 0.11 |
| coherent errors, 0.05 rad per CZ phase | s808 | 0.46 | 0.08 | 0.37 | 0.72 | 0.00 | 0.04 |
| leakage, 0.05 of \|11> per CZ | s124 | 0.30 | 0.53 | 0.23 | 0.00 | 0.19 | 0.00 |
| leakage, 0.05 of \|11> per CZ | s808 | 0.15 | 0.06 | 0.23 | 0.16 | 0.00 | 0.01 |
| ZZ phase between spectator leaves, 0.06 rad per CZ | s124 | 0.48 | 0.19 | 0.26 | 0.32 | 0.00 | 0.18 |
| ZZ phase between spectator leaves, 0.06 rad per CZ | s808 | 0.11 | 0.04 | 0.07 | 0.03 | 0.00 | 0.08 |
| displacement of 0.75 in every circuit | s124 | 0.64 | 0.58 | 0.09 | 0.00 | 0.99 | 0.00 |
| displacement of 0.75 in every circuit | s808 | 0.72 | 0.73 | 0.07 | 0.00 | 1.00 | 0.00 |
| small errors, 0.01 rad | s124 | 0.18 | 0.18 | 0.09 | 0.01 | 0.06 | 0.06 |
| small errors, 0.01 rad | s808 | 0.11 | 0.04 | 0.07 | 0.03 | 0.00 | 0.08 |

Kingston, one star:

| Planted cause | operand | rms error, compiled | rms error, frame mean | spread | "frame-dependent" | "shared" | "unresolved" |
|---|---|---:|---:|---:|---:|---:|---:|
| coherent errors, 0.05 rad per CZ phase | s124 | 0.63 | 0.19 | 0.45 | 0.38 | 0.00 | 0.08 |
| coherent errors, 0.05 rad per CZ phase | s808 | 0.48 | 0.14 | 0.35 | 0.45 | 0.00 | 0.09 |
| leakage, 0.05 of \|11> per CZ | s124 | 0.27 | 0.47 | 0.21 | 0.00 | 0.03 | 0.01 |
| leakage, 0.05 of \|11> per CZ | s808 | 0.17 | 0.11 | 0.20 | 0.02 | 0.00 | 0.01 |
| ZZ phase between spectator leaves, 0.06 rad per CZ | s124 | 0.61 | 0.15 | 0.25 | 0.28 | 0.00 | 0.21 |
| ZZ phase between spectator leaves, 0.06 rad per CZ | s808 | 0.13 | 0.06 | 0.07 | 0.00 | 0.00 | 0.03 |
| displacement of 0.75 in every circuit | s124 | 0.71 | 0.68 | 0.08 | 0.00 | 0.92 | 0.00 |
| displacement of 0.75 in every circuit | s808 | 0.74 | 0.74 | 0.07 | 0.00 | 1.00 | 0.00 |
| small errors, 0.01 rad | s124 | 0.18 | 0.10 | 0.08 | 0.00 | 0.00 | 0.02 |
| small errors, 0.01 rad | s808 | 0.13 | 0.06 | 0.07 | 0.00 | 0.00 | 0.03 |

- Frames bring the rms error of s124 from 0.59 to 0.22 under coherent errors. **Under leakage they raise it from 0.30 to 0.53.** Frames are no general repair.
- With small errors the s124 circuits still read 0.17 low, from relaxation. That bias is shared.
- Two jobs give "frame-dependent" on s124 in 0.35 of the coherent devices, four in 0.46, eight in 0.57. The rate counts devices without a displacement, too.

## Reading of the Grover part

Statistic: the covariance of the two copies over frames, against permutations of the frame labels within a block, so a drift between circuits widens the null instead of passing for a result. Level 0.005;
each of the three stars contributes both marks.

| Error per gate (rad) | true spread of the marked frequency | detected |
|---:|---:|---:|
| 0 | 0.0005 | 0.00 |
| 0.005 | 0.0032 | 0.04 |
| 0.01 | 0.0064 | 0.46 |
| 0.02 | 0.0130 | 0.98 |
| 0.04 | 0.0263 | 1.00 |

A null result bounds the spread at about 0.013. It says nothing about a spread of 0.003.

## What each outcome changes

- **Frame-dependent:** one compiled circuit is no measurement of a kernel dimension on that star; later readings average over frames and quote their scatter.
- **Shared:** frames do not help. The cause is leakage, relaxation or a distortion that every pulse carries, and the next test varies the time between gates.
- **Not displaced:** the offsets of November were states of the chip on those days.
- **Kingston against Garnet:** the same sign and class on both chips points to the circuits, a difference to the chip.
- **Grover:** the spread is the systematic error of one compiled circuit at 37 CZ.

## Limits

- The simulation holds five causes. A chip can combine them or show another; the rule needs none of them, and its rates do.
- Every circuit of a frame is a new draw, so F averages 36 draws of each circuit on Garnet and 9 on each Kingston star.
- The herald of Garnet drops 28 percent of the shots on a measurement before the circuit starts, so the drop cannot depend on the outcome. An excitation in the time between the two measurements stays.
- The price of a Kingston job with 128 circuits is an extrapolation.
- The algebra is exact and known. These runs measure chips, and none is a quantum speedup.
