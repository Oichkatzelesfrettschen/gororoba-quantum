# Pauli frames: A_5 on Garnet and Kingston, Grover on Kingston

Status: plan. Nothing is approved or submitted. It replaces the depth-law case of results/live/2026-12-23T182812.294608Z.

## The problem, from first principles

A circuit on a chip returns the ideal value, plus a bias from errors, plus shot noise. Shots shrink the noise alone. A repeat of the same circuit repeats the bias. The bias of a reading can be

- **shared**: every way of compiling the circuit shows it, as with relaxation;
- **dependent on the compiled form**: a wrong angle or phase enters with a sign that the surrounding gates set, so an equivalent circuit shows another bias.

The two call for different remedies. Averaging over equivalent circuits removes the second and leaves the first.

## What the retained Garnet runs show

Readings 8 + 8 r before any subtraction, from `scripts/pauli_frame_plan.py`. The errors are those of the retained analyses: shot noise times the dispersion bound 1.54.

| Run | s808, exact 8 | s124, exact 4 | s412, exact 12 | s016, exact 16 | chi-square per degree of freedom between copies |
|---|---:|---:|---:|---:|---:|
| first star, 2026-11-28 | 8.13 +- 0.08 | 4.83 +- 0.11 | 12.12 +- 0.10 | 15.94 +- 0.10 | 1.42 |
| first star, 2026-11-30 | 7.62 +- 0.09 | 4.41 +- 0.14 | 12.36 +- 0.14 | 15.98 +- 0.12 | 1.17 |
| second star, 2026-12-24 | 8.41 +- 0.11 | 4.43 +- 0.23 | 13.25 +- 0.21 | 16.12 +- 0.13 | 1.14 |

- **The errors are stable.** Copies of one circuit agree within 1.14 to 1.42 times shot noise. Models of the gate errors, 15 to 91 parameters, miss the same counts by 8 or more (exploratory fits).
- **No gate-error model at hand names the cause.** The 15-parameter model misses the second star, which passed its test, by 24 per degree of freedom, against 22 and 15 for the first.
- **The reference is displaced too.** s808 lies 1.6, -4.2, 3.7 standard errors off 8 in the three runs. Subtracting it moved the second star's s124 from 4.43 to 4.02. Before the subtraction s124 reads high in
  all three, by 0.83, 0.41, 0.43 (7.5, 2.9, 1.9 standard errors). Whether the second star is free of the displacement is therefore open.

## The method

`scripts/pauli_frames.py` sends a circuit in random Pauli frames. All frames play the same quarter turns and CZ gates at the same times and differ in the phases of the quarter turns alone. They share
the ideal law, and a Pauli channel after a CZ gives them one measured law, since it commutes with a frame up to a sign. An error that depends on phases or on the state differs from frame to frame.

Both operands are framed. Each is judged against its own exact value, without a subtraction and without a model of the errors.

## Three experiments

| | A_5 on Garnet | A_5 on Kingston | Grover on Kingston |
|---|---|---|---|
| Question | does the bias of a star depend on the compiled form? | does the same hold on another chip? | how far does one compiled circuit differ from its frames? |
| Compiled circuits of s124 and s808 | 8, two copies a job | 8, two copies | none |
| Frames | 10 random ones of each of the 8, new draws in every job | the same | marks 1011 and 0100, one iteration, 8 frames, 2 copies |
| Circuits x shots | 96 x 5,000 a job, **four jobs** | 96 x 4,000 | 32 x 4,000 |
| Stars | two jobs on the first star, two on the second | three disjoint stars; every circuit runs on all three at once | the same three |
| Order | shuffled within two blocks a job, each with one copy | the same | two blocks, shuffled |
| Cost | 3.00 credits for 100 circuits x 5,000 shots on 2026-12-24, so about 12; 27 expire 2027-01-01T00:00Z | one job with the Grover part: 512,000 executions, 140 s by a fit on jobs with fewer circuits; ceiling 160 s | in that job |

On IBM two neighboring quarter turns of one phase would merge into a half turn. The circuits go out translated and unoptimized, with a barrier between the two quarter turns, and the job is refused
unless every frame shows the same sequence of instructions in the submitted form.

## Verdict for each operand and star, fixed before the run

O is the reading of the pooled copies and F the mean over random frames, both less the exact value. The variance is shot noise times 1.54; the error of F uses the scatter of the frames where that is larger.
Each is **displaced** at 3 standard errors and at least 0.3, a size above the 0.18 that relaxation gives s124.

| O | F | Verdict | Meaning |
|---|---|---|---|
| not displaced | not displaced | quiet | no bias resolved |
| displaced | not displaced, frames scatter at level 0.005 | frame-dependent | the bias belongs to the compiled form; the mean over frames removes it |
| displaced | not displaced, no scatter | unresolved | |
| displaced | displaced, same side | shared | every form carries the bias |
| not displaced, or on the other side | displaced | hidden | every form carries a bias that the compiled circuit does not show |

The verdict names a class, not a mechanism. In the simulation leakage reads "hidden" on s124 and coherent errors and crosstalk read "frame-dependent" where they displace O. The copies are a control: a
chi-square between them above 1.54 per degree of freedom at level 0.001 voids the run.

**Prediction.** O of s124 lies between +0.3 and +0.9 on the first star, and its frames spread by 0.3 to 0.5 on both. The verdict is open: the offsets of s808 change sign between runs, which favors
"frame-dependent"; all offsets of s124 and s412 are positive, which favors "shared". An O of s124 within 3 standard errors of 4 on the first star counts against the stability of the displacement.

## Simulated rates

48 devices a cause, 200 runs each ([pauli-frame-spread.json](pauli-frame-spread.json); exploratory). The errors of the first row reproduce the size of the retained offsets.

Garnet, one star, two jobs:

| Planted cause | operand | rms error, compiled | rms error, frame mean | quiet | frame-dependent | shared | hidden | unresolved |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| coherent errors, 0.05 rad per CZ phase | s124 | 0.60 | 0.23 | 0.54 | 0.31 | 0.01 | 0.06 | 0.09 |
| coherent errors, 0.05 rad per CZ phase | s808 | 0.47 | 0.10 | 0.42 | 0.52 | 0.00 | 0.00 | 0.06 |
| leakage, 0.05 of \|11> per CZ | s124 | 0.33 | 0.53 | 0.03 | 0.00 | 0.04 | 0.94 | 0.00 |
| leakage, 0.05 of \|11> per CZ | s808 | 0.16 | 0.08 | 0.95 | 0.03 | 0.00 | 0.00 | 0.02 |
| ZZ phase between spectator leaves, 0.06 rad per CZ | s124 | 0.49 | 0.20 | 0.63 | 0.08 | 0.00 | 0.08 | 0.21 |
| ZZ phase between spectator leaves, 0.06 rad per CZ | s808 | 0.12 | 0.04 | 0.99 | 0.00 | 0.00 | 0.00 | 0.01 |
| displacement of 0.75 in every circuit | s124 | 0.64 | 0.58 | 0.00 | 0.00 | 0.87 | 0.13 | 0.00 |
| displacement of 0.75 in every circuit | s808 | 0.72 | 0.73 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 |
| small errors, 0.01 rad | s124 | 0.21 | 0.18 | 0.96 | 0.00 | 0.00 | 0.02 | 0.02 |
| small errors, 0.01 rad | s808 | 0.12 | 0.04 | 0.99 | 0.00 | 0.00 | 0.00 | 0.01 |

Kingston, one star:

| Planted cause | operand | rms error, compiled | rms error, frame mean | quiet | frame-dependent | shared | hidden | unresolved |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| coherent errors, 0.05 rad per CZ phase | s124 | 0.63 | 0.18 | 0.56 | 0.37 | 0.00 | 0.00 | 0.07 |
| coherent errors, 0.05 rad per CZ phase | s808 | 0.48 | 0.13 | 0.47 | 0.46 | 0.00 | 0.00 | 0.07 |
| leakage, 0.05 of \|11> per CZ | s124 | 0.27 | 0.46 | 0.27 | 0.00 | 0.01 | 0.72 | 0.00 |
| leakage, 0.05 of \|11> per CZ | s808 | 0.17 | 0.10 | 0.98 | 0.01 | 0.00 | 0.00 | 0.01 |
| ZZ phase between spectator leaves, 0.06 rad per CZ | s124 | 0.61 | 0.15 | 0.53 | 0.21 | 0.00 | 0.01 | 0.24 |
| ZZ phase between spectator leaves, 0.06 rad per CZ | s808 | 0.13 | 0.05 | 0.98 | 0.00 | 0.00 | 0.00 | 0.01 |
| displacement of 0.75 in every circuit | s124 | 0.71 | 0.68 | 0.00 | 0.00 | 0.94 | 0.06 | 0.00 |
| displacement of 0.75 in every circuit | s808 | 0.74 | 0.74 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 |
| small errors, 0.01 rad | s124 | 0.18 | 0.10 | 0.99 | 0.00 | 0.00 | 0.00 | 0.01 |
| small errors, 0.01 rad | s808 | 0.13 | 0.05 | 0.98 | 0.00 | 0.00 | 0.00 | 0.02 |

- Frames bring the rms error of s124 from 0.60 to 0.23 under coherent errors. **Under leakage they raise it from 0.33 to 0.53.** Frames are no general repair.
- Four jobs on one star give "frame-dependent" on s124 in 0.45 of the coherent devices, two in 0.31. The rate counts devices without a displacement, too. The other classes gain little, so the four
  jobs cover both stars.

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

- **Frame-dependent:** one compiled circuit is no measurement of a kernel dimension on that star. Later readings average over frames, provided F is not displaced on either operand.
- **Shared or hidden:** the mean over frames is biased. The cause is leakage, relaxation or a distortion that every pulse carries, and the next test varies the time between gates.
- **Quiet:** the offsets of the earlier runs were states of the chip on those days.
- **The two Garnet stars:** the same class on both withdraws the statement that the displacement belongs to the first star.
- **Kingston against Garnet:** the same sign and class on both chips points to the circuits, a difference to the chip.
- **Grover:** the spread is the systematic error of one compiled circuit at 37 CZ.

## Limits

- The simulation holds five causes. A chip can combine them or show another; the rule needs none of them, and its rates do.
- Every circuit of a frame is a new draw, so F averages 20 draws of each circuit on a Garnet star and 10 on a Kingston star.
- The herald of Garnet drops 28 percent of the shots on a measurement before the circuit starts, so the drop should not depend on the outcome (argument, not checked on data).
- The price of a Kingston job with 128 circuits is an extrapolation.
- The algebra is exact and known. These runs measure chips, and none is a quantum speedup.
