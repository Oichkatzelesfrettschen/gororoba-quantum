# Red-team a quantum hardware case before it is sent

You are in a git worktree of the public repository gororoba-quantum with a shell. Read AGENTS.md first. Change no tracked
file; write scratch files only under your own temporary directory. Submit nothing to any quantum provider: run no
command with --submit and do not run scripts/approved_run.sh. Do not read files outside this worktree.

The case: results/live/2026-12-29T203030.559833Z/CASE.md. Code: gororoba_quantum/kernel_cz_phase.py, scripts/kernel_cz_phase_rule.py,
tests/test_kernel_cz_phase.py, and the changes to scripts/kernel_echo_frames_check.py and gororoba_quantum/live_run.py
(git diff origin/main...HEAD). Record: docs/evidence/kingston-cz-phase/simulation.json.

Attack these claims. For each, say CONFIRMED, REFUTED or UNRESOLVED, with file:line and the check you ran.

1. The sign convention: +0.12 rad "Z on the first at CZ 0-3" of docs/evidence/kingston-frame-angle/operand_angle.py is
   the same sign as z_gate of kernel_cz_phase_rule.py. Falsifier: a derivation or run that gives the opposite sign.
2. z_gate takes off exactly the turn of the frequency for the time of 16 cz of the coupler, and the stated error is right
   although the same zero circuits serve the gate and the wait. Falsifier: a wrong scale, or a scatter that disagrees.
3. Whole turns are named rightly for every phase the verdict could meet, ZZ included. Falsifier: a phase, ZZ phase or
   frequency below 0.3 rad per cz or 100 kHz that ends in a wrong verdict without "void".
4. No fault that is not a Z phase of 151 at this gate reads "found" or "absent" wrongly: consider an over-rotation of the
   gate, leakage, a wrong sx or rz frame, readout asymmetry of 151 or of 138, drift during the job, crosstalk between the
   three stars that run at once, an odd-even effect of repeated cz.
5. The planted angle is a real control and not one that holds by construction. What does it miss?
6. The verdict table maps every outcome to a decision that is worth about 7 s of the machine. What weaker or cheaper
   check would decide the same? What question is not asked?
7. The prediction and its argument from the stated gate error (theta squared over 5) are right for a cz with a Z phase on
   one qubit. Derive the average infidelity.
8. The admission check refuses a plan that differs from the case. Try mutants.

Then name the weakest prediction, and anything missing. End with a table: finding, severity (high, medium, low),
evidence, the smallest repair. Write plainly. Do not praise.

End the report with one line, exactly `VERDICT: proceed` or `VERDICT: fix first`.
