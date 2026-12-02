# Review of the W8 modulo-colon run record (pull request 1107)

The owner chose no local reviewer and one red-teamer for head ed48b8b9c: `agy` on `gemini-4-neon-medium`, on
[brief.md](brief.md). Its report is [redteam-agy-neon-medium.md](redteam-agy-neon-medium.md) (local line anchors
removed). It ran computations on the compute workstation in a scratch directory, and `git status` of the worktree was
unchanged after the run. The Advisor reviews last. Each finding is checked against the source below.

| Finding | Check | Outcome |
|---|---|---|
| 1. The A5-728 falsifier fires on the retained output: it names a missing `CERT colon_equal_after_iterations` line, which is absent by the result | read the row | fixed: the falsifier names that line present, or a `COLON round` line missing |
| 2. `satstd` saturates completely only a homogeneous ideal in `dp` with the variable last (`customstd.lib` help text); H is not homogeneous for the script's weights, which explains `leading_u_bad 5`; a single saturation of the homogenized ideal would remove the colon loop | the help text printed from Singular 4.4.1's `customstd.lib` on the compute workstation; a rerun of the stage that builds H prints 6 homogeneous generators of 280 for the ring's `wp` weights | recorded in the README as the named route, not run; the estimate of 6 to 10 h is the report's hypothesis |
| 3. The fiber of the round-1 basis is exactly K, while the saturated basis misses 28 of K's quadrics | reproduced on the compute workstation: 136, 6, 50 with K_outside_fiber 28 for the saturated basis; 144, 6, 50 with both outside counts 0 for the round-1 basis | accepted with two narrowings: 28 counts elements of K's reduced standard basis (193, of which 49 lie above degree 2), and the saturated basis's image spans 136 of K's 144 dimensions in degree 2 (24 of K's minimal quadrics outside it); the fiber map is monotone, so one round lifts the image to all of K, and equality with L still rests on A5-475 and A5-066. The result is post hoc. The two fiber scripts and outputs join the record, and README, ledger row A5-728 and the status note carry it |
| 4. The README stated as fact that the first run was cut off inside round 1, and that the route with either colon fails in 24 h | read the README | fixed: the first is an inference across two processes; the second names the modulo colon only and about 17.7 h of distinct work |
| 5. The resume start time has no file behind it; the round-0 time mixes the timer value with the satstd wall; the round-2 time includes the checkpoint write | read the directory and outputs | fixed: the start is given as within 60 s of the first run's exit file, the satstd wall as 20,609 s, and the round-2 row names the checkpoint write |
| Claims 1 to 4 confirmed; claim 5 an inference; claim 6 confirmed with the nuance of finding 4 | | no change beyond the fixes |
| Conjecture: the round-1 basis is already saturated, and round 2 was the closing check | | recorded in the README as an untested hypothesis with its falsifier and cheapest test |


## Advisor

The Advisor reviewed last, after the red-team reconciliation, at head a045c02f2.

| Finding | Outcome |
|---|---|
| "28 quadrics of K missing" counts standard-basis elements of K, not quadrics | fixed after a rerun: 136 of 144 dimensions in degree 2, 24 of K's 144 minimal quadrics outside, 193 standard-basis elements of K |
| "17.7 h of distinct work after the saturation" includes the saturation | fixed: the distinct colon work is the resume's 43,180 s, about 12.0 h |
| The `satstd` help text and the homogeneity of H came from the red-team report unopened | fixed: the help text printed from the installed library, and the homogeneity count printed by a rerun |
| The fiber evaluation on the saved bases had no prediction | marked post hoc in README, ledger row A5-728 and the status note |
| "Shows K ⊆ L" claims more than the computation: K is the quadric relation ideal computed before the saturation | reworded: one round lifts the fiber image to all of K and nothing outside it |
| The pull-request body still read R2 and R3 as running | rewritten |
| The saved bases sat as untracked files in a run worktree | moved to `~/archive/gororoba-quantum/a5-w8-modulo-colon-bases/` on the compute workstation, both sha256 values rechecked |
| The resume ended and the fiber checks ran on 2026-12-01 UTC | the ledger date and a 2026-12-01 status-note section carry it |
