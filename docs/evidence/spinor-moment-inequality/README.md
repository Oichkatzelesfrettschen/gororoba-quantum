# The sharp spinor-moment inequality of openai/math family 381

[scripts/spinor_moment_inequality.py](../../../scripts/spinor_moment_inequality.py) writes [record.json](record.json).
[PREDICTIONS.md](PREDICTIONS.md) records the construction, the predictions and the controls, committed before the
first run. The source is Theorem 3.1 of "Polynomial monopole degrees and infinitely many exotic four-spheres"
(openai/math commit 231fff3d, unrefereed). That manuscript and its companion on the exact Yamabe invariant use the
bound |mu(psi)|^2 >= |psi|^4/24 to force the negative part of scalar curvature on their exotic four-spheres above
8 sqrt 2 pi in L^2. [The paper note](../../notes/papers/openai-2026-exotic-four-spheres.md) transcribes the statements.

## What the theorem says

V_r is the real spinor space of four quaternionic doublets and one real r-dimensional factor. The moment mu_r is
quadratic in psi, so |mu_r|^2 is a quartic form on the unit sphere of V_r, and the theorem gives its minimum:
(1/8) max(4/r - 1, 0). The proof rewrites 8|mu_r|^2 as 4p - 1 plus a sum of squares, where p is the purity of the
reduced density operator on the real factor. Since p >= 1/r, the bound follows. Equality needs p = 1/r and every
square zero.

## Results

All seven predictions held on x86-64 Linux, Python 3.14 and NumPy 2.5.4, in 20 s.

- **Dimension (exact).** Theta squares to the identity, and V_r has real dimension 16r for r = 1 to 6.
- **Purity identity (exact integer arithmetic).** At 32 points psi = v + Theta v per rank, with v drawn from Gaussian
  integers with parts in {-3, ..., 3}, both sides of the identity agree as integers. If the identity were false, the
  difference would be a nonzero quartic polynomial in v. Each point would then pass with probability at most 4/7
  (Schwartz-Zippel), so 32 passes bound a false pass by (4/7)^32, about 1.6e-8 per rank. The identity fails at all 32
  control points outside V_r for every rank. The real structure is therefore what makes it hold, not the code.
- **Normalization.** 8|mu_r|^2 computed from the pairing <mu_r(psi), u (x) xi> = (1/4) Re <c(u) xi psi, psi> equals
  the sum of squared expectations of equation (3.2) to 4e-16.
- **Minimum (sampled local search).**

| r | real dimension | predicted minimum | lowest value found | starts at the prediction | starts below |
|---|---|---|---|---|---|
| 1 | 16 | 3/8 | 0.3750000000 | 64 of 64 | 0 |
| 2 | 32 | 1/8 | 0.1250000000 | 64 of 64 | 0 |
| 3 | 48 | 1/24 | 0.04166666670 | 64 of 64 | 0 |
| 4 | 64 | 0 | 9.1e-31 | 64 of 64 | 0 |
| 5 | 80 | 0 | 4.4e-32 | 64 of 64 | 0 |
| 6 | 96 | 0 | 1.1e-32 | 64 of 64 | 0 |

- **Equality case at r = 3.** Every minimizer has reduced density operator within 1.8e-8 of I_6/6 on each of the four
  doublet-times-D factors, as the theorem's equality clause states.

## Scope

The check covers the finite-dimensional inequality, its proof identity and its equality case, under the conventions
stated in the manuscript's Section 3: J, the self-dual Clifford matrices sqrt 2 i sigma_h and the orthonormal gauge
generators. It does not touch the analytic steps that use the bound: the monopole compactness and orientation
arguments, the degree computation and the Yamabe estimate. The lower bound is the identity together with the
nonnegativity of p - 1/r. The sampled minimum shows the bound is attained, as the manuscript's construction states.
It is not a certificate of the minimum.
