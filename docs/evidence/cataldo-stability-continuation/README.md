# Continuation of the Cataldo stiffness pair, odd branch, and the compact quantum-inequality window

- [Full-tail Wigner exponent](wigner-exponent.md) derives the physical logarithm.
- [Impedance and finite counts](impedance.md) tracks the successor bounds and their acceptance tests.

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
- `threshold-expansion.md` holds the threshold expansion of the matching function near the neutral root: its
  predictions, committed first, three checks on values read from `continuation.json`, the measured outer tail and
  a conditional asymptotic argument that one root branch passes through s^2 = 0, with its four hypotheses.
- `threshold-hypotheses.md` holds the predictions, committed first, and the results of the checks of hypotheses H1, H2
  and H4 at the neutral root, which `scripts/cataldo_threshold_hypotheses.py` evaluates into
  `threshold-hypotheses.json`.
- `outer-tail-coulomb.md` writes the outer equation in the areal variable rho = r - 1. There the energy term is
  exactly Coulomb, kappa^2 (1 + (4/3) / rho), so the order-kappa factor of the threshold expansion is the first term of
  a closed-form Whittaker ratio, and the H3 remainder reduces to a potential independent of kappa and of order rho^-3
  (the energy term symbolic, the potential coefficients from 90-digit fits; exploratory).
- `kappa2-log-extraction.md` decides the kappa^2 ln kappa coefficient of ln(B/A) numerically, with predictions
  committed first: the red-team formula holds in all three terms at two values of mu, and the near-zone count is
  refuted in its b3^2 term. With gamma = +0.514 the Wigner shape check closes to 0.3 percent (post-hoc). The
  script `kappa2_log_extraction.py` writes `kappa2-log-extraction.json`; `--self-test` runs the Whittaker control.
- `qi_compact.json` is the record that `scripts/cataldo_qi_compact.py --out FILE` writes after `validate()`
  passes: the bump window matched to the Lorentzian flat bound, its window average of the free-fall density, the
  first-order Ricci term of Kontou and Olum along the geodesic, the derivative-term and ambiguity estimates, the
  Gaussian calibration against their eq. (130), the normal-neighborhood scale, and the static zero-mode gate.

The reconciliation note (`docs/notes/topics/casimir-wormhole-zpe-reconciliation.md`, section 4 and findings 3 and 7
of the radial-stability section) reads both.

- `even-root-count.md` holds the predictions, committed first, and the results of an argument-principle count of even
  modes in Re(s) >= 7e-4 at 14 sampled C ([even_root_count.py](even_root_count.py), record `even-root-count.json`).
- [Finite-part comparison](finite-part-comparison.md) constructs the operator domain and counts distinct
  decaying even modes on the open right half-plane for C in [16/5, 10], conditional on the recorded threshold enclosure.
- `finite-part-form-index.md` proves that the finite-part form has at most one negative square on regular even modes, so
  each C carries at most one non-real even pair, and records the stop report for the implicit-function neighborhood at
  C*. `outer-tail-remainder-bound.md` is the stop report for the outer-tail remainder beyond the kappa^2 ln kappa
  term. `odd-throat-gauge.md` shows that X'(0) of an odd mode is gauge at the throat. Both rest on the exact record
  `throat-structure.json` ([throat_structure.py](throat_structure.py)). [odd-gauge-check.md](odd-gauge-check.md) checks
  that gauge map in a general gauge, predictions first, and states its Lagrangian scope.
  [outer-potential-exact.md](outer-potential-exact.md) replaces the fitted outer potential with its exact rational form,
  proves the majorant abs(delta V) <= 14.3586 / rho^3 on rho >= 5 in ball arithmetic, and bounds the error of the
  Liouville-Green decaying data on the boundary of the count rectangle (predictions first;
  [outer_potential_exact.py](outer_potential_exact.py), [outer_tail_olver.py](outer_tail_olver.py)).
  [whittaker-tail-comparison.md](whittaker-tail-comparison.md) designs a Whittaker comparison function for the outer tail
  near the turning point, with an exploratory first-order run ([whittaker_tail_explore.py](whittaker_tail_explore.py),
  records `whittaker-tail-explore.json` and `whittaker-tail-explore-nodes12.json`), a prediction for the enclosure
  and the list of obstructions. [robin-start-term.md](robin-start-term.md) encloses, for the exact equation, the mismatch between
  the Robin start and the decaying Liouville-Green data on the count-rectangle boundary, predictions first
  ([robin_start_term.py](robin_start_term.py), records `robin-start-term.json` and `robin-start-term-400.json`).
  [outer-tail-riccati.md](outer-tail-riccati.md) encloses u' / u of the exact decaying solution by a Taylor-model Riccati
  integration inward from the Liouville-Green anchor at rho = 9995, on the left edge of the count rectangle and at the
  tracked rows, predictions first ([outer_tail_riccati.py](outer_tail_riccati.py)). Every left-edge box completes,
  with relative error below 1e-4 at both outer radii; it supersedes the Whittaker certificate route. An exploratory
  sample of the Whittaker Volterra kernel ([whittaker_kernel_explore.py](whittaker_kernel_explore.py), record
  `whittaker-kernel-explore.json`) supports a bound on the outer data uniform in kappa, stated there as a conjecture.
  [even_count_probe.py](even_count_probe.py) (record `even-count-probe.json`) carries the enclosure inward to rho = 1
  at the argmax left-edge box and at the upper left corner of the count rectangle, for the stop report of the
  error-bounded even-mode count.
  [threshold-wronskian.md](threshold-wronskian.md) encloses the zero-energy Wronskian of the even problem from the
  throat to infinity in ball arithmetic and brackets C* = 3.27702239954364 +- 4.4e-13, the only real zero on [16/5, 10]
  and a simple one, predictions first ([threshold_wronskian.py](threshold_wronskian.py)).
  [even-count-stop-report.md](even-count-stop-report.md) is the stop report of the error-bounded even-mode count: the
  settled pieces, the open obstructions (C slices around the crossings, compute) and one a probe refutes (the outer
  leg at the upper left corner), the cost estimates and the timed arc pilot.
  [kappa-uniform-stop-report.md](kappa-uniform-stop-report.md) is the stop report of the outer data uniform in kappa,
  which item 2's remainder bound and the far side of C* both need: the settled pieces, the open kernel certificate and
  its cost, and a finer kernel sample near the imaginary axis ([whittaker_kernel_refine.py](whittaker_kernel_refine.py))
  with its predictions committed first (record `whittaker-kernel-refine.json`; the finer-sample predictions K1 to K3
  pass, largest ratio 1.24689), and a check of the small-kappa limit ([whittaker_kernel_limit.py](whittaker_kernel_limit.py),
  record `whittaker-kernel-limit.json`; supremum 1.24709 at C = 10), and a sample of the derivative-kernel bound c_1
  that alone carries the contraction ([whittaker_derivative_bound.py](whittaker_derivative_bound.py), record
  `whittaker-derivative-bound.json`; predictions D1 to D3 pass, largest 1.01710).
  [The uniform amplitude bound](whittaker-amplitude.md) derives a sector bound for the comparison solution
  by changing the radial coordinate. At radius 15 it gives c_1 at most sqrt(49/45). The [inward transfer](outer-connection-limits.md) bounds both components.

## Counting roots past the last accepted step

The last accepted step (C = 105/32) has s^2 = -1.1181733e-3 + 6.27e-10 i, so the principal s = 9.38e-9 + 0.03344 i;
the two rejected steps at C = 82/25 (overlap, and once winding) have s^2 = -7.875e-4 + 2.6e-10 i and s = 4.7e-9 +
0.02806 i. Every point sits within 1e-8 of Re(s) = 0, the boundary where the decaying outer condition stops decaying.
The tracked quantity near the threshold is therefore the distance to that boundary, not the small Im(s^2).

- The outer root takes the principal square root of gamma^2 + 4 (alpha s^2 - beta) at the last node
  (`scripts/cataldo_wormhole_stability.py`, `_starts`), so its cut in s^2 is the ray s^2 < (beta - gamma^2 / 4) / alpha,
  which the continuation script treats as the negative real axis. A convex contour, such as the rectangles the script
  uses, that encloses the root and its conjugate contains the segment between them, and that segment meets the ray
  exactly when the endpoint lies to the right of Re(s^2) of the root. Computed from `_Shooting.at_nodes` at the last
  node (alpha = 0.3334 > 0): the endpoint is -2.38e-6 at l_out = 2000 and -2.40e-4 at l_out = 200 for both C = 105/32
  and C = 82/25, right of Re(s^2) = -1.118e-3 and -7.875e-4, so the segment meets the cut at both steps and both
  radii. A contour enclosing the pair therefore counts nothing until one analytic sheet is chosen and validated on
  its interior. The endpoint values are a session computation on the compute workstation at gororoba-quantum
  origin/main, not a retained record.
- A count that survives works in s on a compact region of Re(s) > 0, starting from the accepted seed and the two rejected
  points. It integrates the unnormalized matching determinant, or one divided by a proven nonvanishing analytic factor
  (the log derivative of an absolute-value normalization is not holomorphic). The integration error and the outer-tail
  truncation are bounded uniformly on the contour, below the minimum modulus there.
- If the region must touch Re(s) = 0, the count stops and a threshold or asymptotic analysis takes over. A finite-box
  Dirichlet count is a separate control, not a validation of the outgoing condition.
- On one analytic, conjugation-symmetric domain that contains both roots, the centered contour moments m_1, m_2 give the
  pair discriminant 2 m_2 - m_1^2, which separates a conjugate pair, a repeated root and two real roots without
  eigenfunction overlap. Neither premise holds automatically at the continuum edge.

The values above are read from `continuation.json`; no new integration ran. The Rouché disk statement of the DeepMind
Formal Papers library (`PaperLib/Analysis/Complex/RoucheDisk.lean`, formal-papers commit 91adefe) and the
error-controlled contour of Barker et al. (PMC5869606, sections f and g) are cited methods: the Lean file was located, not read or built, and the contour method was not run.

The tangential-response profile sweep that tests finding 5 lives in
[../cataldo-tangential-response/README.md](../cataldo-tangential-response/README.md).

## Replay status

The [review record](../../archive/reviews/cataldo-enclosure-replays/README.md) gives the calibration, runner commands and numerical boundaries.

[Inward transfer and connection limits](outer-connection-limits.md) gives a global tail majorant,
a two-component enclosure and a fixed-radius obstruction to a uniform relative error.

The runner-image gates rebuild the Wronskian, Riccati enclosure and tangential sweep. Each
compares every byte of its versioned successor. The plan keeps the original
records at their published digests. The registry cites both generations.

- [threshold-wronskian.json](threshold-wronskian.json) and
  [threshold-wronskian-replay.json](threshold-wronskian-replay.json) agree numerically.
  The original names Python 3.14.4 and the runner names 3.14.7.
- [outer-tail-riccati.json](outer-tail-riccati.json) retains the original convolution path.
  The [runner replay](outer-tail-riccati-replay.json) retains the image arithmetic.
  The historical comparison checks the same subdivision, endpoints, step counts and
  tracked inputs. It tests disk intersection by exact rational arithmetic on the binary64
  centers and radii. It also requires identical centers, polynomial radii, midpoints and
  absolute lower bounds. The relative error ceiling applies to the polynomial approximation.
- The [tangential sweep](../cataldo-tangential-response/README.md) has a separate
  [runner record](../cataldo-tangential-response/tangential-sweep-replay.json).
  Historical agreement covers the profiles, verdicts and growth floor. The full
  byte comparison uses the runner record.

The following JSON files are exploratory for replay purposes. Their derivations
and original measurements retain their stated scope. An input used by an
enclosure gate does not thereby acquire a replay of its own producer.

- `continuation.json` is exploratory.
- `even-count-probe.json` is exploratory.
- `even-root-count.json` is exploratory.
- `kappa2-log-extraction.json` is exploratory.
- `odd-gauge-check.json` is exploratory.
- `outer-potential-exact.json` is exploratory.
- `outer-tail-olver.json` is exploratory.
- `qi_compact.json` is exploratory.
- `robin-start-term.json` is exploratory.
- `robin-start-term-400.json` is exploratory.
- `throat-structure.json` is exploratory.
- `whittaker-derivative-bound.json` is exploratory.
- `whittaker-kernel-explore.json` is exploratory.
- `whittaker-kernel-limit.json` is exploratory.
- `whittaker-kernel-refine.json` is exploratory.
- `whittaker-tail-explore.json` is exploratory.
- `whittaker-tail-explore-nodes12.json` is exploratory.

## Validated continuation windings

Use `retained()` in `scripts/cataldo_continuation_windings.py` for the
combined record. It verifies the two input digests and replaces only
the original bracket at C = 105/32 with [the refined bracket](refined-bracket.json).
The original bracket exceeds one radian at both resolutions. The pinned
producer and its historical JSON retain those measurements.

Run `python3 scripts/cataldo_continuation_windings.py` to regenerate the
replacement on standard output. The coarse grid adds points by halving
the two bottom intervals beside the root projection until the spacing
there reaches a quarter of the vertical clearance or less. The fine grid
bisects every resulting interval. Both sampled windings equal one, with
maximum steps of 0.524394 and 0.466052 radians. These checks cannot
exclude a complete turn between adjacent samples.
