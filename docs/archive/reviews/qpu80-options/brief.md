# Brief: red team of the three next steps for QPU-80 (A5-242 orientation bit, gororoba-quantum)

Read first: AGENTS.md and ci/AGENTS.md of this checkout (main at the time of writing), then the records named below. Work read-only: change no file, never commit, push, stash, submit to any provider or start a cloud resource, spawn no subagents. You may read files, run git, and run python3 with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 for computations under 5 minutes each that write only under /tmp (qiskit 2.6.2 and qiskit-aer are installed). Draw no random numbers; if a test needs a seed, name it as a QRNG draw to take later. Paths are repository-relative.

## State, with sources

- A5-242 asks whether the bit-4 character gap G16 = lambda_16 - lambda_0 of the IBM kernel map follows the orientation qubit (docs/design/pathion-kernel-map-orientation-bit.md, the parent case; docs/design/pathion-kernel-map-orientation-merged.md, the merged ibm_kingston case that ran and reads unresolved; findings ledger row A5-242 in docs/evidence/a5-exceptional-fibers/ledger.tsv; A5-606 there says the readout twins are the primaries times e16).
- Idle-phase producer docs/evidence/pathion-kernel-map/bit4-idle-phase/ (README, bit4_idle_phase.py, oos.json): on the PR 1088 baseline compile, models M0 (visibility), M1 (wire detunings + edge ZZ), M2 (CZ conditional phase), M3 (both).
- PR 1135 (merged): bit4_xx_isa.py and xx_isa.json score the frozen fits on the XX-decoupled arm's own compile (results/live/2026-11-30T014017.250890Z), with the prediction committed first (xx_isa_prediction.md). With visibility matched on the XX counts, M1 equals visibility alone (within 10 percent in 8 of 8 regions) and M2's static CZ phase fails in 8 of 8, on both compiles. Region 1 of the XX arm reads hardware G16 -0.14 against about 0 elsewhere. Review record: docs/archive/reviews/bit4-idle-phase-xx-isa/.
- PR 1136 (merged): every retained orientation compile measures the swap member's bit 4 on its control's qubit (all members share one initial layout; routing ends the swap on the control's final sites on all six bits); the merged admission check now refuses it (scripts/pathion_kernel_map_orientation_merged_check.py). Review record: docs/archive/reviews/orientation-merged-swap-readout-guard/. The parent check scripts/pathion_kernel_map_orientation_check.py reads no readout site.
- The three DD/twirl arms: results/live/2026-11-30T013833.990255Z (baseline), T014017.250890Z (XX), T014308.566921Z (XX + twirl); per-region counts in each collect.json [1]["measured"][member][region].

## The three options under review (each is a claim, not a recommendation)

O1. Close A5-242 at unresolved with every record filed; QPU-80 and QPU-138 move to done. Claim: no zero-QPU computation can change the A5-242 reading, and no QPU case is justified by the evidence. Falsifier: a computation on retained data whose outcome would change the ledger row's reading or justify a case.

O2. Offline swap design: search compiles on the retained ibm_kingston target (gororoba_quantum/calibration_snapshot.py build_target, or docs/evidence/heron_platform/targets.json) for a swap member whose bit 4 ends on the control's bit-1 qubit (a final-site constraint), within the merged design's 20 percent CZ bound. Claim: this decides whether a working swap control is buildable. Falsifier: a construction that separates the readout site without a final-site constraint, or a reason the separation would not answer A5-242 even if buildable.

O3. Region-1 check: read whether twirling removes region 1's -0.14 XX-arm gap (the twirled arm's region-1 G16 and fit). Claim: it tells a coherent error from readout or incoherent error in that region. Falsifier: a reason the twirl arm cannot discriminate (its compile, its readout, its shots).

## Questions

For each option, granularly: what it would establish, its exact cheapest test (command or function and inputs), its cost and host, what each outcome would change in the A5-242 reading or the ledger, and its failure modes. Then:
- Which combination is better than any single option, and in what order? Is there a fourth option the evidence suggests (for example a test that needs no swap at all)?
- Run O3 yourself if it is a short read of retained JSON, and report the numbers with the command.
- For O2, state whether a final-site constraint is expressible in Qiskit 2.6 transpilation (initial_layout plus routing, a fixed final layout, or a post-routing permutation) and what it would cost in CZ, citing source.
- Defects in the merged records or claims named above, with file:line.
- Conjectures with falsifiers and cheapest tests.

Report ranked by consequence, every claim tied to a file:line or a command with its output, each marked proved, computed, measured or hypothesis. Print it as your answer, under 200 lines.
