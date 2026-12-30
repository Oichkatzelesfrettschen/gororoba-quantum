# Run checklist

Each question takes yes, no, a number or a short list, and asks for something in the code or the record, not in the text of the case. An empty list is an answer; a missing one is a fault. The links lead to the
[lessons](run-lessons.md) that stand behind them.

## Before a send

[Blind spots](run-lessons.md#blind-spots-by-class)

- Is z read at the start, and is it a free number of the fit?
- Do the gate counts hold an odd one and a single gate, and which periods divide all their differences?
- Which waits stand before the first gate, between gates and behind the last one, and which period divides them all?
- Is the turn at rest taken off for every qubit whose phase is read, for the time that its own gates take?
- Is the phase of the partner read, and does the rule compare it?
- In which state do the neighbors stand, and would a phase on them show?
- Does a pair of circuits with both end states bound the third level, or does an estimate assume that it reads as 1?
- Do compared circuits read the same physical qubits at every depth?

[Controls and verdicts](run-lessons.md#controls-that-could-not-fail-and-verdict-rules-that-read-wrong)

- Does each control fail at the smallest planted error that would move the result by its own error?
- Does each verdict have a planted job that reads it, and a test?
- How many of the planted jobs read a wrong verdict that is not "open"? The case states each kind above 0.05, and with 40 draws a rate below 0.07 is not bounded.
- Do opposite signs in two states read as open?
- Is a second effect named when an earlier verdict hides it?
- Do the compared programs differ by more than 3 errors at each placement?

[Simulation and errors](run-lessons.md#simulations-unlike-the-machine-error-bars)

- Are an offset, a wrong pulse length and uneven readout errors drawn together?
- By how much do equal copies scatter beyond their shots on this machine, and does the rule use it?
- How many comparisons share the chance of a false reading, and what is that chance for all of them?

[Cost and custody](run-lessons.md#cost-custody-and-records)

- Is the time per shot fitted to retained jobs of the same machine and kind, static or with feed-forward?
- How many billed circuits enter no reading? Each one has a reason in the case.
- Does the plan come from a clean commit (`sources_modified` false in record.json)?
- Does the check before the send compare angles, order, delays with their unit, barriers, qubits and registers, and does a mutant of each fail it?
- Are the thresholds and the prediction committed?
- Does the analysis refuse a job whose calibration changed during its shots?
- Which published entries of the gates in the plan changed since the job that this one follows? A new stamp alone does not count.
- Do gates of circuits side by side differ in length, and by how many dt do their starts then slide apart with the number of gates?

## After collection

- Does every circuit play its planned length plus the one number of the backend? ([why](run-lessons.md#played-against-planned-time))
- Which two factors of the design does the played schedule put at the same instant? ([why](run-lessons.md#played-against-planned-time))
- Does each reader pair files by name or index? ([why](run-lessons.md#what-a-job-records-and-who-reads-it))
- By how many errors does a reading differ with the shot or the circuit before? Above 3 it is reported. ([why](run-lessons.md#blind-spots-by-class))
- What does each arm read that the verdict did not reach, and does any lie more than 3 errors from zero? ([why](run-lessons.md#controls-that-could-not-fail-and-verdict-rules-that-read-wrong))
- Which recorded fields did no reading use, and could one of them refute the result? ([why](run-lessons.md#what-a-job-records-and-who-reads-it))
- Do the case and the prediction still have the bytes that were sent? ([why](run-lessons.md#cost-custody-and-records))
- Does the job stand in the acquisition record, the inventory and a replay gate? ([why](run-lessons.md#cost-custody-and-records))

## Before a search in retained data

[Classical searches](run-lessons.md#lessons-of-classical-searches-that-carry-over)

- Does code refuse to open the targets before the prediction, the null draws, the exclusion flags and the code itself are committed?
- How many readings are independent?

## Before a speedup

[Code speed](run-lessons.md#code-speed)

- Which part takes the time, by a profile?
- What are the CPU and wall seconds before and after, on one host, with its load? Under 100 ms a loop stays serial.
- Is the cold start of the pool timed apart from the warm one?
- Do both forms give equal bytes, and if not, is the changed method named?
