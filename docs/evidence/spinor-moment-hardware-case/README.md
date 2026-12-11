# A gate-model case for the spinor-moment equality spinors

[scripts/spinor_moment_hardware_case.py](../../../scripts/spinor_moment_hardware_case.py) writes [record.json](record.json).
[PREDICTIONS.md](PREDICTIONS.md) holds the predictions committed before the first run and an addendum committed after it,
before the checks it adds were run. The case puts the sharpness spinors of
[spinor-moment-inequality](../spinor-moment-inequality/README.md) (Theorem 3.1 of openai/math family 381) on six qubits.
It states what a measurement of |mu_r|^2 would read, with exact outcome probabilities from a statevector. It draws no
random numbers, and it submits nothing: no provider job, emulator job or upload belongs to it.

## Encoding and circuits

Qubit b holds tensor axis b of the parent script. Qubits 0 to 3 hold the doublets U_0 to U_3, and qubits 4 and 5 hold
D, with a = q4 + 2 q5. Outcome strings in the record list qubit 0 first.

- **r = 4**, the equality spinor (1/2) sum_a f_a (x) f_a (x) e_a:
  - H(0) CX(0,1) and H(2) CX(2,3) make two Phi+ pairs.
  - H Z on qubits 4 and 5 makes |->|->. Its signs (-1)^(q4 + q5) carry the products i i of the Bell phases of
    f_1 (x) f_1 and f_2 (x) f_2.
  - CX(5,1) CX(5,3) CZ(4,0) CZ(4,2) steer each pair to Phi-, Psi+ or Psi-.
  - Six two-qubit gates, all Clifford.
- **r = 3**, with D a three-dimensional subspace of qubits 4 and 5:
  - RY(2 arccos sqrt(2/3)) on qubit 5, then a controlled H onto qubit 4, open on q5 = 0.
  - Z on qubits 4 and 5, then the same steering.
  - Seven two-qubit gates.

The observable is 8|mu_r|^2 = t_01 + t_02 + t_03 + d_0, the normalization the parent record checks (C3).
- Each t_0j term is a squared expectation of sigma_h (x) sigma_k on qubits (0, j).
- Each d_0 term is a squared expectation of sigma_h on qubit 0 times a so(r) generator on qubits 4 and 5, expanded in
  two-qubit Paulis.
- Greedy grouping of these Pauli strings gives 12 qubit-wise commuting settings at each rank. The record lists every
  setting with its exact outcome probabilities.

## Results

Every prediction held except one arm of H5, whose prediction the record keeps as refuted. The run took 9 s on an aarch64
Linux host (Python 3.14.4, NumPy 2.5.4).

| Check | Prediction | Value |
|---|---|---|
| H1 preparation | overlap 1 with `sharp_spinor(r)` | 1 at r = 3 and 4 |
| H2 reading | 0 at r = 4, 1/24 at r = 3, equal to the parent's `moment_squared` | 2.16667119e-34 and 0.0416666667 |
| H3 code space | qubits 0 to 3 at P/4 (r = 4), rank 3 inside the code space (r = 3) | held; P projects onto the four-dimensional common +1 eigenspace of X^(x4) and Z^(x4) |
| H4 depolarizing | F^2 times the ideal | 0.03375 and 0.0266666667 at r = 3, F = 0.9 and 0.8 |
| H5 (+) r = 4 | 0 | held |
| H5 (-) S on qubit 4 | above 1e-3 | **refuted**: 3e-34 |
| H5 (-) rank two | 1/8 | 0.125 |
| H5 (+) D relabeled | 0 | held |
| H6 D phases | 0 at two phase vectors | held |
| H7 witness | 1, 1/2, 1/2, 0 on the four arms; F + (1 - F)/64 under depolarizing | held; 37 settings |

## The phase-blind moment

The moment reads the D register only through |c_a|:
- The t_0j terms act on qubits 0 to 3 alone, so the trace over D removes the D phases.
- Each d_0 term pairs D labels a != b, which carry the overlap <B_a|B_b> = 0 of the second Bell pair.

So a phase on a D amplitude moves the state off the real form V_r and leaves the reading at 0. The S arm and both phase
vectors of H6 read 0. A reading of 0 on a device therefore shows that the D populations and the doublet structure are
right. It cannot show that the prepared state lies in V_r. The stabilizer witness of H7 sees the phases: the r = 4
state has 64 stabilizer strings, and their mean expectation is the fidelity, read from 37 settings. A hardware case
reads both.

## Shots and noise

- **Shots.** The unbiased estimator multiplies the term estimates of two halves of the shots. Its variance follows
  from the exact multinomial covariance of each setting. Separating the ideal r = 3 reading (1/24) from the r = 4
  reading (0) by five standard deviations takes 540 shots per setting. Over 12 + 12 settings that
  is 12960 shots, noise-free.
- **Global depolarizing noise.** Fidelity F scales both readings by F^2, since every measured operator is traceless.
  The r = 4 null stays at 0. The gap shrinks as F^2. Inference: the shot count grows about as 1/F^4.
- **Amplitude damping.** Each qubit damps independently, and the channel is not unital. The r = 4 reading rises only
  to 0.01: 3.75e-9, 0.05: 0.00000234375 (gamma: reading), far below 1/24.

## Substrate and the steps before any submission

The circuits use six qubits. Under the routing of [AGENTS.md](../../../AGENTS.md#qpu-time-and-calibration), a device
run of fewer than 16 qubits goes to Quantum Inspire Tuna-17 or IQM, not IBM.
- The statevector settles every mathematical value here. A device run would measure that device's preparation of this
  entangled code state, so it is a device benchmark.
- A submission needs, in order:
  1. transpilation to the device's native gates and connectivity;
  2. a local noise simulation with its calibration;
  3. a written case with backend, shots, seconds and credits, and the owner's approval.

None of those steps is taken here.
