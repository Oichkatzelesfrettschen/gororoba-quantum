# Continuation of the Cataldo stiffness pair, odd branch, and the compact quantum-inequality window

- `continuation.json` is the record that `scripts/cataldo_stability_continuation.py --out FILE` writes after
  `validate()` passes. It holds the even-mode pair of the stiffness law tracked from C = 10 down to C = 3.28125,
  short of the neutral root near C = 3.277 (each accepted step with its root, Newton distance, residual, predictor error,
  eigenfunction overlap, winding count and outer radius, and every rejected step with its reason); the anchor
  variants and assembly checks at C = 10, 6, 4, 3.3 and the last step; root counts about the last accepted steps with
  displaced control rectangles; the `threshold` block (the neutral root of W(s^2 = 0; C) = 0 at two outer radii, the line of
  Re(s^2) carried to the real growing root at C = 3.2, the log slopes, and the outer tail, numeric with its
  isotropic calibration and in closed form), whose key names (`threshold`, `real_mode_link`) come from the script
  and do not establish that the tracked pair becomes the real growing mode; the Lagrange identity and the finite-part norms with
  their real-mode controls; and the odd-branch search at C = 10 with its controls.
- `qi_compact.json` is the record that `scripts/cataldo_qi_compact.py --out FILE` writes after `validate()`
  passes: the bump window matched to the Lorentzian flat bound, its window average of the free-fall density, the
  first-order Ricci term of Kontou and Olum along the geodesic, the derivative-term and ambiguity estimates, the
  Gaussian calibration against their eq. (130), the normal-neighborhood scale, and the static zero-mode gate.

The reconciliation note (`docs/notes/topics/casimir-wormhole-zpe-reconciliation.md`, section 4 and findings 3 and 7
of the radial-stability section) reads both.
