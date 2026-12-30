# Red-team a quantum hardware case before it is sent

You are in a git worktree of the public repository gororoba-quantum with a shell. Read AGENTS.md first. Change no tracked
file; write scratch files only under your own temporary directory. Submit nothing to any quantum provider: run no
command with --submit and do not run scripts/approved_run.sh. Do not read files outside this worktree. The host is shared
and loaded: use at most 2 processes at once.

The case: results/live/2026-12-30T220331.854037Z/CASE.md. Code: gororoba_quantum/kernel_cz_rest.py, scripts/kernel_cz_rest_rule.py,
tests/test_kernel_cz_rest.py (git diff origin/main...HEAD). Record: docs/evidence/kingston-cz-rest/simulation.json. It follows
results/live/2026-12-30T021736.623400Z/RESULT.md, whose helpers in scripts/kernel_cz_growth_rule.py it uses. A second Kingston case on
main, docs/evidence/kingston-matched-epochs/focus.md, compares the phase curvature of a train of cz with that of a wait at other couplers.

Attack these claims. For each, say CONFIRMED, REFUTED or UNRESOLVED, with file:line and the check you ran.

1. The pair x and x inverse at the ends of a wait reverses the turn of the wait and leaves that of the gates, up to the 16 dt of the pulses, for a
   neighbor in 0 and in 1. Falsifier: a sign, a frame or an order of the pulses under which more of the wait stays in half the sum.
2. T is matched: every circuit with cz has one without them that has the same waits and pulses. What does the subtraction leave in, or take off
   wrongly, that the limits do not state?
3. The rule names the right cause, state by state. Falsifier: a plausible device fault that reads "waits" or one of the "gates" verdicts wrongly.
   A first reader found that a tilted gate beside a detuning, effects of opposite sign and an effect in one state misled an earlier rule; the
   readings along z, the verdicts "tips" and "drifts" and the count by states answer it. Try to break those.
4. The order of the checks in verdict() is right. Find a site where an earlier check hides the finding that matters, or a division by nothing.
5. The four passes (there, back, back, there) cancel a linear drift and leave a sixteenth of a quadratic one, and the contrasts between
   them show any drift that would mislead. Derive both. Try a cubic drift, a step in the middle of the job, and a drift of the readout. The
   admission check holds the order of the circuits; the machine may still play them otherwise (collect.json of the earlier job names one chunk).
6. simulation.json supports the power that the case claims. Is center() right? Rebuild one circuit in your own code and compare. Which fault is
   absent though the machine is known to show it?
7. The thresholds follow from the errors that the case states. Compute those errors for 4 x 1,024 shots.
8. The predictions could fail. Name the weakest, and any that the earlier job already settles.
9. The question is worth 13.2 s of the 253 s that are left. What cheaper or stronger design answers it? Which question is not asked?

10. New since the last local readers: four passes, 1,024 shots, the bounds TIPPED 0.2 and MOVED 0.3, lengths checked before angles, a planted control
   that needs a length, five planted faults for which a withheld verdict counts as right, one ideal law for four copies, and a test that reads a
   whole collected job. Attack these first. Could analyze() fail or mislead on the real collect.json of live_run.py? Compare with that of
   results/live/2026-12-30T021736.623400Z.
11. docs/archive/reviews/kingston-cz-rest-case/README.md lists the earlier findings. Name a disposition that is wrong or that the code does not hold.

Then derive the main identity yourself and name anything missing. End with a table: finding, severity (high, medium, low), evidence, the
smallest repair. Write plainly. Do not praise.

End the report with one line, exactly `VERDICT: proceed` or `VERDICT: fix first`.
