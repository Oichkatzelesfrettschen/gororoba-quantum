# Brief: gororoba-quantum PR 1134, the swap readout-site admission guard

Read first: workspace/AGENTS.md, then the sections "Reviews and merges detail" and "Comments, commits and pull-request detail" of gororoba-infrastructure/workspace/reference.md, then AGENTS.md, scripts/AGENTS.md and ci/AGENTS.md of the worktree. Work read-only: change no file except your report; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. You may run git, `gh pr view 1134`, and python3 with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 (qiskit is installed); keep each computation under 5 minutes, in a scratch directory under the session scratch directory outside every repository. Draw no random numbers.

Material: the worktree /home/eirikr/worktrees/gororoba-quantum/orientation-merged-swap-readout-guard on branch orientation-merged-swap-readout-guard (head d7673c1c3); the diff is `git diff origin/main...HEAD` there. The untracked compile archives of the dry runs are in results/live/archives/ (named by the sha256 in each run's isa.qpy.sha256); read them from there.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. role_template (gororoba_quantum/pathion_kernel_map_orientation.py, swap_wires branch) builds the swap member as the control with data wires 1 and 4 relabeled for gates and measurement alike, so a layout chosen per member can map it back onto the control's qubits. Status: computed (code reading). Falsifier: a gate or measurement of the swap member that is not the control's under the permutation (1 4).
2. Every retained orientation compile measures each swap member's data bit 4 on its control's bit-4 qubit in every region, and never on the control's bit-1 qubit: the parent-group dry runs results/live/2026-11-27T225727.770557Z (ibm_fez), T225850.191883Z (ibm_kingston), T230015.212103Z (ibm_marrakesh), and the merged dry runs 2026-11-28T035012.386370Z, T041415.297826Z, T052940.223096Z. Status: computed (reading each archive). Falsifier: one region of one swap member whose bit-4 measured qubit differs from its control's.
3. The new rule swap_site_failures with readers readout_sites, member_circuits and compiled_circuits (scripts/pathion_kernel_map_orientation_merged_check.py) refuses exactly the four swap members of the pinned and binding merged dry runs and leaves every earlier rule's verdict unchanged. Status: computed (failures(record, 11, 16.8, run) on each run). Falsifier: a verdict line added or removed other than the four swap lines, or a plan with a separated swap that the rule refuses.
4. The test test_swap_guard_refuses_the_retained_merged_compile reads the tracked isa.qpy of results/live/2026-11-28T053047.595383Z, whose sha256 equals the binding dry run's isa.qpy.sha256, so it exercises the admitted compile without the untracked archive. Status: computed. Falsifier: digest mismatch, or a register naming that makes bit_sites read a bit other than data bit 4.
5. The isolated reference member (`*_isolated`) and members of other groups stay out of the comparison, and a register whose index-4 clbit belongs to the ancilla or another member cannot be confused with data bit 4. Status: hypothesis. Falsifier: a PUB layout where register index 4 is not data bit 4.

## Questions to answer

- Defects in the code, test and docs (docs/design/pathion-kernel-map-orientation-merged.md "Readout site of the swap member", the module docstring), with file:line.
- Does the refusal of every retained plan break any other test, gate (ci/gates.json) or document that expects the merged plan admitted?
- Conjecture where nothing is posited: a construction of the swap member that survives per-member layout (for example tying its initial layout to the control's), with its falsifier and the cheapest offline test; do not run a provider job.

Report ranked by consequence, every claim tied to a file:line or a command with its output, each marked proved, computed, measured or hypothesis. Print it as your answer, under 150 lines.
