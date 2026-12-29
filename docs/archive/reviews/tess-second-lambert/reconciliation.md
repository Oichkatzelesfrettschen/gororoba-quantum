# Reconciliation: the linker's Lambert solver against a second code

## First reader (agy, Gemini Neon high, on `23165422f`)

| Finding | Disposition |
|---|---|
| The script always asks ADAM Core for prograde motion and gets the long way round for retrograde trial arcs, which alone makes LB-3 fail | survives, and is the best finding of the review: each arc gets the sense of its short way, both solvers then join the same pairs, and the first table is kept |
| The rounding hypothesis is false | survives: removed, and the record says that the first reading was wrong |
| A threshold of 1e-6 hides 34 orbits inside 1,000 au | survives: counts above 1e-8, inside and beyond 1,000 au |
| Infinite differences hide finite ones, and the divisor is the velocity of the wrong code | survives: divided by the linker's velocity |
| The chi-square at the linker's orbit skips the orbit limits, and the solver is restored outside a finally block | survives: both repaired; links and allowed orbits are counted for both |
| The summaries leave out LB-2 and LB-3; the shared propagator and the few false pairs are no stated limits | survives: stated |
| The test passes with 7 of 12 steps and holds no retrograde arc | survives: bound 1e-10 inside 1,000 au, every second orbit run backward; it fails at 7 steps |
| The opening uses the integration before it is marked as added | survives: marked there |

## Second reader (`opencode-go/deepseek-v4.1-flash`, high, on `87cc5f271`)

| Finding | Disposition |
|---|---|
| A step that gives no velocity on unbound trial arcs passes the test and loses links | survives: a test links the five sampled pairs that such a step loses |
| "The same links" and "all 1,266" are a sample | survives: the shares of 29,070 and 132,924 are given |
| The grader leaves out a pair with an orbit from one solver alone | survives: such a pair now counts as an infinite difference; there is none |
| Some numbers are not in the table; "3.7e-7 changes no link" is not measured | survives: the sources are named and the sentence is removed |
| On unbound trial arcs ADAM Core can miss the second place by 2 percent | survives: measured on the starts of the linker, 35 of 1,499 over 27 days and none over years |
| The grid of limit orbits stops at a perihelion of 300 au | survives as a limit; the reader's own 32 orbits at 500 and 800 au give the linker 1.4e-11 at most |

The two mutations were replayed on the repaired tests: with 7 steps one of the three limit cases fails, and with a step that
gives no velocity on unbound arcs the link test fails. The 1.4e-11 is the reader's figure and has no retained table.

## Last reviewer (the Advisor, from a fresh session with a packet, on `ac5ed2998`): proceed after fixes

No disposition is reversed.

| Finding | Disposition |
|---|---|
| LB-3 is graded "holds" on the sample that refuted it | survives: graded refuted as run; LB-4, committed before its run in `af6264b10`, tests 2,418 other pairs and holds |
| "Holds" is wider than the evidence, since the linker's own propagator judges the unbound arcs | survives: the numerical integration now judges them, 1.6e-12 of the arc at most |
| Three summaries narrow the refutation of LB-2 | survives: the 34 orbits inside 1,000 au and the 1,095 days are named |
| "ADAM Core is off" holds only as called | survives: the settings are stated, and a tolerance of 1e-14 leaves 39 of the 40 |
| The sample of the trial arcs is not given | survives: stated |
| Mutation results and the reader's own figure are not marked | survives: above |
| Swapping the solver inside pool tasks needs processes | refuted: the pool uses processes, and a serial run restores the solver |
