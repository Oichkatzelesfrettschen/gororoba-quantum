# Whittaker amplitude review

The T3 review covers the analytic proof and its index entry at
`ee32fa91f0e2267a971933a79057e3992ebd1116`. The [brief](brief.md) identifies
the comparison equation, the stop report and the independent residual majorant.
The proof file has SHA-256
`025706a5041d4cb5644a14882f199f24e29e421468294b817a94595eb54b9b5c`
at the reviewed commit. The static reviews concern that version.
The checks below distinguish exact identities from finite sample comparisons.

## Acting review

The review covers ee32fa91f. The comparison equation fixes B and the sign of the Coulomb term.
Differentiating the primitive recovers the transformed potential. Reversing its sign fails.
The curved boundary satisfies Re(w cubed) at least one. The two cubic branch points
each contribute residue -2/3 to the cube. Omitting these poles would change its signed
mass from -1/6 to -3/2. The subtracted residues and the boundary signs give the lower
density bound 353/144 for half the primitive with its constant removed.

The sine transform acts on each exponential with the positive multiplier
1/(s squared + 4 k squared). Its kernel alone changes sign. Integrability of the
source permits the exchange for each iterate. Convergence on compact intervals follows
from the factorial bound, independently of complete monotonicity of the limit.
The half-annulus argument works at fixed radii, so the inner arc needs uniformity in
angle alone. Sharpness uses unbounded frequency first and then unbounded outer radius.

Two clarifications improve reproducibility. State the asymptotic matching of the Jost
and Whittaker solutions on the imaginary rays by continuity from the interior.
Identify the iterated Volterra estimate that supplies the exponential remainder bound.
Neither the sample nor the majorant proves the inward leg.

CPython 3.14.10 with SymPy 1.14.0 verifies the primitive, the hyperbolic identity and
the series coefficients through degree 22. Exact rational arithmetic gives the density
floor. All 160 retained maxima satisfy the pairwise inequality with absolute tolerance
1e-14. Twenty exceed unity. The sample comparison reads existing output only.

## Independent findings

Muse Ember 1.1 Free finds three gaps in the exposition and four points of precision.
All seven lead to changes in
[the amplitude argument](../../../evidence/cataldo-stability-continuation/whittaker-amplitude.md).

| Finding | Source check and disposition |
|---|---|
| F1. Contour estimates | The inverse has bounded imaginary part. Factoring the leading exponential gives a uniform logarithmic remainder. The paired kernel decays quadratically, and the indentations cost at most a constant times the radius to the two-thirds power. The proof adds these estimates. |
| F2. Product iteration | The tail acts independently. Its convergence controls the compact forcing through both the integrated source and the primitive of the tail. The revision sums the restricted powers and separates all limiting phases. |
| F3. Outgoing normalization | A bounded coordinate remainder alone gives no limiting multiplier. The exact shift tends to one half plus log two. The revision derives the multiplier from the positive real Tricomi integral and bounds the large semicircle. |
| F4. Inverse branch | The stated strip already selects the inverse. The revision makes the principal range and endpoint continuity explicit. |
| F5. Tricomi limit | The revision bounds the complex phase and the absolute integrand for small parameter and fixes the branch. |
| F6. Measures | The bounded densities justify differentiation. Decay excludes an atom at zero for the iterates whose primitives divide by the rate. |
| F7. Supremum | The bound concerns the squared ratio. The normalized kernel passes to zero by domination. The resulting ordered integrals give the exponential estimate. |

The allowance gate declines the GLM 5.4 request before inference.
The initial Neon high and Grok high attempts time out without a report.
The shorter delivery supplies the same proof and the relevant source excerpts inline.
Grok high times out again. Neon high returns five findings. The proof revision
at `663769914` addresses the following points and the Muse findings above.

| Finding | Source check and disposition |
|---|---|
| N1. Derivative at infinity | Differentiation bounds the derivative of the Jost multiplier by the potential tail times a bounded multiplier. The revision supplies the resulting Wronskian and the integrated eigenvalue identity. |
| N2. Constant scale | The coordinate limit in F3 gives the reciprocal of the proposed Jost multiplier. The revision uses the transformed Whittaker solution divided by the Jost solution, so the formulas agree. |
| N3. Boundary control | Properness follows from exponential growth in the strip. Oddness eliminates the inverse square term in the local cubic expansion. The revision pairs boundary values after subtracting poles. |
| N4. Convergence and the zero atom | The claim that summation requires differences is false. The forcing terms are uniformly bounded and the norms of the powers are summable by the factorial estimate. Dominated convergence applies directly to the displayed reversed sum. The zero-atom issue survives and shares the repair of F6. |
| N5. Conditional estimate | The kernel limit follows from domination as in F7. The correction bound remains conditional on the published residual estimate. |

The suggested coefficient extension has density floor
$B/2-61/144$, positive for $B>61/72$. The stated theorem keeps the physical
coefficient range. The checks establish neither an inward error estimate nor a root count.
The independent readers examined the original commit. The revision receives local
source and arithmetic checks only.
