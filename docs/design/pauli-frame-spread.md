# Pauli frames: A_5 on Garnet and Kingston, Grover on Kingston

Status: plan. Nothing is approved or submitted. It replaces the depth-law case of results/live/2026-12-23T182812.294608Z.

## The problem, from first principles

A circuit on a chip returns the ideal value, plus a bias from gate errors, plus shot noise. Shots shrink the noise alone. The bias has two kinds of source:

- a stochastic error replaces the state by a mixture. It shrinks contrast, and in a ratio of contrasts most of it cancels;
- a coherent error (a wrong angle, the same in every shot) shifts amplitudes to first order. It moves a reading without scatter, and a repeat of the circuit repeats the shift.

Three earlier tests compared a reading with a calibrated model of the chip. That model lacks the coherent part, and its loss was wrong by more than the effects sought (visibility 0.41
measured against 0.63 modeled on Garnet). Such a test asks whether the model is complete, which is known to be false.

- The depth statistic f of the Grover case moves by 0.0097, 2.6 standard errors, when every frequency shifts by 0.01, in any order of the circuits.
- Depth does not help: at three iterations relaxation alone spreads the frames of a Grover circuit by 0.004, against 0.001 at one.
- The A_5 reading of Garnet's first star, 4.70 +- 0.13 and 4.79 +- 0.17 against the exact 4, fits no model of the compiled circuits (chi-square per degree of freedom 14 to 20).

## The method

`scripts/pauli_frames.py` sends a circuit in random Pauli frames. All frames play the same quarter turns and CZ gates at the same times and differ in the phases of the quarter turns alone.
They share the ideal law. A Pauli channel after a CZ gives them one measured law, since it commutes with a frame up to a sign. A coherent error enters each frame with other signs. The frames are
therefore an experiment on the errors, in two steps:

1. **Spread.** A cause that all frames share leaves their mean displaced and their spread small. A cause that depends on the frame spreads them.
2. **Fit and hold out.** `scripts/pauli_frame_fit.py` fits the errors to the outcome counts of the framed circuits: an SX error per qubit, three phases per coupler, a loss and a T2 factor, and in
   a larger model a leakage per coupler. The fit never sees the compiled circuits. **It then predicts their reading.** A prediction that meets the measured displacement names its cause, with sizes. A
   poor chi-square says that the model lacks something.

The second step decides. The spread alone cannot tell a coherent error from leakage: leakage of 0.05 per CZ and no coherent error spreads the frames by 0.47 (reviewer's computation).

## Three experiments

| | A_5 on Garnet | A_5 on Kingston | Grover on Kingston |
|---|---|---|---|
| Question | what displaces the reading of the first star? | do the same circuits show it on another chip? | how far does one compiled circuit differ from its frames? |
| Compiled, held out | s124 and s808, 8 circuits, 4 copies | the same | none |
| Frames, fitted | s124, 4 circuits, 16 frames | the same | marks 1011 and 0100, one iteration, 8 frames, 2 copies |
| Identity frame, held out | s124, 4 circuits | the same | none |
| Circuits x shots | 100 x 10,000 | 100 x 4,000 | 32 x 4,000 |
| Stars | the first star | three disjoint stars; every circuit runs on all three at once, so each star gets the full design | the same three |
| Order | four blocks, each one compiled copy and four frames, shuffled; the identity frame in the middle | the same | two blocks, shuffled |
| Cost | about 6 credits (3.0 credits for 500,000 shots on 2026-12-24); 27 expire 2027-01-01T00:00Z | one job with the Grover part: 528,000 executions, 144.4 s by a fit on jobs with fewer circuits; ceiling 160 s | in that job |

On IBM two neighboring quarter turns of one phase would merge into a half turn. The circuits go out translated and unoptimized, with a barrier between the two quarter turns, and the
job is refused unless every frame shows the same sequence of instructions in the submitted form.

## Verdict of an A_5 experiment, fixed before the run

Reading R = 8 + 8 (r(s124) - r(s808)) of the compiled circuits, standard error e; prediction P of the fit, standard error p, widened by the square root of its chi-square per degree of freedom when that exceeds one.

1. The leakage model is used when it lowers chi-square by at least 16.27 (level 0.001 for three parameters), otherwise the coherent one.
2. The model is called incomplete at a chi-square per degree of freedom of 1.25 or more. The verdict then carries that word.
3. | Verdict | Rule |
   |---|---|
   | nothing to explain | R lies within 3 e of 4 |
   | explained | P within 3 standard errors of R, and P - 4 at least half of R - 4, on the same side |
   | partly explained | P outside 3 standard errors, and at least half |
   | not explained | P outside 3 standard errors, and less than half |
   | unresolved | anything else |
4. For "explained", the displacement of P with the leakages set to zero, and with the phases set to zero, names the part of each.
5. The identity frame is predicted the same way. A miss there with a hit on R, or the reverse, points to the pulses that differ between the two.

Simulated on 16 devices a row (`scripts/pauli_frame_fit.py`, [pauli-frame-fit.json](pauli-frame-fit.json); exploratory):

| Planted cause | rms displacement | error of the prediction | "explained" among displaced | leakage found | model complete |
|---|---:|---:|---:|---:|---:|
| coherent errors, 0.07 rad per CZ phase | 1.08 | 0.07 | 11 of 11 | 0 | 1.00 |
| leakage, 0.05 per CZ | 0.11 | 0.04 | none displaced | 1.00 | 1.00 |
| both, 0.05 rad and 0.03 | 0.70 | 0.04 | 6 of 7 | 1.00 | 1.00 |
| small errors | 0.13 | 0.05 | none displaced | 0 | 1.00 |
| phases that move by 0.12 rad during the job | 0.53 | 0.07 | 9 of 10 | 0 | 0.00 |

- With a further displacement of 0.75 that no frame shows, "explained" stays at 1 of 16 devices or fewer in every row.
- The phases return to 0.004 to 0.006 rad. The stated error of the prediction is too small by up to a factor 1.5, and single predictions miss by up to 4.3 of them; the rule widens it only when the
  fit is poor.

The spread gives a second reading, by the rule of `scripts/pauli_frame_plan.py` ([pauli-frame-spread.json](pauli-frame-spread.json)): on Garnet it says "frame-dependent" for 0.57 of the
displaced coherent devices and "shared" for 0.04; with a shared cause 0.00 and 0.83. The number of frames limits it, not the shots.

## Reading of the Grover part

Statistic: the covariance of the two copies over frames, against permutations of the frame labels within a block, so a drift between circuits widens the null instead of passing for a result.
Level 0.005; each of the three stars contributes both marks.

| Error per gate (rad) | true spread of the marked frequency | detected |
|---:|---:|---:|
| 0 | 0.0005 | 0.00 |
| 0.005 | 0.0032 | 0.05 |
| 0.01 | 0.0064 | 0.51 |
| 0.02 | 0.0130 | 0.98 |
| 0.04 | 0.0263 | 1.00 |

## What each outcome changes

- **Explained:** the boundary of the retained Garnet claim names the fitted cause and its size, and later kernel readings use frames and their fit.
- **Not explained, or a model that stays incomplete:** the displacement needs a cause outside the model (crosstalk, pulse distortion). Frames do not repair the reading, and one compiled circuit stays
  unsafe on that star.
- **Kingston against Garnet:** the same circuits displaced on both chips point to the circuit; displaced on one, to the chip; on one star of three, to the star.
- **Grover:** the spread is the systematic error of one compiled circuit at 37 CZ. Below 0.003, single-circuit cases of that depth stand.

## Limits

- In the simulation the device obeys the fitted model, apart from the moving phases. On a chip the chi-square shows whether it does; on the first star it may not.
- Leakage is modeled as a loss of phase that reads as |1>. A population that stays leaked over several gates is not.
- The devices of the spread rows were chosen for a displacement of 0.5 to 1.2. The size of the errors, 0.04 to 0.08 rad, was set to reach it; the probes of the second star read up to 0.043 rad per CZ.
- With calibrated errors and no coherent one the frames of s124 spread by 0.03 (reviewer's computation); the 0.10 of the simulated quiet devices comes from their errors of 0.02 rad.
- The price of a Kingston job with 132 circuits is an extrapolation.
- The algebra is exact and known. These runs measure chips, and none is a quantum speedup.
