# Review record: registry claims for the Quandela jobs of October to December 2026

Tier T3 (`ci/` paths, over 300 changed lines). First pass, 2026-12-23: agy on gemini-4-neon-low read ad4e016b9 and recomputed every figure; opencode-go/subq-savant-1.4-free read de8d71676, which held agy's fixes, with file reads only.

| Reader | Finding | Disposition |
|---|---|---|
| agy 1 | the tomography claim cites the November runs alone | Fixed: both October runs enter evidence and acquisitions |
| agy 2, Savant 6 | the input-mode claim omits the cap of 90 s, the missing control job, the bound of 0.25 on a chance reading and the opening that decides nothing | Fixed in statement and boundary |
| agy 3, Savant 2 | the A_5 data audit still says that the job-16 replay has no claim | Boundary: that audit is a snapshot pinned to an earlier commit and keeps its text |
| Savant 1 | python-stack.md, PYTHON.md and qiskit-aer.md give two versions for one package | Fixed: the installed versions of 2026-12-23, with the version each recorded check belongs to |
| Savant 3 | 25 unclaimed acquisitions follow by arithmetic, not by its own run | Confirmed by `research_state.py --check` |
| Savant 4 | "range" misstates the one-sided envelope of job-16 | Fixed |
| Savant 5 | the job-16 claim omits that its opening setting decides nothing | Fixed |
| Savant 7 | the tomography claim names no gate, though `core-ascella-cz-design-study` replays its record | Fixed |
| Savant 8 | the off-cone case names a run directory that holds nothing | Fixed |
| Savant 9 | the job-16 case states 06:26:51, the receipt 06:26:50 | Fixed: the receipt's time |
| Savant 10 | three notes call the off-cone records unlanded | Fixed: they landed with pull request 1038 |

Delta read, 2026-12-23: agy on gemini-4-neon-low read 80cbf51a1, which holds the fixes above and the two jobs of 2026-12-14, and recomputed the readings with code of its own.

| Reader | Finding | Disposition |
|---|---|---|
| agy 1 | "all eight energies lie above the ideal" is false, and 0.45 is the spread of the sum between port orders, not of one setting | Fixed: eleven of twelve; 0.27 for the direct energy, 0.45 for the sum |
| agy 2 | the control of the second job cannot fail, since the retained counts already miss its rule | Fixed: an ideal device must pass each rule and must fail it once a route is lost |
| agy 3 | the note that fixes the rule of the second job is not retained, so its order before the send rests on its own stamp | Fixed: `rules.txt` holds both notes |
| agy 4 | belenos-capabilities.md still opens with "have not merged" | Fixed |
| agy 5 | confirms both run directories, the absence of secrets and the two scanner entries | None needed |
| Advisor | a claim on the two jobs belongs to a later change than the one that retains them (AGENTS.md) | Fixed: this change registers both acquisitions and their reading, without a claim |

Second seat of the delta, 2026-12-23: opencode/nemotron-3.5-lightning-free, after four free models refused, read the fixed head with file reads alone and confirms the figures of the README, the scanner entries and the control; it raises nothing.

The Advisor, last among the local readers, 2026-12-24, on 1b24844ea:

| Finding | Disposition |
|---|---|
| the tier is T3 | Fixed above; the owner chose the Advisor and the hosted round in place of a further reader |
| records computed over all retained runs could change | Checked: no program of a gate enumerates every Quandela run; the gates that read a family by pattern (`core-676`, `core-belenos-seed-recurrence`, `core-belenos-noise-model`, `core-belenos-opening-states`) pass |
| the ledger or inventory that a retained run refreshes | `docs/runbooks/quandela-credit-optimization.md` held both jobs already and now links the runs; Quandela has no usage ledger in this repository |
| two audit tests fail on the build host | `test_numeric_stack_reports_the_selected_openblas_core` (the drift of numpy that python-stack.md states) and `qet_chain_reference.py --check`, both on files this change does not touch; 113 others pass |
| the control tests the floor of the routes alone | Fixed: a missed rise and a moved energy fail too |

Hosted Codex round, 2026-12-24, on 43014ce4d:

| Finding | Disposition |
|---|---|
| the two readings run in one serial loop without a recorded time | Fixed: 45 ms for both, stated in the script |
| the bound of 0.25 belongs to the reading "override breaks the routing", which needs a control job, and not to the observed one | Fixed: the claim states that nothing bounds the chance |
| a photon lost without a click leaves no sample, since the jobs ask for one detected photon, so the text on loss is wrong | Fixed: the README tells rejected events from lost photons |
