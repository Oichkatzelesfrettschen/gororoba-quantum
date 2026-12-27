# IQM Garnet: does QB8 leave its two qubit levels?

Status: proposal. Nothing is sent. Each job waits for the owner's approval of the digest it runs from.

- Case directory: [qb8-level-check-garnet](../../cases/qb8-level-check-garnet/cases.json), built by `scripts/iqm_level2_case.py`.
- `cases.json` sha256 `b16fc40a437b1e32f32b6cab34ba418f2907efbc49256dd98748e8ba1c3983cf` on calibration set `3fe71d48-a65b-4d98-90ec-da301d4955e5`. The set changes about daily; a rebuild on the day of the job gives a new digest, and the approval names that one.
- Backend `iqm:garnet`, 0.50 credits per second. 15.00 credits expire on 2027-01-01T00:00Z.

## Question

The coupler check of 2026-12-25 lost more contrast than its model of couplers, waiting and readout holds. A [reanalysis](../../../../docs/evidence/iqm-garnet-center-dropout/README.md) describes the rest with a share of 0.09 to 0.11 of the shots in which QB8, the center of the star, ignores its pulses from early in the circuit. The jobs return 0 or 1 alone, so nobody has seen a third level. Does QB8 hold population outside levels 0 and 1, is it level 2, and after which operation?

A simulation cannot answer this: the calibration set publishes no leakage per pulse or per CZ gate for QB8. Two entries make it plausible. QB8 is the highest in frequency of the star, 4.645 GHz against 4.507, 4.525 and 4.535 GHz, and its transition from level 1 to 2 lies at 4.480 GHz, 27 MHz below QB13; leakage in a CZ gate goes to the qubit of higher frequency ([arXiv:2508.16437](https://arxiv.org/abs/2508.16437)). The readout of QB8 itself leaks with probability 0.018.

## What the four readings fix

The set calibrates `prx_12` on QB8, a pulse that swaps levels 1 and 2. `measure_012` returns no outcome through the circuit interface, so the ordinary readout has to do. Each preparation is read as it stands, after a swap of levels 0 and 1 (`swap01`), after a swap of levels 1 and 2 (`swap12`), and after both, `swap12` first.

Let p0, p1 and p2 be the shares of the levels, u a share that no pulse moves, r the share of ones that a level reads and y the four shares of ones. Then

- y(swap12) + y(swap01) − y(as it stands) − y(both) = (p2 − p1) (r1 − r0),
- y(swap01) − y(as it stands) = (p0 − p1) (r1 − r0).

The readings of level 2 and of u drop out. With p0 + p1 + p2 + u = 1 the two lines give d = p2 − p1 and w = 3 p2 + u, and therefore **d ≤ p2 ≤ w / 3**. A share that ignores every pulse adds to w and never to d. Level 2 is therefore claimed from d alone.

## Circuits

One job, `levels`: 6 preparations, 4 readings, 4 copies, 96 circuits of 4,000 shots (the interface takes 100 circuits), heralded in 0 with one active reset cycle as in the earlier jobs.

| Preparation | Tests |
|---|---|
| `none`, `level-2` | the readout of levels 0 and 1, and the share that `prx_12` moves |
| `pulses-2` | two quarter turns on QB8 that cancel: a pulse as the cause |
| `cz-16-zeros` | 16 CZ gates with QB13 on qubits in 0: the flux pulse as the cause |
| `cz-16-ones` | the same on two qubits in 1: leakage from level 1 in a CZ gate |
| `star-framed` | the four star circuits of the coupler check with 18 CZ gates and random Pauli frames, copied by digest |

Each copy fills one quarter of the job, and the second and fourth quarters run in the reverse order of the one before. Every circuit then has the same mean position, so a steady drift cancels. The phase of `prx_12` turns by a quarter between copies, so a fixed phase between levels 1 and 2 averages out.

## Rule, fixed before the run

The error of a share of ones is the scatter of the four copies, pooled over all cells, and at least the counting error times 1.54. It is carried through both formulas, the reference preparations included. All bounds are three errors.

| Condition, in this order | Outcome |
|---|---|
| levels 0 and 1 read less than 0.6 apart, or `prx_12` moves less than 0.7 or more than 1.3, or it moves the empty preparation | unread |
| d above 0 after any preparation | level 2 |
| on `star-framed`: w below 0 | no fit |
| on `star-framed`: w below 0.1 | none: a share of the fitted size is refused for this day |
| on `star-framed`: w above 0, and w / 3 below 0.05 | outside, not level 2 |
| on `star-framed`: w above 0 | outside, level open |
| else | undecided |

`prx_12` moves 1 − [y(level-2, as it stands) − y(level-2, `swap01`)] / (r1 − r0): a pulse that does nothing leaves level 1, whose two readings differ by the full contrast.

## Prediction and power

`prediction.json` holds the verdicts of 200 simulated jobs for each of 40 settings: four causes, level 2 or an unmoved share that reads 0 or 1, two readings of level 2, and a scatter between circuits of 0 or 0.03. The coupler check had 0.028 and 0.030. The simulation includes a loss of 0.004 per CZ gate from level 0 to 1.

| Cause | Outcome without scatter | With a scatter of 0.03 |
|---|---|---|
| 0.11 in level 2 from the first pulse | level 2 in all | level 2 in 0.64 to 0.68, else outside |
| 0.11 in level 2 from the first CZ gate | level 2 in all | level 2 in 0.21 to 0.27, else outside |
| the leaking model of the reanalysis | level 2 in all | level 2 in 0.13 to 0.18, outside in 0.56, else undecided |
| 0.11 that no pulse moves | outside in all | outside in 0.17 to 0.25, else undecided |
| nothing outside | none in all | none in 0.11 to 0.13, else undecided |

The largest rate of a false level 2 is 0.005. **If the scatter of the coupler check returns, the job is weak against everything but a pulse as the cause.** Its size in these simpler circuits is unknown; the four copies measure it.

Expectation: level 2 after `cz-16-ones`, from the frequencies above. The reanalysis alone would expect a share already after `pulses-2`.

## Cost

Expected runtime 6.0 s, so about 3 credits, with `prx_12` priced as three `prx` (40 ns against 16 ns). The ceiling is 6.0 credits; an overrun of 1.5 times stays below the point at which `collect` cancels.

## Steps before a submission

1. The readers and the Advisor review this case; their findings are resolved.
2. `garnet:mock` calibrates no `prx_12`, so the mock run cannot show that Garnet accepts it. A mock run of this case tests the path of the other gates at most. The first use of `prx_12` on Garnet is therefore this job. A refusal by the interface comes before the run and costs nothing by the documentation; that is unmeasured.
3. The case is rebuilt with `--live` on the day of the job, and the owner approves that digest for Garnet.

## Falsifiers

- The outcome none refuses the dropout as a standing property of this star. The calibration has changed since 2026-12-25, so it does not refuse that the share stood on that day.
- The outcome outside, not level 2 refuses leakage to level 2 as the main cause.
- d above 0 after `cz-16-ones` and not after `pulses-2` refuses a pulse as the cause; the reverse refuses the CZ gate.

## Residual risk

- p2 − p1 hides level 2 behind an equal loss into level 1. After 18 CZ gates that loss is near 0.07 in the simulation, so the star circuits bound level 2 poorly and the short preparations carry the claim.
- Not separated: a CZ gate with QB8 alone in 1, pulses on all four qubits at once, and a wait after the herald. A positive outcome names these as the next circuits.
- The formulas hold for populations and for swaps that act alike on every preparation. Decay between levels during the 40 ns pulse is left out.
- One qubit, one star, one day.
