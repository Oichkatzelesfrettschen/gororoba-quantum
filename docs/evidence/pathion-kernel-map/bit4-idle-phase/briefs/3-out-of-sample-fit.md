# Brief: QPU-80 out-of-sample test of the idle-phase model (one worker, sonnet)

## Outcome
Decide whether a per-region model of static phase noise, fitted on one operand, predicts held-out circuits better than a
visibility-only null. Done means the table below with R^2 or chi-square per held-out circuit for both models, and a verdict.

Data (gororoba-quantum on ALIENWARE, ~/Projects/gororoba-workspace/gororoba-quantum; run `git fetch origin` and read
origin/main, or the copies in ~/scratch/qpu80-sweep/retained/):
- PR 1088 baseline run results/live/2026-11-30T013833.990255Z: isa.qpy (packed ISA, 8 replica regions) and collect.json
  (`measured`: per replica the 64-outcome laws of each member, plus and minus).
- Units on the same 8 regions: ckmap_e1pe26 (fit), and held out ckmap_e1pie26, ckmap_e1mie26, ckmap_e1pe3, ckmap_e1pie3.
- Ideal laws: gororoba_quantum/pathion_complex_kernel_map.py pathion_complex_kernel_map_group(); contrast
  pathion_kernel_map.output_contrast(plus, minus) gives a 32-bin vector per replica.
- Existing simulation code to reuse: ~/scratch/qpu80-sweep/qpu80_wires.py and qpu80_extend.py (your earlier work), with
  their controls.

## Method
For each replica region r: cut that region's member circuits from the packed ISA (each unit's plus and minus), schedule
ALAP with the durations the earlier scripts used. Model M1: a static detuning Delta_q on each of the six local wires over its
idle windows plus static ZZ zeta_e on each coupled edge (physical convention exp(-i 2 pi zeta t ZZ / 2) over windows where both
idle), times one visibility factor V_r. Model M0: the ideal contrast times V_r alone. Fit M1 and M0 per region on the 32-bin
contrast of ckmap_e1pe26 only (least squares, deterministic optimizer from fixed starting points, a small grid of starts; no
random draw). Then predict, with the fitted parameters frozen, the 32-bin contrasts of the four held-out units on the same
region, and report per unit the residual sum of squares of M1 and M0 and R^2 = 1 - RSS/TSS. Also report the fitted
parameter magnitudes per region, which wires carry them, and G16 of each held-out unit, model against hardware.
Prediction (parent, written before the run): if the idle-phase hypothesis is right, M1 beats M0 on the complex twins
e1pie26 and e1mie26 (whose G16 hardware sign is opposite to e1pe26) on at least 6 of 8 regions; if M1 wins only on the fitted
unit, the model overfits and the hypothesis is not supported.

## Constraints (owner rules)
- Compute on ALIENWARE only ("No jobs on the build host"); write only under ~/scratch/qpu80-sweep/.
- Change no tracked repository file; no commit, push or stash; no provider job or API read; no random seed.
- GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096; ~/venvs/gq-max/bin/python. Spawn no subagents.
- Budget: three approaches, then a stop report with the partial result. Keep wall time under 90 minutes.

## Report (final message, under 450 words)
First line STATUS: done | blocked. Control results, the table (region x held-out unit: RSS M1, RSS M0, R^2 M1), the count of
regions where M1 beats M0 per held-out unit, fitted magnitudes, G16 model vs hardware for held-out units, prediction verdict,
script path and sha256, result path and sha256.
