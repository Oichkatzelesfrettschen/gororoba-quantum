# Reconciliation: residual ghost error under richer models

Pull request 1666, tier T3. The second pass read [brief.md](brief.md); the first read its claims 1 to 7 on the first split.

| Pass | Reader | Head | Result |
|---|---|---|---|
| 1 | agy, gemini-4-neon-high | 16b7bea68 | eight findings |
| 2 | opencode, deepseek-v4.1-flash | a2d01b5ca | nine findings |
| 2 | andorra, its free model | a2d01b5ca | four findings |
| 2 | vibe | a2d01b5ca | not run: it ended after 36 steps without an answer |

## First pass

| Finding | Disposition |
|---|---|
| The held-out half chooses the passing rungs, rung 1 or 1b, and the control's shift | survives: the fit half alone chooses |
| `--check` passes eight corruptions, and no gate runs it | survives: every field is recomputed, the test rejects twelve corruptions, gate core-786 |
| The transfer places kappa on a fit whose c already holds idle error | survives: three forms of the transfer are reported; whole and refitted, kappa transfers |
| Shuffled factors raise the group's error, and the placebos confound two things | survives for the factors: effective rates move, with their sum kept. Boundary for the placebos: `control.limit` and the README name what they confound |
| Parameters that enter no law are counted; couplers stand on the relaxation floor | survives: the count holds entering parameters, and the floor cases are listed |
| The README misstates the groups without local factors and leaves out four deviations | survives: corrected and listed |
| Parameters at the bounds of their boxes are not reported | survives: `at_bounds` |
| A reset without its own channel would lose the flip behind it | survives: such a circuit is refused |
| A coherent phase on qubit 93 halves the distance on 055624 | done: [coherent-phase.md](../../../evidence/ghost-error-residual/coherent-phase.md); it fails on 152922 |
| Members left out were not run | done for the passing rungs and the combination |

## Second pass

| Finding | Reader | Disposition |
|---|---|---|
| Refits without a member start from the full fit, which read it | opencode, andorra | tested: from the plain start the combination gives 0.0277 against 0.0276 on 055624 and 0.0076 against 0.0079 on 020454, with equal baselines. Not run on 152922; the README says so |
| Rungs 2 and 3 hold c and r of the full fit | opencode, andorra | boundary: both sides hold them, and the README says so |
| Shuffled factors leave the boxes | opencode | tested: cut to the boxes, the controls still fail in all nine cases ([plain-start.md](../../../evidence/ghost-error-residual/plain-start.md)) |
| Shuffled rates ignore the relaxation floor | opencode | boundary: the control scores the channel each factor gives, floor included; the README says that the sum of rates is then no sum of errors |
| A factor on the relaxation floor is no upper bound | opencode | survives: field renamed `cz_on_relaxation_floor`, wording corrected |
| `--check` refits two entries of the transfer, and a factor on a rate of 0 can change unseen | opencode | survives: the README says both |
| `--check` reads no box for the parameters of refits without a member | opencode | survives: it does now |
| Rung 4 of 020454 counts m although it stands at 0 | opencode | boundary: m is fitted there and is listed in `at_bounds` |
| The second predictions file gives a time after its commit | opencode | survives: the README gives the commit's time; the file keeps its bytes |
| The detuning trial has no record, and "what remains" names a mechanism | opencode | survives: the trial is a lead, the phase a hypothesis without a test |
| "No tested model" holds for a coordinate search inside boxes | opencode, andorra | survives: said at the head of the README |
| A cache key leaves out the definition of a custom gate | opencode | survives: such a gate is refused, with a test, and the key holds the shape and type of arrays and the unit of a delay. The snapshots hold none |
| Kept angles are not bound to the code | opencode, andorra | survives: both scripts resume only under the digest of every module of the repository that the run loads, with tests of each |
| "No fit to shot noise" reads as a comparison of sizes | andorra | survives: reworded |
| Why c and r count in rungs 2 and 3 | andorra | survives: said |

## The Advisor

Read 061f05c03.

| Finding | Disposition |
|---|---|
| The checks had not passed on that head, and the cached-equals-uncached test had not run in its present form | done before the hosted round; the pull request gives the head |
| Parts of compound findings had no disposition | survives: added above, with the resume of `ghost_residual.run` and the boxes of the refits repaired |
| The plain-start refits and the cut controls had no record | survives: plain-start.md |
| No local reader has read the code after a2d01b5ca | survives: digest keys, the refusal of custom gates, both resumes, the refits handed out one by one, `ghost_maximum.py` and the field's new name are put to the hosted round |
| The full repeat was not finished | done: the faster code repeats the second split's record in 55 min, 12,204 values equal and none different |

## After the Advisor

| Finding | Source | Disposition |
|---|---|---|
| Draw 505 reached main with another study | the seed check | survives: a third split with draws 900 and 901, predicted before its fits; all seven forecasts hold, two of them narrowly |
| On the new seed the stand-in test fails: the combination holds 1.7 floors on counts made by its own terms | tests/test_ghost_residual.py | survives: the search stops 6 to 20 in log-likelihood below the true rates on seven of seven seeds. `ghost_maximum.py` climbs in all parameters at once and passes that control. On the retained counts it gains 9.4, 2.7 and 0.1, and the distances stay; the test states both facts |
| The corruption of one refit changed nothing that the check reads | tests/test_ghost_residual.py | survives: the corruption now moves every parameter inside its box |

## Hosted round

Codex read d8dcc5be0 and reported no finding. It is the only reader of the code and pages written after a2d01b5ca: the digest keys and the
refusal of custom gates, both resumes, the refits handed out one by one, `ghost_maximum.py`, the third split, and the bound of the stand-in
test, which moved from 1.5 to 2 floors when the search was found to stop short.

The selection of the rungs, the members left out, the phase refits and the transfer all rest on that search. Only the combination has
had the joint climb from six starts, which is a check of the search and no proof of a maximum.

## Corrections to this record

The corrections after the merge (one digit in plain-start.md, the limit of the kappa row in the evidence README.md, the paths of the brief)
were read on 6081cf73b by agy, two free opencode rows, andorra and vibe. None reports a finding. Codex, on a3bdd6ae1, found that this page called
the end of the climb a maximum; corrected. vibe notes that briefs of other reviews name paths
relative to a home directory: a boundary, since that form names no user and the repository's rules permit it.
