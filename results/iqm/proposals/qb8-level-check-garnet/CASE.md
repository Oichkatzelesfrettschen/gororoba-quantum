# IQM Garnet: does QB8 leave its two qubit levels?

Status: sent once on 2026-12-27 with the approval of the owner for the digest below; it read undecided ([RESULT.md](RESULT.md)). The text below stands as it was before the run.

- Case directory: [qb8-level-check-garnet](../../cases/qb8-level-check-garnet/cases.json), built by `scripts/iqm_level2_case.py`.
- `cases.json` sha256 `89d8610a7f526fac5b87d8d1e7bc77d20936e1f8003d93ccc8d7b1678e6046eb` on calibration set `59627174-e703-4e91-9cc3-c20939b55239`. The set changes about daily; a rebuild on the day of the job gives a new digest, and the approval names that one.
- Backend `iqm:garnet`, 0.50 credits per second. 15.00 credits expire on 2027-01-01T00:00Z.

## Question

The coupler check of 2026-12-25 lost more contrast than its model of couplers, waiting and readout holds. A [reanalysis](../../../../docs/evidence/iqm-garnet-center-dropout/README.md) describes the rest with a share of 0.09 to 0.11 of the shots in which QB8, the center of the star, ignores its pulses from early in the circuit. The jobs return 0 or 1 alone, so nobody has seen a third level. Does QB8 hold population outside levels 0 and 1, is it level 2, and after which operation?

A simulation cannot answer this: the calibration set publishes no leakage per pulse or per CZ gate for QB8. Two entries make it plausible. In the retained settings of 2026-10-22 (`docs/evidence/iqm/qc/garnet/calibration/set.json`) QB8 is the highest in frequency of the star, 4.645 GHz against 4.507, 4.525 and 4.535 GHz, and its transition from level 1 to 2 lies at 4.480 GHz, 27 MHz below QB13; leakage in a CZ gate goes to the qubit of higher frequency ([arXiv:2508.16437](https://arxiv.org/abs/2508.16437)). The readout of QB8 itself leaks with probability 0.018.

## What the four readings fix

The set calibrates `prx_12` on QB8, a pulse that swaps levels 1 and 2. `measure_012` returned no outcome through the circuit interface on `garnet:mock` and is untested on Garnet, so the ordinary readout has to do. Each preparation is read as it stands, after a swap of levels 0 and 1 (`swap01`), after a swap of levels 1 and 2 (`swap12`), and after both, `swap12` first.

Let p0, p1 and p2 be the shares of the levels, u a share that no pulse moves, r the share of ones that a level reads and y the four shares of ones. Then

- y(swap12) + y(swap01) − y(as it stands) − y(both) = (p2 − p1) (r1 − r0),
- y(swap01) − y(as it stands) = (p0 − p1) (r1 − r0).

The readings of level 2 and of u drop out. With p0 + p1 + p2 + u = 1 the two lines give d = p2 − p1 and w = 3 p2 + u, and therefore **d ≤ p2 ≤ w / 3**. A share that ignores every pulse adds to w and never to d. Level 2 is therefore claimed from d alone, and w − 3 d = 3 p1 + u cannot be negative, which checks the four readings against each other.

No set of swaps does better. Equal shares in all three levels read exactly like an unmoved share, so level 2 is hidden wherever a loss puts as much into level 1. The case therefore uses short CZ trains.

The empty preparation is not free of level 2: the herald may leave some, d0. The rule subtracts it and so reads d − d0, w − 2 d0 and w − 3 d + d0. That is what a preparation adds, as long as it leaves the level 2 of the herald in place; CZ gates that return it would make the last one negative.

## Circuits

One job, `levels`: 22 pairs of a preparation and a reading in 4 copies, 88 circuits of 4,000 shots, heralded in 0 with one active reset cycle as in the earlier jobs.

| Preparation | Readings | Tests |
|---|---:|---|
| `none` | 4 | levels 0 and 1, and the d to subtract |
| `level-2` | 2 | the share that `prx_12` moves |
| `pulses` | 4 | two half turns on QB8: a pulse as the cause |
| `cz-zeros` | 4 | 4 CZ gates with QB13 on qubits in 0: the flux pulse as the cause |
| `cz-ones` | 4 | the same on two qubits in 1, with the half turns that prepare them |
| `star-framed` | 4 | circuit `check-a/star-eq-6-0` of the coupler check, byte for byte before its measurement: 18 CZ gates, Pauli frames |

Each copy fills one quarter of the job, and the second and fourth quarters run in the reverse order of the one before, so a steady drift cancels in the means. The phase of `prx_12` turns by a quarter between copies and that of the last half turn by a half, so no coherence between two levels survives the mean.

## Rule, fixed before the run

The error of a share of ones is the scatter of the four copies, pooled over the readings of its own preparation, and at least the counting error of that preparation with a variance 1.54 times that of the shots. It is carried through the formulas with those of the reference preparations. All bounds are 3.8 errors, a chance of 0.0013 on one side at 12 degrees of freedom.

The job is unread if levels 0 and 1 read less than 0.6 apart, or `prx_12` moves less than 0.7 or more than 1.3. Its share is 1 − [y(`level-2`, as it stands) − y(`level-2`, `swap01`)] / (r1 − r0); a pulse that does nothing leaves level 1, whose two readings differ by the full contrast. Otherwise each of the four preparations gets one reading. If any reads no fit, the whole job reads no fit, and no other reading counts. Below and above 0 mean by the bound of 3.8 errors, and the comparisons with 0.05 and 0.1 take the upper end of the bound, except that d itself must reach 0.05:

| Condition, in this order | Reading |
|---|---|
| w − 3 d below 0 | no fit |
| d above 0, and at least 0.05 | level 2 |
| w below 0 | no fit |
| w above 0, and w / 3 below 0.05 | outside, not level 2 |
| w above 0 | outside, level open |
| w below 0.1 | none |
| else | undecided |

## Prediction and power

`prediction.json` holds the readings of 400 simulated jobs for each of 60 settings: the cause, level 2 or an unmoved share that reads 0 or 1, two readings of level 2, and three kinds of noise between circuits. A cause that sits in the first pulse acts in the reference circuits too. Each CZ gate moves 0.022 from level 0 to 1, the loss fitted to the coupler check, and the herald keeps 0.6 of the shots, the least it kept there. "Outside" joins both readings of that name.

**If repeated circuits agree,** as they did in earlier jobs:

| Cause | `pulses` | `cz-zeros` | `cz-ones` | `star-framed` |
|---|---|---|---|---|
| nothing outside | none | none | none | none in 0.78 to 0.84, else undecided |
| 0.11 in level 2 from the first pulse, which reads 1 in 0.75 | **level 2** 0.96 | none 0.94 | outside 0.81, level 2 0.15 | outside 0.96 |
| the same, where level 2 reads 1 in 0.05 | no fit 0.99 | no fit | no fit | no fit |
| 0.11 unmoved from the first pulse, reads 1 | outside 1.00 | none 0.98 | outside 0.99 | outside 0.91 to 0.93 |
| **the same, reads 0** | **none 0.89** | none 0.79 | none 0.71 to 0.75 | none 0.45 to 0.51, else undecided |
| 0.11 in level 2 from the first CZ gate | none | outside 0.90, level 2 0.10 | outside 0.89, level 2 0.11 | outside 1.00 |
| 0.11 unmoved from the first CZ gate | none | outside 0.98 to 0.99 | outside 0.99 to 1.00 | outside 0.85 to 0.96 |
| the leaking model, in level 2 | none | none | outside | outside |
| the leaking model, unmoved | none | none | outside 0.64 to 0.70 | outside 0.18 to 0.20, else undecided |

- **Blind spot:** a share that the first pulse makes deaf and that then reads 0 lowers the contrast of the reference circuits by the same factor. No circuit of this job tells it from a weaker readout, and it is the picture that the reanalysis describes. A contrast near 0.84 where the calibration gives 0.95 would hint at it.
- **No fit in every circuit** without scatter is itself what level 2 from the first pulse looks like if level 2 reads 0. The rule gives no verdict there.

The coupler check also saw the wrong readings of QB8 differ by 0.028 and 0.030 between different circuits, from an unknown cause. That scatter takes most of the power away:

- **If 0.03 falls between copies,** nearly every reading is undecided (0.96 to 1.00 with nothing outside). Of the causes, 0.11 in level 2 from a CZ gate still reads as outside in 0.68 to 0.74 of the jobs, and 0.11 in level 2 from the first pulse in up to 0.44; an unmoved share does so in at most 0.03.
- **If each circuit keeps an offset of 0.03,** the copies agree and do not show it. The job reads no fit in 0.87 to 0.90 of the cases with nothing outside. Over all settings, up to 0.27 of the jobs give a false outside and up to 0.21 a false level 2 on some preparation.

Expectation: outside on `cz-ones` and `star-framed`, none on `cz-zeros`, from the frequencies above. The reanalysis alone would expect a share already on `pulses`.

## Cost

Expected runtime 5.5 s, billed as 6 s: 3 credits. `prx_12` is priced as three `prx`; the settings of 2026-10-22 give 40 ns against 16 ns. The ceiling is 6.0 credits; an overrun of 1.5 times stays below the point at which `collect` cancels.

## Steps before a submission

1. The readers and the Advisor review this case; their findings are resolved.
2. `garnet:mock` calibrates no `prx_12`, so the case names Garnet alone. The vendor's client (`iqm-client` 37.1.1) accepts all 88 circuits against the architecture of this calibration set and refuses them against that of the mock; it checks names and qubits, not arguments. Whether the service runs `prx_12` in a circuit is unmeasured. A refusal at submission is free; a failure while the job compiles may be billed by its compilation time.
3. The case is rebuilt with `--live` on the day of the job, and the owner approves that digest for Garnet.

## Falsifiers

- None on `star-framed` refuses the dropout as a standing property of this star, except for a share that reads 0 from the first pulse on. The calibration has changed since 2026-12-25, so it does not refuse that the share stood on that day.
- Outside, not level 2 refuses leakage to level 2 as the main cause.
- None on `pulses` with outside on `cz-ones` refuses the pulse as the cause of that share, though not a second share that reads 0 from the first pulse on; outside on `pulses` refuses the CZ gate as the only one.

## Residual risk

- After CZ gates the likely positive reading is outside, level open. It confirms the share that the reanalysis needs and leaves its level unnamed.
- Not separated: a CZ gate with QB8 alone in 1, pulses on all four qubits at once, a long wait in 1, and a wait after the herald. A positive reading names these as the next circuits.
- Four equal CZ gates in a row can cancel a coherent leak: with a loss of 0.024 per gate the share after four lies between 0 and 0.34 by the phase between them. None on `cz-ones` therefore refuses no coherent leak, and `star-framed` with its frames is the better witness.
- A leak of a few parts in a thousand per pulse stays unseen on `pulses` and adds up to 0.1 over the 38 half turns of `star-framed`, where it reads like a leak of the CZ gate.
- If `prx_12` starts from a state with some level 0 in it, the share it moves comes out too high, and w rises by up to twice the share of level 1 times that error: 0.012 on `star-framed` for 0.02 in level 0.
- An error of the half turns that depends on the preparation changes w. A loss of 0.05 of a swap after CZ gates reads as an outside share of the same size.
- One qubit, one star, one day.

## Review

Three rounds: `agy` (Gemini 4 Neon) each time, free OpenCode readers in the first two. They found that a state that ignores pulses could read as level 2, that a dead `prx_12` passed the check, that long CZ trains hide level 2 behind loss, that the mock has no `prx_12`, and in the last round that the simulation left the first pulse out of the reference circuits, that a coherence could read as a share outside, and that false rates were counted too narrowly. Each is changed or stated above. No reader has seen the text and code after the last round.

All rounds ended in "fix first" or judged the question worth less than the cause of the scatter between circuits. The power above says the same: while that scatter is unexplained, the job probably ends undecided or in no fit.
