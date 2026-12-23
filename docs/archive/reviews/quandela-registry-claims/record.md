# Review record: registry claims for the Quandela jobs of October to December 2026

Tier T2 (structured data). First pass, 2026-12-23: agy on gemini-4-neon-low read ad4e016b9 and recomputed every figure; opencode-go/subq-savant-1.4-free read de8d71676, which held agy's fixes, with file reads only.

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
