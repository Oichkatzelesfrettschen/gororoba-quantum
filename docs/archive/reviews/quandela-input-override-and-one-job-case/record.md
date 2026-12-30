# Review record: the input-override result and the one-job Ascella case

Pull request 1375, tier T3 (a provider case and a statistical rule). `opencode` on subq-savant-1.4-free and `agy` on gemini-4-carbon-medium read 5372babfa, and `agy` on gemini-4-carbon-medium
read the resolved head fb9f44dc0.

| # | Finding | Raised by | Verdict | Evidence or fix |
|---|---|---|---|---|
| 1 | Anchors in three blocks miss a drift that peaks between them: 0.69 to 0.96 of synthetic jobs read "mesh" without any mesh effect | Carbon | survives | one anchor in every five settings, at a drawn place (finding 15); all waves read 0.007 or less in power.json |
| 2 | One bad setting reads as a mesh effect in up to 0.72 of jobs | Carbon | survives | two settings must reject without their most extreme seed (finding 14); 0.000 |
| 3 | A steady drift that the anchors reject hides a true mesh effect | Carbon | survives | the ratio decides instead of a veto; 0.911 with a steady change of 0.03 |
| 4 | The power study covers one kind of change | Carbon, Savant | survives | 31 scenarios, among them photon quality and one rail |
| 5 | No floor on the HOM at all | Carbon | survives | the submission gate refuses a plan below 85 % or past the time cut, tested on known-bad figures (finding 16); the comparison over weeks needs the HOM within one point |
| 6 | The shot-cap time counts the acquisition twice | Carbon, Savant | survives | formula corrected; 280 s at the new sample count |
| 7 | A recalibration makes the comparison over weeks void | Savant | narrowed | every circuit that ran twice with the same parameters and seed on qpu:ascella returned the identical computed_circuit, up to twelve days apart; no pair spans a maintenance, so the case states both |
| 8 | "Naming one input mode works" is wider than the run | Savant, Carbon | survives | limited to the circuit's own mode after a load of another mesh |
| 9 | The opening of job-00 is no counterexample to the budget rule | Savant, Carbon | survives | stated as conditional; the rule stays open |
| 10 | 78 settings come from 13 jobs, not 12 | Carbon | survives | recounted; corrected |
| 11 | "Exact test" describes a Monte Carlo p-value | both | survives | worded as such |
| 12 | The drift test carries the wrong mesh-variance type | Carbon | survives | typed as anchors |
| 13 | Four settings alone would cost 123 s | Carbon | boundary | power 0.82 at the smaller spread under the first rule, and no truth-table score; the month in which the job runs has 600 s |
| 14 | Two bad settings read as a mesh effect in up to 0.59 of jobs, and retained jobs hold such falls | Carbon, second read | survives | the reading takes five of the six seeds, without the most extreme; one to three bad settings read 0.000 |
| 15 | Anchors on a fixed grid of five miss a drift of the same period | Carbon, second read | survives | places drawn from the ANU record; four and twelve waves read 0.007 and 0.000 |
| 16 | The admission is a separate step that `submit` does not know, and it misses a disconnected source, g2 and impossible figures | Carbon, second read | survives | the manifest names its submit wrapper, whose gate runs inside `qd_platform.submit`; tests on each defect |
| 17 | A newer compiler without `specs.commands` makes the plan refuse the seeds | Carbon, second read | boundary | a refusal, not a wrong run; the procedure names the refresh |
| 18 | The surface read of 2026-12-22 is cited and not retained | Carbon, second read | survives | retained as platform-surface-2026-12-22.json |
| 19 | A drift on the four settings that no anchor repeats reads as a mesh effect (0.78 under the second rule) | Carbon, second read | narrowed | recomputed under the final rule at a spread of 0.018: 0.176; stated as a limit |
| 20 | A mesh effect in one or two settings is diluted over all | Carbon | narrowed | 0.267 for two settings under the final rule, the rest undecided; stated as a limit |
| 21 | The manifest names the HOM floor alone, while the gate holds g2, the cut and the sources too | Advisor | survives | `submission_policy` in cases.json, which the gate compares with its own |
| 22 | The power study shares a gate with the request, so another arithmetic could fail both | Advisor | survives | own gate, core-ascella-cz-one-job-power |
| 23 | Four bad settings, one outlying seed a setting and a small spread on four settings have no figure | Advisor | survives | rows added: at most 0.011 for bad settings, 0.000 and 0.143 for the other two |

The five-of-six rule, the ratio of 1.5, the drawn places, the submission gate and findings 21 to 23 came after the last local read; the simulations in power.json and the tests hold them.

The one hosted Codex round read 269b4defc.

| # | Finding | Raised by | Verdict | Evidence or fix |
|---|---|---|---|---|
| 24 | Seeds that return one mesh would still read as a contrast between meshes | hosted Codex | survives | a setting whose six seeds return fewer than six circuits leaves the job undecided; tested |
| 25 | A test that does not reject excludes no spread | hosted Codex | survives | the reading states non-detection and points to the power table |
| 26 | The opening record names one run by its path | hosted Codex | survives | runs are found by their receipts; the record is byte-identical |

Findings: 26. Survives and fixed 21, narrowed 3, boundary 2.
