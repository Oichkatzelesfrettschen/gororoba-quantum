# Review record: the input-override result and the one-job Ascella case

Pull request 1375, tier T3 (a provider case and a statistical rule). `opencode` on subq-savant-1.4-free and `agy` on gemini-4-carbon-medium read 5372babfa.

| # | Finding | Raised by | Verdict | Evidence or fix |
|---|---|---|---|---|
| 1 | Anchors in three blocks miss a drift that peaks between them: 0.69 to 0.96 of synthetic jobs read "mesh" without any mesh effect | Carbon | survives | one anchor in every five settings; both waves read 0.000 in power.json |
| 2 | One bad setting reads as a mesh effect in up to 0.72 of jobs | Carbon | survives | two settings must reject, and the ratio leaves out the largest; 0.000 |
| 3 | A steady drift that the anchors reject hides a true mesh effect | Carbon | survives | the ratio decides instead of a veto; 0.959 with a steady change of 0.03 |
| 4 | The power study covers one kind of change | Carbon, Savant | survives | seventeen scenarios, among them photon quality and one rail |
| 5 | No floor on the HOM at all | Carbon | survives | `--admit` refuses a plan below 85 % or past the time cut, tested on known-bad figures; the comparison over weeks needs the HOM within one point |
| 6 | The shot-cap time counts the acquisition twice | Carbon, Savant | survives | formula corrected; 280 s at the new sample count |
| 7 | A recalibration makes the comparison over weeks void | Savant | narrowed | every seed that ran twice on qpu:ascella returned the identical computed_circuit, up to eleven days apart; no pair spans a maintenance, so the case states both |
| 8 | "Naming one input mode works" is wider than the run | Savant, Carbon | survives | limited to the circuit's own mode after a load of another mesh |
| 9 | The opening of job-00 is no counterexample to the budget rule | Savant, Carbon | survives | stated as conditional; the rule stays open |
| 10 | 78 settings come from 13 jobs, not 12 | Carbon | survives | recounted; corrected |
| 11 | "Exact test" describes a Monte Carlo p-value | both | survives | worded as such |
| 12 | The drift test carries the wrong mesh-variance type | Carbon | survives | typed as anchors |
| 13 | Four settings alone would cost 123 s | Carbon | boundary | power 0.82 against 0.92 at the smaller spread, and no truth-table score; the month in which the job runs has 600 s |

Findings: 13. Survives and fixed 11, narrowed 1, boundary 1.
