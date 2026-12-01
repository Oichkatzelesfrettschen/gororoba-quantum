# Brief: red-team the W8 modulo-colon run record (ledger row A5-728, pull request 1107)

Read first: the workspace `AGENTS.md` (the directory above the primary checkout; in this layout
`~/Projects/gororoba-workspace/AGENTS.md`), then this worktree's `AGENTS.md` and `docs/runbooks/computer-algebra.md`.
You are a red-teamer: try to break each claim below. Work read-only: change no file (print your report as your
answer); never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. This host is the
owner's build host, so run no Singular, Sage or Python job on it. A computation, if one decides a claim, runs on the
compute workstation over `ssh laptop-wsl` in a scratch directory under `/tmp` there, at most 5 minutes each; the
two saved bases named below sit there in
`~/worktrees/gororoba-quantum/a5-w8-unit-cell-modulo-colon/docs/evidence/a5-weight-slice-unit-cells/w8-modulo-colon/`
(read only; do not move or rewrite them).

Material: this worktree, branch `a5-w8-unit-cell-modulo-colon` at head ed48b8b9c; the change is
`git diff origin/main...HEAD`. The record is `docs/evidence/a5-weight-slice-unit-cells/w8-modulo-colon/` (README,
predictions.md and predictions-resume.md committed before each run, the two .sing scripts, run.sh, run-resume.sh, the
.out, .time and .exit files, SHA256SUMS). The parent record is `docs/evidence/a5-weight-slice-unit-cells/w8-12h/`
(ledger row A5-713). The ledger is `docs/evidence/a5-exceptional-fibers/ledger.tsv` (row A5-728, the A5-713 row's
2026-11-30 note); the status note is `docs/notes/topics/a5-exceptional-fiber-status.md` ("Results of 2026-11-30").

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. The first-run script equals `../w8-12h/w8-Nm-10754.sing` except the colon line and the two checkpoint names; the
   resume script equals the first-run script except three places (basis read in place of satstd, a per-round print
   and checkpoint, the final checkpoint name). Status: computed (diff). Falsifier: any other differing token.
2. `module MQ=modulo(ideal(u),HS); QU=ideal(matrix(MQ));` yields generators of HS : u, the same ideal as
   `quotient(HS, ideal(u))`. Status: documented (Singular manual, `modulo`). Falsifier: the manual's definition
   giving another module for a principal first argument, or a small example in Singular where the two differ.
3. U1 and R1: both runs' outputs before the saturation equal the retained `w8-Nm-10754.out` apart from timer values,
   and the loaded basis keeps `isSB 1` and `leading_u_bad 5`. Status: measured (the .out files). Falsifier: a
   non-timer line that differs; an isSB flag set by the script rather than read from the file.
4. Round 1 ends at 27,249 s with 1,522 generators and the colon is strictly larger than the saturated ideal; round 2
   does not end in the remaining 15,951 s. Status: measured. Falsifier: a script path that prints `COLON round`
   when the colon equals HS.
5. The first run was cut off inside its first colon round. Status: inference from timing across two processes.
   Falsifier: evidence that the first run's colon progressed differently (it printed no per-round line).
6. The direct Rees route with either colon does not reach the W8 fiber in 24 h of one process on this host, and the
   W8 fiber cone stays decided by A5-066, A5-475, A5-608 and A5-609. Status: measured (the stall) and cited (the
   decision). Falsifier: a ledger row or status-note line that rests on this route.

## Questions to answer

- satstd from customstd.lib is meant to return a standard basis of H : u^infinity, yet its output keeps 5 generators
  whose leading monomial contains u, and the colon loop finds HS : u strictly larger. Read customstd.lib's satstd
  (find it under the Singular installation on the compute workstation) and say why: a non-homogeneous ideal, the
  position of u in the ordering, or another precondition. Name the cheapest route to the full saturation that the
  record could use instead (homogenization with u last in dp, an elimination with 1 - u t, a grading by the weights
  the script prints, or another), with its falsifier and an estimate from the timings above.
- Defects in the record: a sentence the .out files do not carry, a number that disagrees with its source, a
  prediction quoted differently from its committed text, a claim stronger than its evidence.
- Conjecture where nothing is posited: what the drop from 1,524 to 1,522 generators says, if anything, about the number
  of rounds left; each conjecture with its falsifier and cheapest test.

Report ranked by consequence, every claim tied to a file:line, a command with its output, or a manual section, each
marked proved, computed, measured or hypothesis. Print it as your answer, under 150 lines.
