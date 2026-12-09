# Outer-tail remainder beyond first order (H3): stop report

Status: stop report for item 2 of the successor row. The kappa^2 ln kappa coefficient is decided
([kappa2-log-extraction.md](kappa2-log-extraction.md): gamma = +0.514 at C*, the red-team formula); the bound on the
rest of epsilon(kappa) in B/A = [Whittaker ratio] (1 + epsilon(kappa)) for |kappa| up to 0.745, which
[outer-tail-coulomb.md](outer-tail-coulomb.md) ("Next check") names, is not delivered.

Attempt: the planned route bounds epsilon by the first-order integral of delta V against the Whittaker decaying solution
plus a Volterra bound on the rest from a majorant |delta V| <= M / rho^3 on rho >= rho0.

Obstructions:
- The majorant needs delta V as an expression with a proven tail. The coefficients of V_r beyond the Coulomb part are
  90-digit evaluations fitted at nine radii, and the full symbolic series of V_r did not finish in 15 minutes
  (outer-tail-coulomb.md, evidence class). M is therefore a fitted number, and a Volterra bound built on it is a
  measured value, not an enclosure.
- The tracked rows carry complex s^2, so kappa is complex. The extraction method of the kappa^2-log record rests on
  k = i q with q real, where the outgoing solution and its conjugate solve one equation and Im(B/A) = -q / (2 mu |A|^2);
  at complex kappa that identity fails, and epsilon at the tracked rows needs the two-point amplitude itself.
- The threshold neighborhood ([finite-part-form-index.md](finite-part-form-index.md), item 5) needs this bound for its
  size; the kappa^2 ln kappa term enters the matching bracket at order kappa^(2 mu + 2) ln kappa and leaves the bracket
  C^2 there.

Next discriminating step: derive V_r symbolically in the areal variable with a truncated series and an explicit
remainder (or evaluate it in Arb on a cover of rho >= rho0), then run the first-order quadrature at complex kappa on
the tracked rows, predictions first.
