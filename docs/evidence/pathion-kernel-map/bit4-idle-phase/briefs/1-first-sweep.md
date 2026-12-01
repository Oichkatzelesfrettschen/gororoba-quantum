# Brief: QPU-80 zero-QPU noise sweep of the A5-242 bit-4 gap (one worker, sonnet)

## Outcome
Decide, in simulation only, which noise mechanism on the bit-4 wire of the A5-242 kernel-map circuits reproduces the measured
bit-4 character gap G16 = lambda_16 - lambda_0 and which of them XX dynamical decoupling removes. Done means: a table of G16 for
operands e1+e26 and e1+e18, for each mechanism and strength, without and with XX decoupling, plus the strength at which each
mechanism reproduces the measured DD-free gap of e1+e26, and whether that same strength gives e1+e18 the opposite sign.

Measured targets (do not re-derive; cite): DD-free G16 of e1+e26 reads -0.126 (ibm_fez), -0.125 and -0.165 (ibm_kingston),
-0.020 (ibm_marrakesh); under XX decoupling on kingston it reads +0.004 (gororoba-quantum PR 1114,
docs/archive/reviews/a5-242-redesign/g16_dd_reading.json on branch a5-242-redesign-review). The original fez kernel map read
G16 -0.155 for e1+e26 (nullity 4) and +0.103 for e1+e18 (nullity 12) (ledger docs/evidence/a5-exceptional-fibers/ledger.tsv row A5-242).

Mechanisms (each on the physical qubit that carries data bit 4 after routing; strengths are a sweep, not device claims):
A. static ZZ between the bit-4 qubit and each coupled neighbor, applied over every idle window as rzz(2*pi*xi*t), xi in {0, 20, 50, 100} kHz;
B. quasi-static Z detuning on the bit-4 qubit: a fixed rz(2*pi*delta*t) per idle window, averaged over delta ~ N(0, sigma) with
   Gauss-Hermite quadrature (no random draws), sigma in {0, 20, 50, 100} kHz;
C. Markovian dephasing on the bit-4 qubit over each idle window, phase damping with T_phi in {inf, 200, 100, 50} us.
For each mechanism: baseline, and XX decoupling inserted in the bit-4 qubit's idle windows (qiskit PadDynamicalDecoupling with [X, X]).
Prediction (written by the parent before the run): A and B are removed by XX decoupling and C is not; only A can give
operand-dependent signs, so A alone can reproduce the fez pattern (-0.155 and +0.103). Report whether each part holds.

## Constraints (owner rules, verbatim where quoted)
- Compute runs on ALIENWARE (`ssh laptop-wsl`), never on the build host: "No jobs on the build host".
- Read-only on every repository: change no tracked file, never commit, push or stash; write only under ~/scratch/qpu80-sweep/ on ALIENWARE.
- No provider job, no network read of any provider API, no new random seed (quadrature only; transpile with the retained
  identifier seed 64202, which the merged design names).
- Python starts with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096; interpreter ~/venvs/gq-max/bin/python on ALIENWARE (qiskit 2.6.2, qiskit-aer 0.18.2).
- Spawn no subagents.

## What to read first (in ~/Projects/gororoba-workspace/gororoba-quantum on ALIENWARE; `git fetch origin` then read origin/main)
- gororoba_quantum/pathion_kernel_map.py: pathion_kernel_map_group() (members kmap_e1pe26_plus/_minus, kmap_e1pe18_plus/_minus,
  their logical circuits and ideal laws) and output_contrast().
- docs/evidence/pathion-kernel-map/nhat-bias/nhat_spectral.py lines 1-110: the G16 estimator (Walsh coefficients of the observed
  contrast divided by those of the ideal sign vector; G16 = lambda_16 - lambda_0). The PR 1114 script g16_dd_reading.py
  (git show origin/a5-242-redesign-review:docs/archive/reviews/a5-242-redesign/g16_dd_reading.py) is a compact implementation.
- Gate durations: docs/evidence/heron_platform/targets.json (ibm_kingston entry) or docs/notes/ibm_quantum/machine-capabilities.md;
  name the values you use. Coupling: a 6-qubit connected fragment of the kingston coupling map from that file.

## Method
Transpile each member once (basis cz, rz, sx, x; the fragment's coupling; seed 64202; optimization_level 1), schedule ALAP with
the named durations, find the bit-4 qubit's idle windows, insert the mechanism as gates per window, and compute exact
probabilities with AerSimulator(method="density_matrix") (no shots). Use the identical scheduled circuit for baseline and DD
arms of a mechanism. A no-noise run must give G16 = 0 within 1e-9 for both operands; report it as the control.

## Exits
- Done: the table and the reproduction strengths.
- A blocker (no durations, fragment, or estimator mismatch): stop and report it with the partial result.
- Budget: at most three distinct approaches; then a stop report.

## Report (your final message, under 400 words)
First line: STATUS: done | blocked. Then the control result, the table (operand x mechanism x strength x {baseline, DD}), the
strengths that reproduce -0.13 to -0.165 for e1+e26 per mechanism and the e1+e18 sign there, which prediction parts held, the
durations and fragment used, and the script path on ALIENWARE with its sha256.
