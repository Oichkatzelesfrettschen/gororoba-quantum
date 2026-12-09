# Prediction: energy teleportation against distance on an open transverse-field Ising chain

This file records the inputs, controls, predicted results and refuting outcomes of
`scripts/qet_chain_reference.py` before its first execution. The file stays unedited after the
run; a deviation of the run from this text is reported as the finding, in the README beside it.

Evidence classes: [D] derived by hand in this file's session and checked by hand against the
N = 2 closed forms of `scripts/qet_two_qubit_reference.py`; [R] recalled from the literature and
not opened in this session; [H] hypothesis from power counting in a field theory. The full text of
Hotta (arXiv:0803.0348) was not available in the local cache, so no equation below comes from it;
its arXiv record served only to identify the protocol.

## Inputs

- Model. Open chain of N sites, `H = -h sum_n Z_n + 2k sum_n X_n X_{n+1} + c_N`, with the constant
  c_N placing the ground energy at zero. This is the transverse-field Ising chain with coupling
  J = 2k, critical at g = h/(2k) = 1. N = 2 is the two-qubit minimal model.
- Protocol. Alice measures X_a with outcome mu = +-1. Bob rotates site b by
  `exp(-i phi_mu Y_b / 2)` with the angle that minimizes the post-measurement energy. E_A is the
  mean energy Alice's measurement injects, E_B(a, b) the mean energy Bob's rotation removes, and
  the total energy after the protocol is E_A - E_B.
- Parameters. h = 1. The three phases are g = 2 (gapped paramagnet, k = 0.25), g = 1 (critical,
  k = 0.5) and g = 1/2 (gapped ordered, k = 1). The N = 2 control runs k in
  {0.1, 0.25, 0.5, 1.0, 2.0}. The product-state control runs k = 0.
- Sizes. Dense exact diagonalization at N = 12 (full space) and N = 14 (each parity sector of
  the symmetry prod_n Z_n); the free-fermion computation at N = 12, 14, 64 and, for the critical
  curve only, N = 96. Every ordered pair a != b is compared at N = 12 and 14.
- Pair family for the distance curve at N = 64 (0-indexed sites): a = N/2 - 1 - (d - 1) // 2 and
  b = a + d for d = 1 to 28, so the pairs sit at least 17 sites from either end.
- Fits. Ordinary least squares, unweighted, on ln E_B over the integer distances d of the window
  whose |A_ab| is at least 1e-10 (the Pfaffian cancellation floor, declared before the run).
  Paramagnet: d = 6 to 20, model `ln E_B = c - kappa d - p ln d`. Ordered phase: d = 4 to 12,
  the same model. Critical: d = 4 to 14, model `ln E_B = c - beta ln d`; the same window fits
  ln |<Y_a Y_b>|. N = 96 repeats the critical fit.

## Controls

- N = 2 reproduces `E_A = h^2/r` and `E_B = sqrt(h^2 + 4k^2) - (h^2 + 2k^2)/r`, r = sqrt(h^2 + k^2),
  to 1e-12.
- k = 0 gives a product ground state, E_A = h and E_B = 0 for every pair, to 1e-12.
- A wrong-sign feedback mutant (Bob rotates by +mu phi in place of -mu phi) raises the total
  energy above E_A for every pair with a nonzero optimum.
- A no-communication control (Bob applies one angle whatever mu is) extracts at most zero.
- Passivity: E_A - E_B is at least -1e-12 for every ordered pair.
- Dense exact diagonalization applies the projector, the rotation and H to state vectors and
  optimizes Bob's angle numerically; it shares no formula with the free-fermion side.

## Predicted exact structure [D]

Parity of prod_n Z_n fixes <X_a> = 0 in the ground state, so both outcomes have probability 1/2.
With K_b the terms of H that touch site b and Q_b = (i/2)[Y_b, H], H|g> = 0 gives:

1. `E_A(a) = h <Z_a>`, because X_a H X_a = H + 2h Z_a.
2. For a != b, `E_B(a, b) = sqrt(C_b^2 + A_ab^2) - C_b` with `C_b = -<K_b>_g > 0` and
   `A_ab = <X_a Q_b>_g = h <Y_a Y_b>_g`. The optimal angle is `phi_mu = -mu atan2(A_ab, C_b)`,
   as in the two-qubit script (C = (h^2 + 2k^2)/r, A = hk/r). Bob's energy depends on Alice only
   through the connected correlator <Y_a Y_b>; the one-point value <Y> vanishes.
3. The total energy after the protocol, E_A - E_B, is at least zero.
4. The wrong-sign mutant ends at `E_A + E_B (1 + 2 C_b / s)` with s = sqrt(C_b^2 + A_ab^2).
5. A common angle phi extracts `-(1 - cos phi) C_b`, at most zero, zero at phi = 0.

## Predicted agreement

The free-fermion values of E_A, of the total energy after the protocol, of E_B, of C_b and of A_ab
agree with dense exact diagonalization to 1e-10 at N = 12 and 14 for all three phases and every
ordered pair; the expected size of the largest difference is 1e-12. At N = 64 the identity
A_ab = h <Y_a Y_b> holds to 1e-11.

## Predicted decay of E_B with distance

E_B is quadratic in A_ab once A_ab is small against C_b, so E_B decays at twice the rate of
<Y_a Y_b>.

- Gapped paramagnet, g = 2 [R, H]. <Y_a Y_b> carries a one-particle threshold, with correlation
  length xi = 1/ln g = 1.443 sites and a power prefactor near d^(-3/2) (Pfeuty 1970;
  Barouch and McCoy 1971, as recalled). Prediction: kappa = 2 ln 2 = 1.386, accepted in
  [1.18, 1.59]. The prefactor exponent p is reported without a prediction band (recalled value 3).
- Gapped ordered phase, g = 1/2 [R, H]. The order parameter and Y reach the ground state's
  excitations through two-kink states, so the connected correlator decays at twice the rate of
  the paramagnet at the same |ln g| (recalled: R^(-2) lambda^(2R) for the connected X correlator).
  Prediction: kappa = 4 ln 2 = 2.773, accepted in [2.36, 3.19]. A fitted kappa near 1.386 refutes
  the doubling.
- The ordered phase keeps `<X_a X_b> -> m^2 = (1 - g^2)^(1/4) = 0.9306` [R] for 6 <= d <= 28, within
  0.02, while E_B falls by at least a factor 1e3 between d = 4 and d = 12. The measured operator's
  long-range order does not carry the extractable energy; the connected <Y_a Y_b> does.
- Critical point, g = 1 [H]. Y = (i/2h)[H, X] is a time derivative of the order-parameter field
  of dimension 1/8, so `<Y_a Y_b> ~ d^(-9/4)` and `E_B ~ d^(-9/2)`. Prediction: beta = 9/2,
  accepted in [4.0, 5.0]; the |<Y_a Y_b>| fit gives 9/4, accepted in [2.0, 2.5]. The N = 96 exponent
  differs from the N = 64 exponent by at most 0.2. An exponent of 4 would indicate a connected
  <Z Z> dependence (decay d^(-2) for the correlator) in place of <Y Y>.

## Counts against this prediction

- Any difference above 1e-10 between the free-fermion and dense values at N = 12 or 14
  (a defect of the derivation, the Majorana map, the Pfaffian or the covariance).
- Any N = 2 or k = 0 control outside 1e-12; any pair whose wrong-sign mutant lowers the energy;
  any pair with E_A - E_B below -1e-12; a no-communication extraction above 1e-12.
- A_ab differing from h <Y_a Y_b> by more than 1e-11 at N = 64.
- A paramagnet kappa outside [1.18, 1.59]; an ordered-phase kappa outside [2.36, 3.19]; an
  ordered-phase E_B that stops falling (a plateau) with d; a critical beta outside [4.0, 5.0].
- An N = 96 critical exponent more than 0.2 from the N = 64 value (boundary contamination of
  the window).
