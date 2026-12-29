# Review of the case of the cz phase at qubit 151

Record of the readers of the [case](../../../../results/live/2026-12-29T203030.559833Z/CASE.md) and its code, before any
shot. Both worked on 25ec78c2b with the brief beside this file and could run the code.

Both confirm the sign convention against the search of November, the scale of the wait, the stated error, the count of
whole turns below 0.3 rad per cz, and the infidelity of 4 sin^2(theta/2)/5 for a Z phase on one qubit. Both asked for
changes.

## agy, Gemini Helium medium

| Finding | Disposition |
|---|---|
| A cz that turns too far has a Z and a ZZ phase of one size, and the rule read it as found | fixed: verdict "mixed", with a test that plants the error as a phase on 11 |
| The admission check reads the assignments of the template and the analysis the replicas; shots by circuit pass | fixed in the shared check; the plan of the sent phase correction job still passes it |
| The compiled check passes a gate outside the placements, a swapped or a missing measurement | fixed, each with a mutant in the tests |
| A cz whose two orders have two lengths, a readout circuit of another length, and circuits in another order pass | stand: the check writes one length for both orders from the Target, the charge ceiling bounds the length, and the order enters no reading |
| The prediction rests on a stated error that was wrong at 53, and its odds had no source | the odds are gone; the prediction is a bound of 0.087 rad, called weak |
| Uneven readout of the center moves z_gate by up to 0.018 rad | fixed: taken off by the two readout circuits; a row of the simulation holds it |
| The simulation read the center and the prepared bits without an error | fixed |
| A failed planted angle at 53 or 109 voids 151 | fixed: the verdict reads the star of 151 alone |
| The stated error is up to 9 % too large at some angles | stands, on the safe side |
| A verdict alone needs 20 circuits | stated beside the price with the use of the others |

## opencode, Iceman contributor (free)

| Finding | Disposition |
|---|---|
| The same finding on a cz that turns too far | as above |
| The planted angle is a turn of the frame and tests no pulse | stated as a limit |
| Above 0.785 rad per cz the sign turns over | fixed: void when 4 cz turn by more than 2.6 rad |
| The check does not hold the seeds of the plan | stands: the command of the case holds them, and another seed cannot move the placements or gates past the compiled check |
| No control of the influence between the stars, none for an error that alternates its sign | stated as limits |

## opencode, Iceman contributor (free), second pass on 6caa87c8d

It ran each fix and found them all in force, tried 14 more changes of the plan, all refused, and asked for no change
before the send.

| Finding | Disposition |
|---|---|
| Without any cz the readings are the same as with an ideal one, and the planted angle still returns | stated as a limit; the check of the compiled circuits counts every cz, before the send and on the submitted record |
| No fault of the sx pulse in the simulation | the first reader ran one: pulses too long by 0.05 to 0.20 rad leave z_gate at 0 and stay within the tolerance of the planted angle |
| The planted angle stands on one neighbor in one state; a failure at 53 or 109 does not void 151 | stated; the record holds the planted angle of each star, and the result has to name one that fails |
| A phase of 0.64 rad per cz can read void | stands, on the safe side |
