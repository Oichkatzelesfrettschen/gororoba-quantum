# Swap readout-site admission guard (PR 1136, opened as 1134): local review

The owner chose a codex gpt-daybreak-blue review on 2026-12-01 (read-only, MCP servers off but arxiv and zbmath). It
read head d7673c1c3 on one [brief](brief.md): [report](codex-daybreak-blue.md). Dispositions:

| Finding | Disposition |
|---|---|
| Fused PUB: the guard read every register of the PUB, so another component could supply a bit-4 site | fixed in 387cb8275: `readout_sites` keys sites by replica from the member's `registers_by_replica` and requires one measurement per replica; new test `test_readout_sites_read_only_the_member_registers_of_a_fused_pub` |
| The design named a missing shared layout, while every member already compiles from the control's initial layout (`live_run.py`, per-member `_compile(..., layout)`) | fixed in 387cb8275: verified in source; the design now names a final-site constraint and states the moving pass as a hypothesis with its falsifier |
| The design said the check refuses all six named compiles | fixed in 387cb8275: narrowed to the three merged dry runs; the parent group's check is unchanged |
| Present-tense "admitted" lines contradict the new refusal | fixed in 387cb8275: lines 4, 50, 78 and 135 are dated 2026-11-28 or marked historical |
| Dates written as 2026-12-02 while the local date was 2026-12-01 | refuted: repository records and logs use UTC dates; the change landed on 2026-12-02 UTC |
| Test docstring names only the xtwin guard | fixed in 387cb8275 |
| Advisor (last): narrow "every retained compile" to a census; confirm the shared initial layout on the record; point the parent case at the failure | fixed: an unfiltered census of results/live finds the same seven compiles (236 swap readouts of bit 4, all on the control's qubit); the record's per-region `initial_layout` is shared and the swap's measured sites equal the control's on all six bits; the parent design doc carries a dated correction |
| Conjecture: paired routing with a terminal-site constraint (swap's bit 4 on the control's bit-1 qubit), tested offline by a bounded candidate search on the retained ibm_kingston target | recorded, not run; it is the design decision left to the owner |
