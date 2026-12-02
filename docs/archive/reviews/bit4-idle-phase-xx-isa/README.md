# Frozen fits on the XX arm's own compile (PR 1135): local review

The owner chose two red teams on 2026-12-01: opencode glm-5.3 and agy gemini-4-neon-high. The owner's instruction
was to rely on whichever found more, and otherwise both; both ran. Both read head 33d42c623 on one [brief](brief.md):
- [agy neon high](agy-gemini-4-neon-high.md) ran read-only with every agy MCP server disabled. It found more, with computations.
- [opencode glm](opencode-glm-5.3.md) ran through `workspace/opencode-redteam.sh` of gororoba-infrastructure. Its shell was denied, so it verified by reading.

| Finding | Reviewer | Disposition |
|---|---|---|
| The M1-versus-M0 split and P4 follow the baseline-fitted visibilities: with visibility matched on the XX counts, M1 is within 1.4 percent of M0 and below M2 in 8 of 8 regions | agy (computed); glm conjecture C2 | fixed in 015b15486 and ec130decf: the record carries the visibility-matched RSS beside the frozen one (8 of 8 within 10 percent of M0 and below M2, both compiles); the README reading is rewritten |
| The producer's baseline inputs (baseline isa.qpy, collect.json, duration table) were read unpinned | agy | fixed in 015b15486: `input_digests` calls the producer's pinned check |
| The timeline check compared end offsets and names only | agy, glm | fixed in 015b15486: start, end, qubits and angles of every pulse, the region qubits, and no barrier |
| Both arms' CZ counts were recorded without a check | agy | fixed in 015b15486: required equal |
| The Aer control covered only an identity wire order | agy | fixed in 015b15486: it also runs on ckmap_e1pe3, whose wires are permuted |
| The wire-permuted mutant is sign-blind and binds no mapping | agy, glm | fixed in the README: stated as a sensitivity check only |
| The self-test gate's 10 s estimate, against 4 to 62 s measured | glm | fixed in 015b15486: 60 s |
| CZ counts quoted for the fit unit only; `isa.qpy` said to hold "none" of the pulses; "opposite direction" for P4 | agy | fixed in ec130decf |
| M2's degradation attributed to the added CZ alone; region 3 improves | glm, agy | fixed in ec130decf: routing change and CZ count stated as not separated |
| The zero control reads 0 against the producer's 1e-16 | glm | fixed in ec130decf: the noiseless conditional contrast is exact, stated |
| docs/README.md map row omitted the new files | agy | fixed in ec130decf |
| Shot-noise weighting of the RSS | agy computed zero changed counts on the fit unit | recorded in the README as reviewer-computed, not retained |
| Conjectures: drift across the three arms in region 3; baseline M1 visibility overfit in regions 4, 6, 7; a coherent non-Z error in region 1 that twirling removes | agy, glm | recorded, not run |
| Advisor (last): last-bit control values in the replayed bytes; the growth sentence; a pointer from "Verdict on the prediction" | fixed in 5486b4095 and the commit after it: the record states tolerances and `--self-test` prints measured values; the README says the cross-to-own growth comes from M2's shape (one frozen visibility per model on both compiles) and the M0 split is a scale effect; the verdict section points at the successor |
| QPU-80 next step: close at unresolved | agy, glm | goes to the owner |

The prediction file `xx_isa_prediction.md` is unchanged since 78271874f. The visibility-matched reading was added
after the review and is labeled post hoc.
