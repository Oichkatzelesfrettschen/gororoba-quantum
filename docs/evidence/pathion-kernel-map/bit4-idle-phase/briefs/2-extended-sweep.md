# Brief: extend the QPU-80 noise sweep (one worker, sonnet)

## Outcome
On the retained 149-CZ compile of ckmap_e1pe26 (results/live/2026-11-30T013833.990255Z/isa.qpy, PUBs 10 and 11, replica 0),
compute G16 = lambda_16 - lambda_0 under four new mechanism families, without and with XX decoupling padded on all qubits,
and report which (if any) reproduces the measured DD-free gap of -0.126 to -0.165 at a strength the ibm_kingston calibration
supports, and whether decoupling removes it. Done means a table and the reproduction strengths.

The first sweep and its code are on ALIENWARE in ~/scratch/qpu80-sweep/ (qpu80_retained.py, qpu80_core.py, qpu80_lib.py;
result out_retained/result.json). It found that static ZZ on the bit-4 wire alone gives the wrong sign, quasi-static
detuning reaches -0.047, and dephasing is too weak (gororoba-quantum branch a5-242-redesign-review,
docs/archive/reviews/a5-242-redesign/noise-sweep/README.md). Reuse that code and its G16 estimator and control.

Mechanisms:
D. static ZZ on every coupled edge of the 6-qubit region during all idle windows (xi in {20, 50, 100} kHz, both signs);
E. readout assignment error: per-qubit P(1|0) and P(0|1), first from the calibration the run recorded
   (record.json placed_qubit_calibration of results/live/2026-11-30T013833.990255Z, or the dry-run record it names), then an
   asymmetric sweep on the bit-4 qubit alone (P(0|1) - P(1|0) in {0.01, 0.03, 0.05});
F. amplitude damping (T1) on every wire over its idle windows, from the recorded calibration, then T1 halved;
G. coherent error: sx over-rotation of +-1 and +-2 percent on each wire, and a CZ conditional-phase error of +-0.05 rad.
Prediction (parent, before the run): E with asymmetric readout on bit 4 and D with all-edge ZZ are the only families
that can give a negative G16 of order 0.1; readout error is untouched by XX decoupling.

## Constraints (owner rules)
- Compute on ALIENWARE (ssh laptop-wsl) only; "No jobs on the build host". Write only under ~/scratch/qpu80-sweep/.
- Change no tracked repository file; no commit, push or stash; no provider job or API read; no new random seed
  (quadrature or exact density matrices only).
- GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096; interpreter ~/venvs/gq-max/bin/python.
- Spawn no subagents. At most three distinct approaches, then a stop report.

## Report (final message, under 400 words)
First line STATUS: done | blocked. The control (noiseless G16 = 0), the table (mechanism x strength x {no DD, XX all}),
the calibration values used with their source path, which family reproduces the gap and at what strength, whether XX
removes it, the prediction verdict, and the new script path with its sha256.
