# Brief: red team of the QPU-80 zero-QPU noise sweep and the A5-242 bit-4 gap, from several angles

Read first: AGENTS.md of this checkout (gororoba-quantum, branch a5-242-redesign-review). Work read-only: change no file,
never commit, push or stash, submit nothing to any provider, spawn no subagents. You may run git, rg and python3 with
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 (computations under 10 minutes, scratch only under /tmp/agy-qpu80/).

Material: docs/archive/reviews/a5-242-redesign/README.md (sections "A reproduced observation" and "Noise sweep"),
docs/archive/reviews/a5-242-redesign/noise-sweep/README.md and out_retained/result.json, g16_dd_reading.py and .json,
the six runs it reads (results/live/2026-11-29T18{4307,4443,4621}* and 2026-11-30T01{3833,4017,4308}*),
results/live/pathion_complex_map_coherent_phase.json, docs/evidence/pathion-kernel-map/nhat-bias/nhat_spectral.py.

## Claims under review (each a claim, not a fact)

1. On the retained 149-CZ compile of ckmap_e1pe26, no single bit-4 idle mechanism (static ZZ with neighbors, quasi-static
   detuning, Markovian dephasing) in the swept range reproduces the measured G16 of -0.126 to -0.165. Status: computed
   (noise-sweep/README.md). Falsifier: a flaw in the sweep (estimator, schedule, durations, qubit mapping, padding) that
   changes the conclusion.
2. The gap therefore needs a mechanism beyond the bit-4 wire's idle noise. Status: inference. Falsifier: a bit-4-only
   mechanism the sweep omitted that reproduces it.
3. The DD-free gap is a stable property of the 149-CZ compile (fez -0.126, kingston -0.165), not chance. Status: measured,
   two runs. Falsifier: an analysis of the retained replicas showing it is carried by a few replicas or a readout artifact.

## Angles to attack, each with the cheapest decisive computation

- Estimator: can G16 = lambda_16 - lambda_0 be negative from readout asymmetry or from relaxation alone (T1 on any wire)?
  Compute it from the ideal law under a per-qubit assignment matrix and under amplitude damping.
- Circuit: which wires' idle windows and which CZ partners couple to data bit 4 in the retained ISA; is the measured
  qubit of bit 4 the same physical qubit across the PR 1077 fez compile and the PR 1088 baseline?
- Crosstalk: static ZZ on every coupled edge of the region (not only bit 4's), and spectator-induced phase during CZs.
- Coherent gate error: sx over-rotation or CZ conditional-phase error on the wires feeding bit 4.
- Statistics: replica structure, visibility floors, leave-one-out, the readout pair if the runs hold one.
- What the sweep's assumptions (October durations, a fixed measured qubit with no carrier tracking, a 6-qubit cut of a
  packed ISA) could change.
- Conjectures: name the mechanism you rank first, its falsifier and the cheapest zero-QPU test.

Report ranked by consequence, every finding tied to a file:line or a command with its output, marked proved, computed,
measured or hypothesis. Print the report as your answer, under 300 lines.
