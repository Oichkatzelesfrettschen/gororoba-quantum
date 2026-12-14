# Prospective ideal-circuit check

The measured contrast prompts a separate circuit question. For the
16 basis blocks, normalize the first diagonal entry to one. Write
U = A†B for diagonal A and off-diagonal B. Predict that all eight
partners give equal computational distributions, orthogonal statevectors
and opposite unit expectations of a two-wire observable. Use the same
observable for both partners. A single unequal probability, nonzero
overlap or wrong expectation refutes the prediction. The exact check
uses unnormalized Gaussian integer amplitudes. The independently built
Qiskit circuit supplies a floating check at absolute tolerance 1e-12.
Replacing the data Pauli by Z should give zero. This concerns an
unmeasured basis. The retained computational samples do not test it.
