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
