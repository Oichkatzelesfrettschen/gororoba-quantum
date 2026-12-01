# Per-operand readout list (PR 1131): local review

The owner chose an opencode glm-5.3 red team on 2026-12-01. It ran read-only on one [brief](brief.md):
[report](opencode-glm-5.3.md). It found no wrong number. Its findings and their dispositions:

| Finding | Disposition |
|---|---|
| F1: the corrected list and the swap finding rest on an uncommitted read of `isa.qpy` | fixed: `orientation-bit-merged-kingston/readout_qubits.py` writes `readout_errors.json` (`--out`) and checks it and both compile properties (`--check`, gate `core-a5-242-readout-qubits`); it maps the PUBs through `parallel.py` and is linted and typed through `ci/pr_checks.sh` |
| F2: module docstrings state the swap separation as achieved | fixed in `orientation_bit_analysis.py` and `gororoba_quantum/pathion_kernel_map_orientation.py` |
| F3: the parent case and a docstring still name one list | fixed in `pathion-kernel-map-orientation-bit.md` and the docstring |
| F4: the swap sentence sat under the measured findings | fixed: marked a compile property read from `isa.qpy` |
| F5: a missing or unknown operand key raised a bare KeyError | fixed: both raise with the operand named |
| C1 to C4: conjectures (fez per-operand correlation, deterministic bit-4 site, an admission check on measure mappings, the readout leg of the earlier conjecture) | recorded, not run; C3 is the cheapest guard for future cases |

The Advisor reviewed last and narrowed the swap statement: the check reads the final measure site, so the record says the
swap keeps the control's readout qubit, not that the two members share a carrier path (their CZ counts differ).
