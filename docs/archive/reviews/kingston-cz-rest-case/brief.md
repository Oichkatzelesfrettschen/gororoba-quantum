# Red-team a quantum hardware case before it is sent

You are in a git worktree of the public repository gororoba-quantum with a shell. Read AGENTS.md first. Change no tracked
file; write scratch files only under your own temporary directory. Submit nothing to any quantum provider: run no
command with --submit and do not run scripts/approved_run.sh. Do not read files outside this worktree. The host is shared
and loaded: use at most 2 processes at once.

The case: results/live/2026-12-30T210606.062743Z/CASE.md. Code: gororoba_quantum/kernel_cz_rest.py, scripts/kernel_cz_rest_rule.py,
tests/test_kernel_cz_rest.py (git diff origin/main...HEAD). Record: docs/evidence/kingston-cz-rest/simulation.json. It follows
results/live/2026-12-30T021736.623400Z/RESULT.md, whose helpers in scripts/kernel_cz_growth_rule.py it uses. A second Kingston case on
main, docs/evidence/kingston-matched-epochs/focus.md, compares the phase curvature of a train of cz with that of a wait at other couplers.

Attack these claims. For each, say CONFIRMED, REFUTED or UNRESOLVED, with file:line and the check you ran.

1. The pair x and x inverse at the ends of a wait reverses the turn of the wait and leaves that of the gates, for a neighbor in 0 and in 1.
   Falsifier: a sign, a frame or an order of the pulses under which half the sum still holds part of the wait, or the reverse.
2. T is matched: every circuit with cz has one without them that has the same waits and pulses. What does the subtraction leave in, or take off
   wrongly? Consider a frequency that differs between the neighbor's two states, relaxation, and B, which has no matched circuit of its own.
3. The rule names the right cause. Falsifier: a plausible device fault that reads a wrong verdict without "both", "pulses disturb" or "void".
   Consider: an exchange with a defect, a shift that grows with the number of gates before it, a pulse on the center that resets or excites
   the coupler, a turn about another axis than z, drift during the job, unequal errors of the two states.
4. Whole turns are followed rightly at rests of 70, 310 and 800 dt. Find an offset at which they are not, and say whether the record shows it.
5. simulation.json supports the power that the case claims. Is the model of the faults made so that the rule must succeed?
6. The thresholds 0.15, 0.12, 0.3, 0.7 and 0.8 follow from the errors. Compute the error of each compared quantity from 4,096 shots.
7. The predictions could fail. Name the weakest, and any that the earlier job already settles.
8. The question is worth 15.8 s of the 253 s that are left. What cheaper or stronger design answers it? Does the focus case answer it already, or
   would one job that joins the two be better? Which question is not asked?

Then derive the main identity yourself and name anything missing. End with a table: finding, severity (high, medium, low), evidence, the
smallest repair. Write plainly. Do not praise.

End the report with one line, exactly `VERDICT: proceed` or `VERDICT: fix first`.
