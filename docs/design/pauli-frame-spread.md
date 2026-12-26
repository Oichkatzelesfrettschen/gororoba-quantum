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
- **The reference is displaced too.** s808 lies 1.6, -4.2, 3.7 standard errors off 8 in the three runs. Subtracting it moved the second star's s124 from 4.43 to 4.02. Before the subtraction s124 lies above 4 in
  all three, by 0.83, 0.41, 0.43 (7.5, 2.9, 1.9 standard errors). The third value, on the second star, is not resolved. Whether that star is free of the displacement is open.

## The method

`scripts/pauli_frames.py` sends a circuit in random Pauli frames. All frames play the same quarter turns and CZ gates at the same times and differ in the phases of the quarter turns alone. They share
the ideal law, and a Pauli channel after a CZ gives them one measured law, since it commutes with a frame up to a sign. An error that depends on phases or on the state differs from frame to frame.

Both operands are framed. Each is judged against its own exact value, without a subtraction and without a model of the errors.

## Three experiments

| | A_5 on Garnet | A_5 on Kingston | Grover on Kingston |
|---|---|---|---|
| Question | does the bias of a star depend on the compiled form? | does the same hold on another chip? | how far does one compiled circuit differ from its frames? |
| Compiled circuits of s124 and s808 | 8, two copies a job | 8, two copies | none |
| Frames | 10 random ones of each of the 8, new draws in every job; one frame of s124 twice | 10 of each | marks 1011 and 0100, one iteration, 8 frames, 2 copies |
| Circuits x shots | 100 x 4,800 a job, **four jobs** | 96 x 4,000 | 32 x 4,000 |
| Stars | two jobs on the first star, two on the second | three disjoint stars; every circuit runs on all three at once | the same three |
| Order | shuffled within two blocks a job, each with one copy | the same | two blocks, shuffled |
| Cost | 3.00 credits for 100 circuits x 5,000 shots on 2026-12-24, so about 12; 27 expire 2027-01-01T00:00Z | one job with the Grover part: 512,000 executions, 140 s by a fit on jobs with fewer circuits; ceiling 160 s | in that job |

On IBM two neighboring quarter turns of one phase would merge into a half turn. The circuits go out translated and unoptimized, with a barrier between the two quarter turns, and the job is refused
unless every frame shows the same sequence of instructions in the submitted form.

## Verdict for each operand and star, fixed before the run

O is the reading of the pooled copies and F the mean over random frames, both less the exact value. The variance is shot noise times 1.54; the error of F uses the scatter of the frames where that is larger, and equal circuits that scatter beyond 1.54 widen the noise of both readings by the same factor (the simulated rates below leave this widening out).
Each is **displaced** at 3 standard errors and at least 0.3, a size above the 0.22 that relaxation and small errors leave on the frame mean of s124 in the simulation. Both readings use the ratio of the pooled frequencies.

The run answers two questions, and the analysis reports both answers beside the verdict: **is the mean over frames biased by 0.3 or more, and do the frames differ?** The first answer is printed with F and its error, since a smaller bias that is resolved reads "no". A chip with several causes can answer yes to both.

| O | F | Frames | Verdict | Meaning |
|---|---|---|---|---|
| not displaced | not displaced | any | quiet | no bias of 0.3 or more resolved |
| displaced | not displaced | differ | frame-dependent | the compiled circuit is biased; the mean over frames is not, within 3 standard errors or 0.3 |
| displaced | not displaced | no difference seen | unresolved | |
| displaced | displaced, same side | any | shared | the mean over frames is biased, as the compiled circuit is |
| not displaced, or on the other side | displaced | any | hidden | the mean over frames is biased, and the reading of the compiled circuit does not show it; two errors can cancel in it |
| contrast of either below 5 standard errors | | any | unread | no reading |

The verdict names a class, not a mechanism. Controls:

- a contrast below 5 standard errors is "unread";
- equal circuits, the copies and one frame of s124 that is sent twice in a job, that disagree beyond 1.54 per degree of freedom at level 0.001 void the operand;
- the kept share of the shots varies over the frames of a circuit as it does over equal copies (F test, reported at level 0.005). Shot noise is no scale for it: in the retained runs equal copies scatter by 12 to 25 times
  shot noise, since the share follows the circuit that ran before (R squared 0.70 to 0.85, against 0.13 to 0.32 for the circuit after). The readings of equal circuits agree within 1.42 there, which bounds the effect on a reading;
- all frames hold one sequence of pulses in the submitted form. The vendor's compiled form is not visible.

Two stars and two operands give four verdicts. Frames are compared within a job, so a change of the chip between the two jobs of a star, which equal frames would show too, does not count as a difference; the frame mean of each job is reported. The nominal level of "differ" is 0.005 an operand. Its rate with equal frames, from 500 planted stars a row at the contrasts of the retained runs: at most 0.004 at the drift of the simulation, also when the chip moves a
reading by 0.5 or 0.8 between the jobs, and 0.03 to 0.07 at twice that drift. Frames of s124 that spread by 0.45 read "differ" in 0.82 of the rows on the first star, in 0.81 with a jump of 0.5 as well.

The compiled circuit and its frames differ in their pulses too: 142 against 124 SX pulses for a circuit of s124, 61 against 42 for one of s808. "Unresolved" therefore includes a bias of the compiled pulses that
no frame shares. In the model the difference in length moves the readings by 0.015.

**The second star is weak for one question.** At its contrast of 2026-12-24, frames of s124 that spread by 0.45 read "differ" in 0.26 of the rows, against 0.82 at the contrast of the first star on 2026-11-28. "No difference seen" for s124 on that star is therefore no evidence of equal frames.

**Prediction.** O of s124 lies between +0.3 and +0.9 on the first star, and its frames spread by 0.3 to 0.5 on both. The verdict is open: the offsets of s808 change sign between runs, which favors
"frame-dependent"; all offsets of s124 and s412 are positive, which favors "shared". An O of s124 within 3 standard errors of 4 on the first star counts against the stability of the displacement.

## Simulated rates

48 devices a cause, 200 runs each ([pauli-frame-spread.json](pauli-frame-spread.json); exploratory). The errors of the first row reproduce the size of the retained offsets.

Garnet, one star, two jobs:

| Planted cause | operand | rms error, compiled | rms error, frame mean | mean biased | frames differ | quiet | frame-dependent | shared | hidden | unresolved |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| coherent errors, 0.05 rad per CZ phase | s124 | 0.57 | 0.25 | 0.10 | 0.63 | 0.60 | 0.22 | 0.05 | 0.05 | 0.07 |
| coherent errors, 0.05 rad per CZ phase | s808 | 0.42 | 0.11 | 0.00 | 0.91 | 0.44 | 0.51 | 0.00 | 0.00 | 0.05 |
| leakage, 0.05 of \|11> per CZ | s124 | 0.39 | 0.58 | 0.98 | 0.02 | 0.02 | 0.00 | 0.04 | 0.95 | 0.00 |
| leakage, 0.05 of \|11> per CZ | s808 | 0.18 | 0.07 | 0.00 | 0.44 | 0.95 | 0.02 | 0.00 | 0.00 | 0.03 |
| ZZ phase between spectator leaves, 0.06 rad per CZ | s124 | 0.51 | 0.22 | 0.11 | 0.15 | 0.67 | 0.05 | 0.00 | 0.11 | 0.17 |
| ZZ phase between spectator leaves, 0.06 rad per CZ | s808 | 0.13 | 0.05 | 0.00 | 0.01 | 0.98 | 0.00 | 0.00 | 0.00 | 0.02 |
| displacement of 0.75 in every circuit | s124 | 0.60 | 0.55 | 1.00 | 0.00 | 0.00 | 0.00 | 0.64 | 0.36 | 0.00 |
| displacement of 0.75 in every circuit | s808 | 0.69 | 0.72 | 1.00 | 0.01 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 |
| small errors, 0.01 rad | s124 | 0.25 | 0.22 | 0.09 | 0.00 | 0.89 | 0.00 | 0.00 | 0.08 | 0.03 |
| small errors, 0.01 rad | s808 | 0.13 | 0.05 | 0.00 | 0.01 | 0.98 | 0.00 | 0.00 | 0.00 | 0.02 |
| coherent errors and leakage of 0.02 | s124 | 0.57 | 0.39 | 0.36 | 0.57 | 0.46 | 0.14 | 0.09 | 0.27 | 0.04 |
| coherent errors and leakage of 0.02 | s808 | 0.42 | 0.11 | 0.00 | 0.91 | 0.46 | 0.50 | 0.00 | 0.00 | 0.04 |
| coherent errors and a displacement of 0.4 | s124 | 0.64 | 0.23 | 0.09 | 0.63 | 0.57 | 0.28 | 0.03 | 0.06 | 0.06 |
| coherent errors and a displacement of 0.4 | s808 | 0.46 | 0.37 | 0.61 | 0.91 | 0.19 | 0.19 | 0.19 | 0.42 | 0.00 |

Kingston, one star:

| Planted cause | operand | rms error, compiled | rms error, frame mean | mean biased | frames differ | quiet | frame-dependent | shared | hidden | unresolved |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| coherent errors, 0.05 rad per CZ phase | s124 | 0.63 | 0.18 | 0.01 | 0.77 | 0.52 | 0.39 | 0.00 | 0.01 | 0.08 |
| coherent errors, 0.05 rad per CZ phase | s808 | 0.47 | 0.14 | 0.00 | 0.88 | 0.58 | 0.41 | 0.00 | 0.00 | 0.01 |
| leakage, 0.05 of \|11> per CZ | s124 | 0.28 | 0.46 | 0.78 | 0.09 | 0.21 | 0.00 | 0.01 | 0.77 | 0.00 |
| leakage, 0.05 of \|11> per CZ | s808 | 0.16 | 0.10 | 0.00 | 0.43 | 0.99 | 0.01 | 0.00 | 0.00 | 0.01 |
| ZZ phase between spectator leaves, 0.06 rad per CZ | s124 | 0.71 | 0.13 | 0.01 | 0.41 | 0.39 | 0.26 | 0.00 | 0.01 | 0.34 |
| ZZ phase between spectator leaves, 0.06 rad per CZ | s808 | 0.13 | 0.05 | 0.00 | 0.05 | 0.98 | 0.00 | 0.00 | 0.00 | 0.01 |
| displacement of 0.75 in every circuit | s124 | 0.72 | 0.68 | 1.00 | 0.01 | 0.00 | 0.00 | 0.93 | 0.07 | 0.00 |
| displacement of 0.75 in every circuit | s808 | 0.76 | 0.75 | 1.00 | 0.05 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 |
| small errors, 0.01 rad | s124 | 0.18 | 0.10 | 0.00 | 0.01 | 0.98 | 0.00 | 0.00 | 0.00 | 0.01 |
| small errors, 0.01 rad | s808 | 0.13 | 0.05 | 0.00 | 0.05 | 0.98 | 0.00 | 0.00 | 0.00 | 0.02 |
| coherent errors and leakage of 0.02 | s124 | 0.62 | 0.28 | 0.10 | 0.73 | 0.53 | 0.30 | 0.03 | 0.07 | 0.06 |
| coherent errors and leakage of 0.02 | s808 | 0.46 | 0.14 | 0.00 | 0.87 | 0.62 | 0.36 | 0.00 | 0.00 | 0.01 |
| coherent errors and a displacement of 0.4 | s124 | 0.78 | 0.36 | 0.28 | 0.77 | 0.31 | 0.37 | 0.11 | 0.17 | 0.04 |
| coherent errors and a displacement of 0.4 | s808 | 0.64 | 0.42 | 0.40 | 0.88 | 0.23 | 0.36 | 0.19 | 0.22 | 0.01 |

- Frames bring the rms error of s124 from 0.57 to 0.25 under coherent errors. **Under leakage they raise it from 0.39 to 0.58.** Frames are no general repair.
- Causes that act together spread over the classes. The two answers stay right one by one: a bias of the mean is reported in 0.61 of the runs on s808 when 0.4 is common to all circuits.
- Four jobs on one star give "frame-dependent" on s124 in 0.36 of the coherent devices, two in 0.22. The rate counts devices without a displacement, too. The other classes gain little, so the four
  jobs cover both stars.

## Reading of the Grover part

Statistic: the covariance of the two copies over frames, against permutations of the frame labels within a block, so a drift between circuits widens the null instead of passing for a result. Level 0.005;
each of the three stars contributes both marks.

| Error per gate (rad) | true spread of the marked frequency | detected |
|---:|---:|---:|
| 0 | 0.0007 | 0.00 |
| 0.005 | 0.0033 | 0.04 |
| 0.01 | 0.0064 | 0.46 |
| 0.02 | 0.0128 | 0.98 |
| 0.04 | 0.0257 | 1.00 |

A null result bounds the spread at about 0.013. It says nothing about a spread of 0.003.

## What each outcome changes

- **Frame-dependent:** one compiled circuit is no measurement of a kernel dimension on that star. Later readings average over frames, provided F is not displaced on either operand.
- **Shared or hidden:** the mean over frames is biased. The cause is one that every frame carries, such as leakage, relaxation or a pulse distortion, or the residue of a frame-dependent error that 20 frames did not average out (0.10 of the simulated coherent devices for s124); the answer "frames differ" and more frames separate them. The next test varies the time between gates.
- **Quiet:** no bias of 0.3 is resolved on that day. Half of the simulated coherent devices read "quiet" too, so it does not say that the earlier offsets were passing states of the chip.
- **The two Garnet stars:** the same class on both withdraws the statement that the displacement belongs to the first star.
- **Kingston against Garnet:** the same sign and class on both chips points to the circuits, a difference to the chip.
- **Grover:** the spread is the systematic error of one compiled circuit at 37 CZ.

## What the result is for, and what it is not

- **The value of the kernel is known.** Exact rank computation gives the complex nullities 4 and 8 in less than a millisecond (reviewer's timing 0.6 ms for both), so the run measures the chip with a known answer. It shows no advantage over a classical computer and does not lead to one: the block is
  a fixed 64 x 64 matrix, and the Grover part searches a list of 16.
- **The method is randomized compiling:** Wallman and Emerson, Phys. Rev. A 94, 052325 (2016), and on a superconducting chip Hashim et al., Phys. Rev. X 11, 041039 (2021). New here is the use: an algebraic integer as the known answer, two operands as each other's control, and a
  rule that says for one compiled circuit whether averaging helps, hides or harms.
- **The claim it serves** is `iqm-garnet-a5-complex-kernel-nullities` in `docs/state/research_state_resolved.json`, whose boundary says that the reading identifies no mechanism of the displacement above 4. The run narrows that boundary and leaves the claim itself unchanged.
- **Value on the first star.** Over all simulated coherent devices 0.67 of the s124 verdicts are quiet or unresolved. The first star has shown the displacement in both earlier runs. Given a displaced compiled circuit, the simulated verdict is
  frame-dependent in 0.64 (s124) and 0.91 (s808), unresolved in 0.21 and 0.09, shared in 0.14 and 0.00. So the first star runs first, and alone.
- **Earlier twirling on Kingston** (claims `ibm-kingston-pathion-complex-kernel-map-arm-readings` and `-twirl-target-case`): decoupling moved a reading from 9.75 to 12.04 against 12, and twirling on top of it gave 12.05. These arms were exploratory and differ in compilation.
  The Kingston part of this plan therefore needs a decoupled arm before its frames say anything new.
- **Idle phases are no candidate on Garnet.** Three qubits of an s124 circuit idle for 1.5 to 1.9 us of 2.6. A static offset of 5 to 40 kHz in those gaps leaves the simulated reading of s124 between -0.24 and +0.04 (five draws a size, exploratory), against +0.41 to +0.83 measured.

## Garnet, first star: result

Both operands read quiet on 2026-12-25 (UTC). O of s124 is -0.12 +- 0.26, outside the predicted +0.3 to +0.9, so the displacement of November was not seen again on the same circuits, at twice the earlier error. In an exploratory test the raw counts of the frames differ far beyond shot noise on both operands (p = 10^-11.8 and 10^-31.0), while equal circuits agree, so the ratio test registered here gave away power: a later rule should test the counts. The signal of s124 was half that of November, and the published calibration does not explain the loss. The second star was not sent. Numbers, controls and exploratory readings:
[case record](../../results/iqm/proposals/a5-kernel-frames-garnet/CASE.md).

## Limits

- The simulation holds five causes. A chip can combine them or show another; the rule needs none of them, and its rates do.
- Every circuit of a frame is a new draw, so F averages 20 draws of each circuit on a Garnet star and 10 on a Kingston star.
- The herald of Garnet drops 28 percent of the shots on a measurement before the circuit starts, so the drop should not depend on the frame. It does depend on the circuit that ran before. The analysis compares the kept share of frames with that of equal copies.
- The price of a Kingston job with 128 circuits is an extrapolation.
- The algebra is exact and known. These runs measure chips, and none is a quantum speedup.

## Follow-up on Garnet

The frame run of 2026-12-25 kept about half to two thirds of the contrast that the published calibration predicts. The case [a5-kernel-link-check-garnet](../../results/iqm/proposals/a5-kernel-link-check-garnet/CASE.md)
measures the three couplers and the readout in the same jobs as the kernel circuits, and sends five frames in both jobs, so that a difference between frames has to repeat.
It ran on 2026-12-25 on the same calibration set. The couplers lost 0.018 to 0.034 per CZ gate against 0.006 to 0.008 published, which accounts for most of the loss on e_1 + i e_18 and half of it on e_1 + i e_10. A log loss of 0.28 on e_1 + i e_10 stays unexplained, and the difference between frames did not repeat at its registered level.
The coupler circuits also show a loss of 0.12 to 0.25 on phase-sensitive inputs that does not grow with their length and strikes the four qubits in the same shots.
A [later analysis of the same jobs](../evidence/iqm-garnet-center-dropout/README.md) places part of this loss on the center qubit QB8: a loss beside each CZ, an early dropout in about 0.11 of the shots, and a further 0.04 of the shots that end at random. The couplers then lose 0.010 to 0.014 per CZ. A prediction for the compiled kernel circuits holds on e_1 + i e_18 and fails on e_1 + i e_10, so one set of values does not carry both operands. Why the operands and the single circuits differ stays open.
