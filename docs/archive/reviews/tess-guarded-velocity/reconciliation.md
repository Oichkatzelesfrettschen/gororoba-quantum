# Review of the TESS velocity schedules

The [brief](brief.md) covers the local search, measurement and execution
checks. The initial source review challenges the independence of the
experiments and any general accuracy claim. The two grids use the same
exposures and reference patches. At the fixed tolerance, the revised rule
gains one hit against the prior fit on the second grid. Removing site 25
eliminates that gain. Raw velocity has one more hit than the revised rule.

Gemini 4 Neon high times out without a report. Free DeepSeek exhausts
its allowance before returning a report. Iceman reviews 59e79657d,
independently recounts both schedules and identifies five issues.
The second pass follows fixes c8ff86626 and cee4211f7. Big Pickle
reports an exhausted free allowance.
Nemotron Lightning exceeds its command budget and switches the detached
checkout to the base. The launcher refuses its stash attempts. That
read supplies no verdict. A fixed public packet replaces shell access.
Nemotron Super VL reaches the response limit. Nemotron 3 Nano Omni
returns four objections to cee4211f7. A separate source check of that
revision adds four edge cases.

The initial negative control leaves two extra path entries. The first
test of the review changes gives four failures and 19 passes in
test_tess_guarded_velocity.py. With the corrections all 33 targeted
tests pass with the astronomy engine. Without it, four SDSS image cases
pass and the six-body integration skips. The proposed merge with b08975614
has tree 936554767d4621f486218dd891064ce883e01ddc. All 95 cases covering
the changed tests and the incoming orbit and search tests pass there.
The tests use saved seed files.

At ee31ab459, 36 focused tests pass. The proposed merge with f5ed7a9f3
includes the updated selection and projection code. All 240 ordinary
cases in the affected test files pass on tree
`4f9573953f0cfead141edcd3ef5c65b5e44386dd`. Four longer audits run separately.

## Advisor reconciliation

The acting reviewer checks each finding against the sources and test
results. The first two findings come from the source audit. The next
five come from Iceman. F8 through F11 come from the packet review.
F12 through F15 address the supplemental check. A future risk does not
change the recorded 288 trial outcomes.

| ID | Ruling | Evidence | Disposition |
|---|---|---|---|
| F1 | confirmed | A cold import leaves two extra entries. The restoration and foreign-module test passes. | Fixed in c8ff86626. |
| F2 | confirmed | All 41 archived controls and all 64 complete sites use bins 16 through 39. The original code trusted that coincidence. | Fixed in c8ff86626. |
| F3 | confirmed | The original recount lacks a process call. Synthetic control values 1 and 2 now distinguish both execution branches. | Fixed in cee4211f7. |
| F4 | confirmed | Both unsupported branches fail the new test before the change. Each now records four losses and rejects a shortened schedule. | Fixed in cee4211f7. |
| F5 | confirmed | A first-cohort correction survives the earlier recount and fails the new one. The original data carry no such fields. | Fixed in cee4211f7. |
| F6 | confirmed | The old parser rejects the combined flags. The revised check rejects an altered matched result. | Fixed in cee4211f7. |
| F7 | confirmed | The original optional fixture checks only the final value. Four image tests pass without the engine and all five pass with it. Missing modules other than rebound propagate. | Binding checked in cee4211f7. |
| F8 | falsified | Both matched replays execute the r_ expression. Whitespace around a Python slice colon is valid. | Retain the expression. |
| F9 | falsified | flatnonzero returns an integer array. The window and half-pixel cases pass, including a mask at the outer corner. | Retain the array indexing. |
| F10 | falsified | Projection uses 56 epochs and a reference epoch. Removing that last epoch from both arrays leaves 56 on each side. The 41 reference maxima reproduce. | Retain the common slice. |
| F11 | falsified | pixel_localization.peak calls moving_plants.bank_scores with motion by bin by coordinate. Both matched schedules reproduce the stored digests. | Retain the three axes. |
| F12 | confirmed | The 23-bin case raises before the change. Its control scores now come from the transferred mask. | Fixed in ee31ab459. |
| F13 | confirmed | Losing a planted detection caused an attribute error. The new regression requires an explicit changed-support error. | Fixed in ee31ab459. |
| F14 | confirmed | All frozen native rectangles have support. A synthetic mask now verifies the raw fallback and refuses a fit call. | Covered in ee31ab459. |
| F15 | confirmed | The retained site 14 error 0.584244736 rounds to 0.58424. | Corrected in ee31ab459. |
