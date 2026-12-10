# The sharp spinor-moment inequality of openai/math family 381

[scripts/spinor_moment_inequality.py](../../../scripts/spinor_moment_inequality.py) writes [record.json](record.json).
[PREDICTIONS.md](PREDICTIONS.md) records the construction, the predictions and the controls, committed before the
first run, and the corrections and added controls committed before the second. The source is Theorem 3.1 of "Polynomial monopole degrees and infinitely many exotic four-spheres"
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

All eight verdicts held, four predictions and three controls, and the self-test fixtures passed. The run used x86-64
Linux, Python 3.14.9, NumPy 2.5.4 and SciPy 1.18.1, and took 5 s on 32 workers.

- **Dimension (exact).** Theta squares to the identity in integer arithmetic. The basis that the minimization uses
  has 16r columns for r = 1 to 6, each fixed by Theta, and the columns are real-orthonormal.
- **Purity identity (exact integer arithmetic).** At 32 points psi = v + Theta v per rank, with v drawn from Gaussian
  integers with parts in {-3, ..., 3}, both sides of the identity agree as integers. The identity checked is
  4(t_01 + t_02 + t_03 + d_0) = 16 tr(rho_D^2) - 4|psi|^4 + 3 d_0 + d_1 + d_2 + d_3, with rho_D unnormalized.
  - If the identity were false, the difference would be a nonzero quartic polynomial in v, since v -> v + Theta v
    maps onto V_r. Under independent uniform draws, each point would then pass with probability at most 4/7
    (Schwartz-Zippel), and 32 passes would bound a false pass by (4/7)^32, about 1.7e-8 per rank.
  - The points come from one seeded pseudorandom stream, so that bound describes the ideal sampler. For this run the
    check is a deterministic finite test.
  - The identity fails at all 32 control points of the ambient complex space for every rank, so it is no tautology of
    the code.
  - The control cannot tell Theta from -Theta: -Theta fixes i V_r, where the identity also holds. The coordinate
    fixtures below separate them.
- **Normalization.** 8|mu_r|^2 computed from the pairing <mu_r(psi), u (x) xi> = (1/4) Re <c(u) xi psi, psi> equals
  the sum of squared expectations of equation (3.2) to 4.5e-16 (C3). This check shares the D generators with the
  quadratic forms, so it cannot see a wrong scale there.
- **Sharpness construction (C2).** The source's spinor X_a = E_aa / sqrt(min(r, 4)) in M_4(R) is mapped into the
  doublets through the real Bell bases {Phi+, i Phi-, i Psi+, Psi-} of the pairs (U_0, U_1) and (U_2, U_3), matched by
  their sign pairs under sigma_1 (x) sigma_1 and sigma_3 (x) sigma_3. It lies in V_r and gives |mu_r|^2 equal to the
  predicted minimum at every rank, within 1.7e-16 (the verdict allows 1e-12). Each f_a (x) f_a lies in the common +1 eigenspace of sigma_1^(x4) and
  sigma_3^(x4), the four-qubit code of the source's p. 9.
- **Fixtures (C4, in the self-test).** Theta maps e_0000 (x) e_a to e_1111 (x) e_a and i e_0000 (x) e_a to
  -i e_1111 (x) e_a. At psi = (|0000> + |1111>) (x) e_1 + i(|0000> - |1111>) (x) e_2, the code gives 8|mu_2|^2 = 112,
  the hand value: t_0j = 16 for each j and d_0 = 64. The D generators of the pairing are built apart from those of the
  quadratic forms.
- **Minimum (sampled local search).**

| r | real dimension | predicted minimum | lowest value found | starts at the prediction | starts below | sharpness spinor |
|---|---|---|---|---|---|---|
| 1 | 16 | 3/8 | 0.375 | 64 of 64 | 0 | 0.375 |
| 2 | 32 | 1/8 | 0.125 | 64 of 64 | 0 | 0.125 |
| 3 | 48 | 1/24 | 0.0416666667 | 64 of 64 | 0 | 0.0416666667 |
| 4 | 64 | 0 | 7.9e-31 | 64 of 64 | 0 | 0 |
| 5 | 80 | 0 | 5.8e-32 | 64 of 64 | 0 | 6.1e-35 |
| 6 | 96 | 0 | 5.1e-33 | 64 of 64 | 0 | 1.7e-35 |

- **Equality case at r = 3.** All 64 returned minimizers have reduced density operator within 1.7e-8 of I_6/6 in maximum absolute entry (largest deviation 1.62e-8) on each of
  the four doublet-times-D factors. The theorem's equality clause states this for every minimizer; the run samples it.

## Scope

The check covers the finite-dimensional inequality, its proof identity and its equality case, under the conventions
stated in the manuscript's Section 3: J, the self-dual Clifford matrices sqrt 2 i sigma_h and the orthonormal gauge
generators. It does not touch the analytic steps that use the bound: the monopole compactness and orientation
arguments, the degree computation and the Yamabe estimate. The lower bound is the identity together with the
nonnegativity of p - 1/r. The sampled minimum shows the bound is attained, as the manuscript's construction states.
It is not a certificate of the minimum.
