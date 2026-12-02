# bit-4 idle-phase producer (PR 1126): local review

The owner chose codex and an opencode glm red team on 2026-12-01. Both ran read-only on one [brief](brief.md):
[codex](codex-daybreak-blue.md) and [opencode glm-5.3](opencode-glm-5.3.md). Both confirm the core claims: the records are
seed-free and float-free, the gate replays them, and every README verdict number follows from `oos.json`. The glm run had no
shell beyond `git diff`, so its checks are static.

| Finding | Reviewer | Disposition |
|---|---|---|
| `--self-test` is on no gate path | codex | fixed: gate `core-bit4-idle-phase-self-test` |
| independent fit starts ran serially | codex, glm | fixed: every (region, model, start) fit is one ordered_map item; the Gauss-Hermite node sum stays one item's reduction, and the README gives the reason |
| fit convergence was never checked | codex | fixed: every selected fit records status, nfev, optimality and success, and the producer raises on failure; all 32 selected fits end on a tolerance |
| the M2 start basis was thin | codex, glm | fixed: 66 deterministic starts; fit parity stays 4 of 8 and twin loss 7 of 8 |
| parity with the retained records was enforced at 12 values | glm | fixed: `--out` and `--check` compare 4,118 mapped values within 5.0e-7 |
| no control put a truth beyond the bound | glm | fixed: a bound-corner control; its first pass rule failed in all 8 regions, so the enforced rule is weaker, and the README states both |
| 150 rows, parameter counts, the reproduction claim, the XX wording | codex, glm | fixed in the README |
| docs/README.md map row; gate seconds | glm | fixed |
| unweighted RSS is descriptive, not model selection | codex | boundary: stated in the README limits; a shot-noise-weighted score is untested |
| the XX arm's own ISA is in the tree | glm | boundary: stated in the README limits and named as the next zero-QPU test of pool row QPU-138 |
| a same-ISA hardware acquisition would settle the cause | codex | boundary: needs a provider case and the owner's approval |
