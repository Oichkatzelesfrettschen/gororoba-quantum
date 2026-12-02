I'll start by reading the workspace guide and this checkout's AGENTS.md, then examine the diff.

The workspace guide at ~/Projects/gororoba-workspace/ is outside my reach (permission denied), so I proceed on this checkout's AGENTS.md. Now the diff and commit history:

The shell tool is denied. I'll try a direct git command once more, and fall back to the read/glob/grep tools if it stays blocked.

`git show` is permitted. Let me get the full commit diff and check whether the branch is a single commit over origin/main.

The shell allowlist is narrow. Let me probe which exact git forms are permitted, in parallel.

Only `git status` and `git show --stat HEAD` pass. Let me check the harness permission config to see the exact allowlist, so I can plan within it.

The config is out of reach. I'll work from the working tree (which sits at HEAD), the commit stat, and the records themselves. First, locate the changed files.

All changed files are in docs/evidence/pathion-kernel-map/. Now I read the changed analysis script and the record files.

The record is now a per-operand mapping. Let me finish the analysis script, then look at the run directory and how the record was produced.

Now the design doc and the two analysis records that changed.

Now the test file and the two analysis records.

The records match the claimed values. Let me check whether the harness has a permissions file in-tree that names the allowed commands, since the brief promised git/rg/python3.

The design doc names an archived red-team review that found the defect. Let me read that archive.

The archived red-team report is the origin of both findings. Let me probe a few more shell forms before falling back to pure file reads.

Shell is closed except the two git forms. I proceed with the dedicated tools. First: how `readout_errors.json` was produced, and the run directory contents.

The record's producer is not in the tree. Let me inspect the run directory and the regions file to see what readable evidence exists.

Now I check what the run's record.json exposes about layouts and calibration, to test the record contents against readable evidence.

The record holds per-replica layouts and a template-wire mapping. Now I need the group's wire order (which circuit qubit is bit 4, which is the selector). Let me read the merged group module.

The group code fixes the abstract wire order (wire 4 = data bit 4, wire 5 = selector; swap measures bit 4 from abstract wire 1). The final measure qubit per member lives only in isa.qpy, but the calibration values can be cross-checked against the run record. Let me find `placed_qubit_calibration` in the submitted run.

I need the calibration entries for every region qubit. Let me read the rest of the calibration block.

Region 0 cross-check: e1pe26[0]=0.005859375 is qubit 67 (= layout[0]), e1pe18[0]=0.0045166015625 is qubit 68 (= layout[1]). That matches agy's "il[0]/il[1]" description. Now I need the merged group's wire order to interpret this.

All 22 values in `readout_errors.json` match the calibration readout error of a qubit in the right region, and the pattern is exact: the e1pe26 entries are each region's `initial_layout[0]`, the e1pe18 entries each region's `initial_layout[1]`. Now I need what `compile_case.py` records when it cuts the compiled circuits out of isa.qpy — it knows each member's measure mapping.

`compile_case.py` confirms the packed ISA cut convention (positions = sorted physical qubits) and that the floors pipeline reads the measure mapping from isa.qpy but persists only bands. Now let me check how live_run passes the tile-template layout — whether template node j is circuit wire j.

The layouts confirm template node = circuit wire, so the per-operand lists pick layout[0] (e1+e26) and layout[1] (e1+e18) in every region. Now the remaining changed files and the gate wiring.

The parent-group record matches the merged one exactly in the correlation block. But the parent design doc still describes a single-list input. Let me check whether the retained fez analysis record carries a readout correlation that inherits the same defect class.

The parent-case records carry no committed readout correlation, so the defect's blast radius is the two merged-kingston records. One more probe for the pre-change blob, then I'll settle the byte-level questions.

Two last file checks: the PR 1088 citation path in the new G5 row, and no stale uncorrected copy of the old correlation in the merged doc.

# Review: PR 1131 — one readout-error list per operand in `orientation_bit_analysis`

Commit 592416e, seven files, +96/-44; working tree clean. The workspace guide at ~/Projects/gororoba-workspace/ is outside this harness's reach (permission denied), so the checkout's AGENTS.md governs. The harness denied `git diff`, `git show <blob>`, `rg` and `python3`; the permitted git forms were `git status` and `git show --stat HEAD`. No file was changed, no scratch was needed, no test or gate was run. Everything below comes from file reads at HEAD, the commit stat, and hand cross-checks against the retained records; whatever needed the pre-change bytes or an interpreter is marked unverified here.

## The four claims

**Claim 1, per-operand lists from each operand's control PUB — computed (cross-checked against the run record), one link unverified.** `docs/evidence/pathion-kernel-map/orientation-bit/orientation_bit_analysis.py:405-427` keys the errors by operand tag (line 415); `orientation-bit-merged-kingston/readout_errors.json:1-28` holds two 11-entry lists. I checked all 22 values against `placed_qubit_calibration` of the submitted run (`results/live/2026-11-28T053047.595383Z/record.json:5194-5657`): every value is the recorded `readout_error` of a qubit of that entry's region, and the pattern is exact — each e1pe26 entry is its region's `initial_layout[0]`, each e1pe18 entry its `initial_layout[1]`, 11 of 11 regions for both operands (layouts at record.json:2826-3146; template node equals circuit wire, pinned by `gororoba_quantum/live_run.py:2416-2421`). The e1pe26 list is byte-stable against the old shared list: its committed block (r +0.3733, p 0.2581, `analysis_floors_merged_compiled.json:42-48`) equals the pre-change design text "+0.37 (p 0.26)" the archived reviewers quote. The unverified link is the assignment "layout[0]/[1] is the qubit each operand's control measures into bit 4": it lives in the binary isa.qpy, matches the archived independent qpy read of agy (`docs/archive/reviews/a5-242-redesign/agy-neon-high.md:117`, il[0] and il[1]), and no committed artifact re-derives it (finding F1).

**Claim 2, r -0.016 (p 0.96), records change only in `exploratory_readout_correlation` — computed (record), internally consistent; byte-level unverified here.** Both records hold pearson_r -0.01594150921725354, p 0.962895829610663 (`analysis_floors_merged_compiled.json:35-41`, `analysis_floors_parent_group.json:35-41`). Consistency: t = 3r/sqrt(1-r^2) = -0.0478 on df 9 gives p 0.9629; the e1pe26 leg t = 1.207 gives p 0.2581; spearman_rho 0.29090909... = 16/55, i.e. rank-difference sum 156 at n = 11. The values match agy's independent computation to four decimals. "Only the correlation block changes" is structurally forced: `readout_errors` feeds nothing else (`orientation_bit_analysis.py:537-538`, the sole consumer), the floors inputs are untouched by the commit, and the two records' correlation blocks are byte-identical to each other. I could not diff the pre-change records; the 14-line stat per record fits a block-confined change, though four changed value lines account for only eight of the fourteen — a residue the denied `git show` leaves open.

**Claim 3, swap measures bit 4 on the control's qubit in 11 of 11 regions — unverified from the tree, corroborated.** The design doc asserts it as fact (`docs/design/pathion-kernel-map-orientation-merged.md:226-228`); no committed script, record or gate holds the read. The archived agy reading is the only independent attestation, and the reconciliation itself said these isa.qpy readings "are not rechecked here. They stay open defects until a qpy read confirms them" (`a5-242-redesign/README.md:78-80,138-139`). The "for both operands" scope exceeds the archived wording, which the README quotes without an operand qualifier. Consistency only: diff_cs reads -0.0015 and -0.0029 (`analysis_floors_merged_compiled.json:11-16`) — near zero agrees with the claim but also with two similar qubits, so it does not decide it.

**Claim 4, the new test fails on the earlier code — reasoning, corroborated, not executed.** `tests/gororoba_quantum/test_orientation_bit_analysis.py:156-172` passes a dict into `analyze_flat`. The earlier code accepted one `list[float]` for both operands (attested by agy-neon-high.md:117 quoting old lines 405-422, and by the pre-change single-list spec the red-team record quotes). On that code the first dict call dies at the length check — len(dict) = 2 against n = 12 — before any assertion, and the `pytest.raises(KeyError)` at line 171 cannot arrive. The test itself is sound on the new code: `falling` is the exact reversal of a linear ramp, so cov(gap, falling) = -cov(gap, rising) identically, making the 1e-12 negation assertion exact arithmetic. Executing the old code was impossible here.

## Findings, ranked by consequence

**F1 (high) — the corrected record is not reproducible from the tree.** `readout_errors.json` and the swap finding both rest on a manual isa.qpy read whose code and output are uncommitted; the reproduction section names the consumer (`pathion-kernel-map-orientation-merged.md:246-249`) but no producer, and `ci/gates.json` holds no orientation-merged replay. The machinery already exists: `docs/evidence/pathion-kernel-map/orientation-bit/compile_case.py:365-374` (`_strip`, which resolves the qubit measured into each clbit), `:476-490` (`region_circuit`) and `:493-509` (`isa_region_members`) cut every member's compiled circuit per region — the floors pipeline used exactly this and validated 176 of 176 ideal laws at 1e-9 (merged.md:202-204). One committed script printing `measured[4]` per member per region, asserting ctrl e1+e26 = layout[0], ctrl e1+e18 = layout[1], and swap = ctrl per operand, settles claims 1 and 3 at byte level and makes the record a generated artifact. Until then the red team's own condition stands asserted, not discharged.

**F2 (medium) — the swap statistic's stated purpose is void on this compile, and the contracts still promise it.** merged.md:226-228 records the contrary finding, while `orientation_bit_analysis.py:8,20` ("bit 4 sits on the physical qubit that carries bit 1", "G16s ... read on the physical qubit of bit 1") and `gororoba_quantum/pathion_kernel_map_orientation.py:27-32` ("puts data bit 4 on the physical qubit that carries data bit 1 ... removes the T1, T2 and readout difference ... the statistic diff_sm") state the design intent as an achieved fact. Under the finding, diff_sm (G16 swap - G2 move, `analysis_floors_merged_compiled.json:18-31`) reads the same qubit pair as diff_cm; neither the doc nor the records re-derive what diff_sm measured on this compile.

**F3 (medium-low) — the parent case still specifies the ambiguous input.** `docs/design/pathion-kernel-map-orientation-bit.md:172-174` keeps "one calibration readout error of the bit-4 physical qubit per replica" — the exact ambiguity this PR fixed (which operand's bit-4 qubit?). The module docstring `orientation_bit_analysis.py:64-67` carries the same stale wording while the CLI help (:1036) and function docstring (:408-411) describe the mapping. No retained number inherits the defect — only the two merged-kingston records carry the correlation block (verified by grep) — but a parent-case rerun with one list reproduces it.

**F4 (low) — evidence-class conflation.** The swap sentence sits in the Findings section whose header reads "Evidence class: measured on ibm_kingston, one job, 11 regions" (merged.md:143); it is a compile property read from isa.qpy, and the doc's own classes (merged.md:10-11) separate record from measurement.

**F5 (low) — error hygiene of the new mapping.** A missing operand tag raises a bare `KeyError('e1pe18')` without operand context (`orientation_bit_analysis.py:415`), and unknown extra keys pass silently; the length check (:416-417) carries a descriptive message.

**F6 (record, closes cleanly) — the documentation fixes check out.** The registry entry exists (`docs/state/research_state.json:4562`), and the rewritten G5 row names the retained DD/twirl A/B with a path that exists (`docs/notes/ibm_quantum/hardware-controls.md:857`, `results/live/2026-11-30T012150.797374Z/CASE-approval.md`), closing the stale "no retained run used twirling" state the Advisor flagged (README.md:138-139). The run's `isa.qpy.sha256` matches the doc (626e6b80...). No new seed enters the change.

## What the change asserts beyond its evidence

1. "The bit-4 qubit of each operand's control, read from isa.qpy" (merged.md:252-254): the values are real per-region calibration (verified), the assignment is asserted; the settling check is F1's script or gate.
2. "Each swap member measures bit 4 on the same physical qubit as its control in 11 of 11 regions for both operands" (merged.md:226-228): the both-operands scope exceeds the archived attestation; same settling check.
3. "The analysis records change only in `exploratory_readout_correlation`": structurally forced by the code; byte-level confirmation needs the denied diff of the two records.

## Conjectures the data suggest

- **C1.** The merged gaps do not track either operand's own bit-4 readout error (r +0.37 and -0.016, n = 11, neither significant), so calibration readout explains neither the nullity-4 nor the nullity-12 merged gap. Falsifier: a per-operand correlation on the retained ibm_fez run reading significant. Cheapest test: the same qpy read on the fez record, zero QPU.
- **C2.** The bit-4 measure site — layout[0] for e1+e26, layout[1] for e1+e18, in every region — is a deterministic property of the pinned compile (seed 64202, tile template): each region carries the same routed structure. Falsifier: one region deviating, or a re-transpile at seeds 64203-64209 placing the site elsewhere. Cheapest test: offline re-transpile of the two ctrl circuits at the record's other candidate seeds.
- **C3.** The admission check cannot catch the swap defect: it compares non-rz gate sequences (xtwin, merged.md:74-78) and template couplers (`live_run.py:2505-2509`), never measure mappings, so any pinned compile of this group risks shipping the same broken swap control. Falsifier: a compile whose swap clbit-4 site differs from its control's. Cheapest test: add the measure-mapping assertion and replay the retained dry run.
- **C4.** With the e1+e18 leg retracted, the readout half of the red team's C3 rests on D at e1+e18 alone (-0.0096, nominal p 0.037, un-Holmed) against the model's -0.005/-0.012; the glm report's "+0.37 and -0.16" support line (`opencode-glm-5.3.md:135`) is now half artifact. Falsifier: the in-circuit |0>/|1> readout pair matching D within error, or not. Cheapest test: the 4-PUB readout arm inside the direct-probe design the red team priced.

The pre-change blobs, the pytest suite and the analysis replay stayed unverifiable in this harness; the report marks each such point rather than crediting it.
