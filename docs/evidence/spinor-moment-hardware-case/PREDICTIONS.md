# Predictions: a gate-model case for the spinor-moment equality spinors

Written before the first run of `scripts/spinor_moment_hardware_case.py`. The case prepares the sharpness spinors of
[spinor-moment-inequality](../spinor-moment-inequality/README.md) on six qubits and states what a measurement of
|mu_r|^2 would read. It computes exact outcome probabilities from a statevector, so it draws no random numbers and
needs no seed. No provider job, emulator job or upload belongs to it.

## Encoding

- Qubit b holds tensor axis b of `spinor_moment_inequality.py`: qubits 0 to 3 hold U_0 to U_3, and qubits 4 and 5 hold
  D with a = q4 + 2 q5 (little-endian, as in Qiskit outcome strings). At r = 3 the state a = 3 is left empty.
- r = 4 circuit: H(0) CX(0,1) and H(2) CX(2,3) make two Phi+ pairs; H Z on qubits 4 and 5 make |->|->, whose signs
  (-1)^(q4 + q5) are the product of the Bell phases i i of f_1 (x) f_1 and f_2 (x) f_2; CX(5,1) CX(5,3) and CZ(4,0)
  CZ(4,2) steer the pairs to Phi-, Psi+ and Psi-. Six two-qubit gates, all Clifford.
- r = 3 circuit: RY(2 arccos sqrt(2/3)) on qubit 5, a controlled H onto qubit 4 open on q5 = 0, Z on qubits 4 and 5,
  then the same four steering gates.
- Observable: 8|mu_r|^2 = t_01 + t_02 + t_03 + d_0 (check C3 of the parent record), each term a sum of squared
  expectations of sigma_h (x) sigma_k on qubits (0, j), or of sigma_h on qubit 0 times a so(r) generator on qubits 4
  and 5 expanded in two-qubit Paulis. The Pauli strings are grouped into qubit-wise commuting settings.

## Predictions

- **H1.** Each circuit prepares `sharp_spinor(r)` of the parent script: overlap modulus 1 within 1e-12.
- **H2.** |mu_r|^2 rebuilt from the predicted outcome probabilities of the settings equals `moment_squared` of the
  parent script within 1e-12, and reads 0 at r = 4 (below 1e-20) and 1/24 at r = 3 (within 1e-12).
- **H3.** Qubits 0 to 3 alone are maximally mixed on the code space: their reduced state at r = 4 equals P/4 within
  1e-12, with P the projector onto the common +1 eigenspace of X^(x4) and Z^(x4), and at r = 3 it has rank 3 inside
  that space.
- **H4.** Under global depolarizing noise rho -> F rho + (1 - F) I/64, every measured operator is traceless, so the
  reading scales as F^2: 0 at r = 4 for every F, and F^2/24 at r = 3, within 1e-12 at F = 0.9 and 0.8.
- **H5, arms + - - +.**
  - (+) r = 4 as above: 0.
  - (-) S in place of Z on qubit 4: component a = 1 gains a phase i, which leaves V_4; reading above 1e-3.
  - (-) the r = 4 circuit with the steering removed from qubit 5 and the D register in |0> on qubit 5, so only f_0 and
    f_1 enter: a rank-two spinor, reading 1/8 within 1e-12 (the r = 2 minimum).
  - (+) the r = 4 circuit followed by X on qubit 4, a relabeling a -> a XOR 1 of D: 0.

## Exploratory outputs, no prediction

- The number of qubit-wise commuting settings, and the outcome probabilities of each, at r = 4 and r = 3.
- The shots per setting at which the split-half product estimator of 8|mu_r|^2 separates r = 3 from 0 by five
  standard deviations, from the exact covariance of the outcome frequencies.
- The r = 4 reading under independent amplitude damping of each qubit at gamma = 0.01 and 0.05, which is not unital.

## Falsifiers

H1 or H2 failing means the circuit or the Pauli expansion is wrong. H3 failing contradicts the code-space reading of
the source's page 9. H4 failing means a measured operator has a trace. An arm off its prediction means the observable
does not separate the equality spinors from their mutants.

## Addendum after the first run (2026-12-11T03:15Z), before any run of its checks

The first run held H1 to H4 and three arms. The arm with S in place of Z on qubit 4 read 3e-34, not above 1e-3, so H5
fails on that arm as written above. Mechanism, read from the operators: the t_0j terms act on qubits 0 to 3 alone, so
the trace over D removes the D phases; each d_0 term pairs D labels a != b, which carry the overlap of the second Bell
pair, <B_a|B_b> = 0. So |mu_r|^2 depends on the D register only through |c_a|, and a reading of 0 cannot tell the
equality spinor from a phase variant that leaves V_r. The checks below are new and are run once, as written here.

- **H6.** The r = 4 spinor with D amplitudes c_a e^(i phi_a), at phi = (0, 0.3, 1.1, 2.0) and (0, pi/2, pi, 3 pi/2),
  reads 0 (below 1e-20).
- **H7.** The r = 4 state is a stabilizer state, with 64 signed Pauli strings g of expectation 1. The witness
  W = (1/64) sum_g <g> is its fidelity, read from qubit-wise commuting settings. Predicted: 1 at the r = 4 arm, 1/2 at
  the S arm (overlap (1 - i)/2), 1/2 at the rank-two arm (overlap 1/sqrt 2), 0 at the relabeled arm, and
  F + (1 - F)/64 under global depolarizing noise at F = 0.9 and 0.8, each within 1e-12.
- Exploratory: the number of settings the witness needs.

## Correction after review (2026-12-11T03:30Z)

The addendum's mechanism holds on the Bell-steered family sum_a c_a f_a (x) f_a (x) e_a only, where the second Bell
pair makes <f_a|f_b> = 0 for a != b. Off that family the moment is phase-sensitive, and a reading of 0 identifies no state
(the product state I_0/2 (x) |00000><00000| reads 0). The record also gained, after review, the exploratory shots per
setting under depolarizing noise at six fidelities; no prediction covers them.
