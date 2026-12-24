# Spread over Pauli frames: A_5 on Garnet and Kingston, Grover on Kingston

Status: plan. Nothing is approved or submitted. It replaces the depth-law case of results/live/2026-12-23T182812.294608Z.

## The problem, from first principles

A circuit on a chip returns an ideal value, plus a bias from gate errors, plus shot noise. Shots shrink the noise alone. The bias has two kinds of source:

- a stochastic error replaces the state by a mixture. It shrinks contrast, and in a ratio of contrasts most of it cancels;
- a coherent error (a wrong angle, the same in every shot) shifts amplitudes to first order. It moves a reading without adding scatter, and repeating the circuit repeats the shift.

Three earlier tests compared a reading with a calibrated model of the chip. The model lacks the coherent part, and its loss was wrong by more than the effects sought
(visibility 0.41 measured against 0.63 modeled on Garnet). Such a test asks whether the model is complete, which is known to be false.

- The depth statistic f of the Grover case moves by 0.0097, 2.6 standard errors, when every frequency shifts by 0.01, in any order of the circuits.
- Depth does not help: at three iterations relaxation alone spreads the frames by 0.004, against 0.001 at one.
- The A_5 reading of Garnet's first star, 4.70 +- 0.13 and 4.79 +- 0.17 against the exact 4, fits no model (chi-square per degree of freedom 14 to 20).

## The test

`scripts/pauli_frames.py` sends a circuit in random Pauli frames. All frames play the same quarter turns and CZ gates at the same times and differ in the phases of the quarter
turns alone. They share the ideal law, and a Pauli channel after a CZ gives them the same measured law, since it commutes with a frame up to a sign. A coherent
error enters each frame with other signs. The chip is thus compared with itself inside one job, and a common shift cancels.

**If a coherent error displaces the compiled circuit, that circuit is one more draw from the distribution over frames.** The spread sigma of the frames must then be as large as
the displacement, and their mean must return toward the exact value. A cause that all frames share leaves the mean displaced and the spread small.

Relaxation, leakage and crosstalk are not Pauli channels. Relaxation is in the simulation (sigma 0.17 with small coherent errors); the other two are not.

## Three experiments

| | A_5 on Garnet | A_5 on Kingston | Grover on Kingston |
|---|---|---|---|
| Question | is the displacement of the first star coherent? | do the same pulses show a displacement on another chip, on three stars at once? | how far does one compiled circuit differ from its frames? |
| Arm O, as compiled | s124 and s808, 8 circuits, 4 copies | the same | none |
| Arm F, frames | s124, 4 circuits, 16 frames | the same | marks 1011 and 0100, one iteration, 8 frames, 2 copies |
| Circuits x shots | 96 x 10,000 | 96 x 4,096 | 32 x 4,096, in the same job |
| Order | blocks of one O copy and four frames, shuffled within a block | the same | two blocks, shuffled within a block |
| Cost | about 6 credits, scaled from 3.0 credits for 500,000 shots; 27 expire 2027-01-01T00:00Z | 524,288 executions: 143.4 s by the fit of the earlier case, whose jobs held fewer circuits | in the same job |

## Verdict of an A_5 experiment, fixed before the run

Reading: 8 + 8 (r(s124) - r(s808)), with the null of arm O for both arms; O and F are the readings of the arms, F the mean over frames.

| Verdict | Rule |
|---|---|
| nothing to explain | O less than 3 standard errors above 4 |
| coherent | 3 x the lower 95 percent bound of sigma reaches O - 4, and F keeps less than half of O - 4 |
| not coherent | the bound stays below, and F keeps at least half of O - 4 and lies 3 standard errors above 4 |
| unresolved | anything else |

Simulated rates (`scripts/pauli_frame_plan.py`, [pauli-frame-spread.json](pauli-frame-spread.json); exploratory):

| Machine, true cause | O | F | sigma | "coherent" | "not coherent" | nothing to explain |
|---|---:|---:|---:|---:|---:|---:|
| Garnet, coherent errors | 4.74 | 3.98 | 0.74 | 0.61 | 0.03 | 0.01 |
| Garnet, a displacement shared by all frames | 4.68 | 4.63 | 0.17 | 0.01 | 0.86 | 0.03 |
| Garnet, none | 3.93 | 3.88 | 0.17 | 0.00 | 0.00 | 0.99 |
| Kingston, coherent errors | 4.76 | 4.07 | 0.68 | 0.50 | 0.05 | 0.01 |
| Kingston, a displacement shared by all frames | 4.73 | 4.70 | 0.16 | 0.00 | 0.90 | 0.03 |
| Kingston, none | 3.98 | 3.95 | 0.16 | 0.01 | 0.00 | 0.95 |

The number of frames limits the test, not the shots: 15,000 shots in place of 10,000 change no rate by more than 0.02.

## Reading of the Grover part

Statistic: the covariance of the two copies over frames, against permutations of the frame labels within a block, so a drift between circuits widens the null instead of passing for a
result. Level 0.005.

| Coherent error per gate (rad) | true spread of the marked frequency | detected |
|---:|---:|---:|
| 0 | 0.0005 | 0.00 |
| 0.005 | 0.0032 | 0.05 |
| 0.01 | 0.0064 | 0.51 |
| 0.02 | 0.0130 | 0.98 |
| 0.04 | 0.0263 | 1.00 |

## What each outcome changes

- **A_5 coherent:** the boundary of the retained Garnet claim names coherent gate error as the cause, and later kernel readings average over at least 16 frames.
- **A_5 not coherent:** frames do not repair this reading. Leakage and crosstalk come next, and one compiled circuit stays an unsafe reading on that star.
- **Kingston against Garnet:** equal verdicts point to the circuit, different ones to the chip. Three stars in one job show whether a displacement belongs to a star.
- **Grover:** the spread is the systematic error of a reading from one compiled circuit at 37 CZ. A spread under 0.003 lets single-circuit cases of that depth stand.

## Limits

- The devices of the "coherent" row are the 16 of 144 simulated ones whose displacement falls in the range measured; the error sizes, 0.04 to 0.08 rad, were chosen to reach it.
- On the second star the probes read phases up to 0.043 rad per CZ. The first star was never probed.
- Framed s124 circuits hold 124 quarter turns where the compiled ones hold 86 one-qubit gates, so arm F loses slightly more contrast.
- IQM's compiler plays a quarter turn as one pulse. IBM's transpiler merges neighboring slots, so the Kingston circuits need barriers and a check of the submitted instructions.
- The algebra is exact and known. These runs measure chips, and none is a quantum speedup.
