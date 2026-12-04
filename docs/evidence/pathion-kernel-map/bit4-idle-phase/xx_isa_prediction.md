# Frozen M1 and M2 on the XX arm's own compile: prediction and decision rule

Written 2026-12-02, before any score on the XX arm's compile ran (pool row QPU-80; owner decision of 2026-12-01: score the
XX arm's own ISA, no QPU submission). The producer [bit4_idle_phase.py](bit4_idle_phase.py) fitted M0 to M3 on the
baseline compile (results/live/2026-11-30T013833.990255Z) and scored the XX arm by padding XX onto that compile. The XX
arm ran on its own compile, results/live/2026-11-30T014017.250890Z: the same six qubits and coupled edges in every
region, with 157 CZ per region and arm against 149 (transpiler seed index 268 against 266).

## What ran

The client padded the XX pulses and submitted them: `submitted-isa.qpy` of the XX run holds the X pulses and delays and
`isa.qpy` holds none. The producer's `Region.sched(plus, "all")` on that `isa.qpy` reproduces the submitted pulse
timeline, aligned at the circuit end, in 80 of 80 region and arm pairs (five units, eight regions, two arms; measured
2026-12-02). Scoring the producer's XX path on the XX `isa.qpy` therefore scores the circuit that ran.

## Method, fixed before the run

- No refit. Each model takes the parameters and visibility `oos.json` retains for its region (primary bounds), mapped by
  physical qubit and edge name; M0 takes its retained V0. The rounding of the retained values is measured by a parity
  control: the same scoring on the baseline compile must reproduce the retained `g16_under_xx` of each region.
- Scores per region, model and unit against the XX arm's own counts: the full-contrast residual sum of squares (RSS)
  over the 32 outputs, and G16 on the ideal support. Each table holds the cross-compile score (baseline compile, XX
  padded) beside the own-compile score, so each region's change is visible.
- The twirled XX arm (results/live/2026-11-30T014308.566921Z) stays out: its circuits differ per randomization, and its
  record retains no per-randomization compile.

## Predictions

- P1. Mean G16 of M1 over the 8 regions on the own compile lies within 0.03 of the cross-compile -0.0026.
- P2. Mean G16 of M2 on the own compile stays below -0.08 (a CZ phase is not refocused by XX, and the own compile holds
  more CZ).
- P3. On the fit unit ckmap_e1pe26, the full-contrast RSS of M1 is below that of M2 in at least 5 of 8 regions on the own
  compile.
- P4. M1 does not separate from M0: the RSS of M1 and M0 on ckmap_e1pe26 differ by less than 10 percent of M0's in at
  least 5 of 8 regions on the own compile.

## Decision rule

M1's apparent advantage survives on the circuit that ran when P3 holds on the own compile. P4 reports whether that
advantage is over M2 alone or also over visibility alone; G16 cannot separate M1 from M0, since both read near 0 under
XX. The reading is post hoc: both models were built knowing the hardware XX arm read +0.004.

## Limits stated before the run (owner, 2026-12-01)

A surviving advantage favors M1 as a predictor of this arm. It does not isolate an idle phase as the mechanism, and it
does not establish a causal effect of the decoupling.
