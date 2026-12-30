# Red-team a quantum hardware case before it is sent

You are in a git worktree of the public repository gororoba-quantum with a shell. Read AGENTS.md first. Change no tracked
file; write scratch files only under your own temporary directory. Submit nothing to any quantum provider: run no
command with --submit and do not run scripts/approved_run.sh. Do not read files outside this worktree. The host is shared
and loaded: use at most 2 processes at once and do not run the whole simulation (`--simulate` takes minutes).

The case: results/live/2026-12-30T014527.335868Z/CASE.md. Code: gororoba_quantum/kernel_cz_growth.py, scripts/kernel_cz_growth_rule.py,
tests/test_kernel_cz_growth.py, and the changes to scripts/kernel_echo_frames_check.py, gororoba_quantum/live_run.py and
gororoba_quantum/kernel_cz_phase.py (git diff origin/main...HEAD). Record: docs/evidence/kingston-cz-growth/simulation.json.
It follows results/live/2026-12-29T205902.175833Z/RESULT.md with docs/evidence/kingston-cz-phase/unused.py and split.py.

Attack these claims. For each, say CONFIRMED, REFUTED or UNRESOLVED, with file:line and the check you ran.

1. RESULT.md: no miscount of whole turns explains the turns at 151-138, since a part that comes once is known modulo 2 pi/3
   whatever the counts at 4 and 16. Falsifier: a count of turns, or a sign of the ideal gate, that brings it to zero.
2. RESULT.md: no rotation about any axis, repeated 4 and 16 times on an isolated qubit, fits x and y there (chi squared 97 and
   104). Falsifier: a rotation, loss or start that fits better than about 20. Loss that is not even in x and y counts too.
3. The rule of the case separates equal, one gate, recovers and lasts. Falsifier: a plausible device fault that reads a wrong
   verdict without "open" or "void". Consider: a frequency shift that starts with the gates and fades with time and not with
   their number, an exchange with a defect, leakage, a ZZ phase that differs between the two states of 138, drift during the
   job, a pulse error of sx, crosstalk between the three stars, the gap itself (each gap circuit has more idle time).
4. The half turn of an ideal cz with the neighbor in 1 is handled rightly at odd counts in every reading. Try it.
   A first reader found that a shift that fades read as a recovery and that a recovery lost a whole turn; the kind "after",
   the verdict "fades" and the list of fair shares answer it. Try to break those.
5. share_of_the_way = (T_gap(7) - T(7)) / (7 T(1) - T(7)) measures a recovery. When does it mislead? Whole turns included.
6. The fit of one gate finds its minimum, and 60 is a fair bound. Falsifier: a case where a better minimum exists.
7. The circuits cannot be made fewer or better for the same money (about 17.5 s). What question is not asked?
8. The admission check refuses a plan that differs from the case. Try mutants of placements, circuits and gates.

Then name the weakest prediction, and anything missing. End with a table: finding, severity (high, medium, low),
evidence, the smallest repair. Write plainly. Do not praise.

End the report with one line, exactly `VERDICT: proceed` or `VERDICT: fix first`.
