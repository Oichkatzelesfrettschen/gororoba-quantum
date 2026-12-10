# Predictions: the sharp spinor-moment inequality of openai/math family 381

Source: OpenAI, "Polynomial monopole degrees and infinitely many exotic four-spheres", 4 December 2026,
openai/math commit 231fff3d84657fd4e36282e32c099d048bbe6b68, PDF sha256
`849f57b6c0224f7ef8532260edb41f5473f7e36f34e6e74edcfe1d9b01cadebc`, Section 3, Theorem 3.1. The companion paper on the
exact Yamabe invariant cites the same bound as Theorem D:3.1, and both use it to bound the negative part of scalar
curvature.

## Construction

Each of U_0, ..., U_3 is C^2 with J(z_1, z_2) = (-conj z_2, conj z_1). D = C^r carries ordinary conjugation. V_r is the real
subspace of U_0 (x) U_1 (x) U_2 (x) U_3 (x) D fixed by the tensor product Theta of the five antilinear maps. The orthonormal
self-dual Clifford matrices on U_0 are sqrt 2 i sigma_h. The orthonormal gauge generators are i sigma_k on U_1, U_2 and U_3
and 2(E_ab - E_ba) for a < b on D. The moment is <mu_r(psi), u (x) xi> = (1/4) Re <c(u) xi psi, psi>, so

|mu_r(psi)|^2 = (1/8) sum over h of ( sum over j in {1,2,3}, k of [sigma_h^(0) sigma_k^(j)]^2 + sum over a < b of [sigma_h^(0) Z_ab]^2 ),

with [B] = <psi, B psi> and Z_ab = 2i(E_ab - E_ba).

## Predictions

- P1 (dimension): Theta^2 = I, and V_r has real dimension 16r.
- P2 (the purity identity, the decisive step of the proof): 8|mu_r(psi)|^2 = 4 tr(rho_D^2) |psi|^4 - |psi|^4 +
  (1/4)(3 d_0 + d_1 + d_2 + d_3) holds exactly, in integer arithmetic, at 32 points psi = v + Theta v with v a random
  Gaussian-integer vector, for r = 1 to 6. Here d_i = sum over h and a < b of [sigma_h^(i) Z_ab]^2 and rho_D is the
  unnormalized reduced operator on D. Both sides are quartic forms in psi, so agreement at random integer points is a
  Schwartz-Zippel check.
- P3 (the minimum): local minimization of |mu_r|^2 on the unit sphere of V_r from 64 random starts reaches
  (1/8) max(4/r - 1, 0) within 1e-9 for r = 1 to 6, so 3/8, 1/8, 1/24, 0, 0 and 0. No start ends below that value by more
  than 1e-9.
- P4 (the equality case at r = 3): at every start that reaches 1/24, the reduced density operator on U_i (x) D is
  I_6 / 6 within 1e-6 for each i = 0, ..., 3.

## Controls that can fail

- C1: the same identity on generic complex psi outside V_r fails at some point. The proof uses the real structure to
  place the Pauli coefficients of rho_iD in the span of the Z_ab, so the control shows that P2 tests that step and not a
  tautology of the code.
- C2: the paper's sharpness example at r = 4 has the closed value 0. With the moment normalization off by a factor, P3
  would miss all three nonzero values (3/8, 1/8, 1/24) together.

## What counts against the theorem

A failure of P2 at any point inside V_r refutes equation (3.4) as stated. A minimum below the predicted value at r = 3
by more than 1e-9 refutes |mu|^2 >= |psi|^4/24. A failure of P1 or of C1 points at the construction here, not at the
paper.

## Corrections and added controls, 2026-12-10, committed before the second run

The text above is the record of 2026-12-09 and stays as written. Review found two places where it differs from what
the first run checked, and one control that run left out.

- **P2.** The sentence multiplies tr(rho_D^2) by |psi|^4, which makes that term degree eight. With rho_D unnormalized,
  the identity the script has checked since the first run is
  4(t_01 + t_02 + t_03 + d_0) = 16 tr(rho_D^2) - 4|psi|^4 + 3 d_0 + d_1 + d_2 + d_3, the homogeneous form of equation
  (3.4). The first run tested that form.
- **C2.** The first run did not build the sharpness example. In its place it checked that 8|mu_r|^2 from the pairing
  equals t_01 + t_02 + t_03 + d_0. That check is now C3, and it shares the D generators with the quadratic forms, so
  it cannot catch a wrong scale there. The second run builds C2 as written above.
  - The source pairs (U_0, U_1) and (U_2, U_3), each with real form R^4 under J (x) J. It writes the spinor as
    Psi = sum_a X_a (x) e_a with X_a in M_4(R), and takes X_a = E_aa / sqrt(min(r, 4)) for a <= min(r, 4) and X_a = 0
    above.
  - The script maps M_4(R) into the doublets through the real basis {Phi+, i Phi-, i Psi+, Psi-} of each pair, the
    joint eigenvectors of sigma_1 (x) sigma_1 and sigma_3 (x) sigma_3 with phases fixed by J (x) J. The two bases are
    matched by their sign pairs, so X_a = E_aa maps to f_a (x) f_a.
  - Prediction: the spinor lies in V_r and has |mu_r|^2 = (1/8) max(4/r - 1, 0) within 1e-12 for r = 1 to 6.
  - Falsifier: any rank off by more than 1e-12. A miss points at this matching or at the source's construction.
- **C4 (new).** Two hand-computed fixtures that bypass the code's own conventions:
  - Theta maps e_0000 (x) e_a to e_1111 (x) e_a, and i e_0000 (x) e_a to -i e_1111 (x) e_a. This separates Theta from
    -Theta, which passes every other check, since the identity is invariant under a global phase.
  - At psi = (|0000> + |1111>) (x) e_1 + i(|0000> - |1111>) (x) e_2 in V_2, a hand computation gives t_0j = 16 for each
    j and d_0 = 64, so 8|mu_2|^2 = 112. This fixes the scale of the D generators independently of the code.
