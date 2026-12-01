# MATH-304 predictions (written before the first run)

Quantity: the standard error of r per shot at r = 1, ideal and under two-qubit depolarizing noise, for

- W, the fractional-rzz witness: |+>_s |0>_d, rzz(2 arctan r), read <X_s> = (1 - r^2)/(1 + r^2); two qubits, one entangler;
- B, Protocol B of the outside analysis (gororoba-infrastructure handoff/programs/a5-scalar-mutation-identifiability.md,
  section 8): selector, data and flag, C = 2, r = C^2 (p_+ - p_-) with p_eta = (1 + eta r)^2 / (4 C^2); three qubits,
  three CZ-equivalent entanglers, shots split equally between eta = +1 and eta = -1.

P1. Ideal laws: W reads cos(2 arctan r) and B reads (1 + eta r)^2 / 16 to 1e-12 at r in {1/2, 1, 2}.
P2. Ideal per-shot standard error of r at r = 1: W 1.0 (slope -1, variance 1), B sqrt(6) = 2.449 (p_+ = 1/4 on half the
    shots, p_- = 0), so W needs about 6 times fewer shots for the same resolution.
P3. Under depolarizing error on every entangler the ratio grows, since B carries three entanglers and W one.
P4. Mutation (entangler replaced by identity): W reads <X_s> = 1 for every r, so the ideal observable changes and the
    witness passes the mutation test; it measures the programmed angle and no multiplication operator.
