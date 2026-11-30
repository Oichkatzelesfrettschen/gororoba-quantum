# Brief: red team of the next A5-242 step (pool row QPU-80) and mining of design antipatterns in the retained hardware records

Read first: the workspace AGENTS.md (the workspace guide), then the section "Reviews and merges
detail" of the workspace reference if you can reach it,
then AGENTS.md of this checkout (gororoba-quantum at origin/main, `git log -1` names the commit). Work read-only:
change no file; never commit, push, stash, submit to any quantum provider, read a provider API or start a cloud
resource; spawn no subagents. You may run git, rg, and python3 with
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 for local reads and noiseless or noise-model simulation, each
computation under 10 minutes, writing scratch files only under /tmp/a5-242-redteam-<your-name>/. Draw no random seed;
every computation you run is deterministic or names its seed as a value already retained in the file you read it from.

Material: this checkout. Records cited below are repository-relative.

## Background (each line names its source; read the source, do not trust the line)

- Ledger row A5-242 (docs/evidence/a5-exceptional-fibers/ledger.tsv): on ibm_fez the character of data bit 4 (the
  orientation-phase qubit) contracts faster than the zero character at nullity-4 units and slower at nullity-12 units;
  the reading was formed after the data; hypothesis: the orientation qubit decays at an operand-dependent rate set by the
  compiled SELECT. Ledger row A5-606 (proved): the readout twins are the primaries times e16, so a twin run is the primary
  circuit with the bit-4 qubit's states exchanged and a twin-primary difference carries no algebraic information.
- The merged-diagonal case on ibm_kingston: docs/design/pathion-kernel-map-orientation-merged.md (sections "Findings",
  "Verdict", "Falsifiers", "Exploratory") and run results/live/2026-11-28T053047.595383Z (job dc56efeq4uuc73a9r0i0, 11
  regions). The predecessors: docs/design/pathion-kernel-map-orientation-bit.md and
  docs/design/pathion-kernel-map-orientation-architecture.md (placement model, guard-1 region maxima, routed CZ counts).
- Pool row QPU-80 (owner decision): "A5-242 next step after the unresolved kingston run (scatter 1.5x the retained;
  e1+e18 control gap -0.015 against +0.103): a two-job rerun for power, a different design, or close at unresolved".
- Hardware rules: AGENTS.md "QPU time and calibration", "Hardware services" and docs/notes/algebra_circuit_rules.md
  ("Hardware probes": mutation test, arms +, -, -, +, a null arm). The primary IBM account holds 370 of 600 s of its
  rolling 28-day window (usage() read 2026-11-30); the backup account has no access. IBM serves 16 or more qubits or a
  question about the device itself.
- The one retained DD and twirl A/B: results/live/2026-11-30T012150.797374Z/CASE-approval.md (ibm_kingston, one
  six-qubit placement, reported not decided).
- Cross-record context: results/live/PATHION_KERNEL_MAP_FINDINGS.md, docs/evidence/pathion-kernel-map/evidence_pivots.md
  and evidence_table.csv, docs/evidence/a5-exceptional-fibers/hardware-reinterpretation-audit.md,
  docs/evidence/a5-mutation-label-swap/README.md (schedules by device), docs/notes/ibm_quantum/hardware-controls.md.

## Claims under review (each a claim, not a fact; justify or falsify each)

1. The kingston run leaves A5-242 unresolved rather than refuted. Status: measured (the design doc's Findings). Support:
   no preregistered rejection; G16 ctrl at e1 + e18 reads -0.015 +- 0.038 against the retained +0.103. Falsifier: a
   preregistered falsifier of the row that the run fires, or a power computation showing the run resolved the retained
   effect size.
2. A two-job rerun of the same merged design resolves the retained effect. Status: hypothesis. Support: the design's
   power table (0.926 and 0.644 nominal) used a per-replica scatter of 0.083 and 0.082; the run measured a region scatter
   of 0.147 and 0.125. Falsifier: a power computation at the measured scatter, with the seconds such a rerun costs against
   370 s.
3. The question A5-242 asks is a device question (A5-606), so an IBM job is admissible under the routing rule.
   Status: inference. Falsifier: a statement in A5-242 or A5-606 that the bit-4 difference carries algebraic content.
4. The operand-dependent decay hypothesis is identifiable at the routed depth (about 92 to 102 CZ per unit). Status:
   hypothesis. Falsifier: retained visibilities at that depth (PATHION_KERNEL_MAP_FINDINGS.md) too low for the effect.

## Questions to answer

- Decision: close at unresolved, rerun for power, or a different design. For your recommendation give the full design:
  question, circuits (qubits, logical and routed CZ, schedule matching between arms), arms in +, -, -, + order, the null
  arm, the mutation control, readout and coherent-error controls (DD, twirl, readout pair) with the reason each is in or
  out, shots, expected QPU seconds against 370 s, power at the measured scatter, preregistered rule and falsifiers.
  Consider designs that measure the bit-4 qubit's decay directly as a device property (for example a T1 or Ramsey
  readout of that qubit placed inside the compiled SELECT schedule of each operand, matched schedules between
  operands, or a shallower block), and say which reaches a decision the merged design could not.
- Antipattern mining (the owner's request: "analyze and mine multidimensionally and harvest so we know how NOT to build a
  design"): across the retained hardware records (IBM, IQM, Quantum Inspire, Quandela) list the design antipatterns that
  produced unresolved, voided or reinterpreted readings. For each: the records that show it (path and the quantity), the
  mechanism, the dimension it lives on (device, depth, placement, estimator, preregistration, analysis stage, cost), the
  check that would have caught it before the submit, and whether a gate in ci/ or a rule in AGENTS.md already carries
  that check. Examples to test, not to accept: power planned from per-replica scatter; admission minima above the
  reachable region count; readings formed after the data; equal CZ count taken for equal schedule; a shared null
  correlating subtracted estimates; floors chosen after the run.
- Conjecture where nothing is posited: structure in the retained bit-4 readings across fez, kingston and the twins; each
  conjecture with its falsifier and cheapest test.
- Defects: code, claims and records, with file:line.

Report ranked by consequence, every claim tied to a file:line, a command with its output, or a theorem name, each marked
proved, computed, measured or hypothesis. Print the report as your answer, under 400 lines.
