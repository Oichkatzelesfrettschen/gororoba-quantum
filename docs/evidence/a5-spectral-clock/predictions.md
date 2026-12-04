Written 2026-12-03 before the first run of `scripts/a5_spectral_clock.py`. The claims come from an outside note the
owner supplied on 2026-12-03, which proposes to read the spectrum of J_t as two rotation rates; K1 to K4 and K9 are
its statements, and K5 to K8 and K10 to K13 are the controls and consequences this record adds. Notation follows
[the scalar-mutation record](../a5-scalar-mutation/README.md): A_5 is the 32-dimensional cd_core algebra,
x *_t y = (xy + yx)/2 + t (xy - yx)/2, B_t = (R^32, *_t), L^(t)_x y = x *_t y, R^(t)_x y = y *_t x and
J_t = L^(t)_(e_1). The planes are P_m = <e_(2m), e_(2m+1)> for m = 0 to 15, with P_0 = <1, e_1> the reference plane;
theta is the dimensionless evolution angle Omega tau of the proposed encoded generator H_t = i hbar Omega J_t, and
U_t(theta) = exp(theta J_t). For a start vector e_(2m) the population contrast is
C_m = |<e_(2m)|U e_(2m)>|^2 - |<e_(2m+1)|U e_(2m)>|^2 and the signed quadrature is Q_m = P_+ - P_-, the
probabilities of (e_(2m) +- e_(2m+1))/sqrt 2. Each line states the predicted outcome, its mechanism and what refutes
it. No circuit is compiled and no provider is contacted; every statement is exact algebra of the encoded operator.

- K1 (planes and rates): J_t is skew for every rational t, preserves each P_m, acts on P_0 as e_0 -> e_1,
  e_1 -> -e_0 for every t, and on P_m, m >= 1, as e_(2m) -> t s_m e_(2m+1), e_(2m+1) -> -t s_m e_(2m) with
  s_m = cd_sign(1, 2m) in {+1, -1}. Mechanism: e_1 *_t (a + v) = a e_1 - B(e_1, v) + t (e_1 v + B(e_1, v)), and
  e_1 e_k is a signed e_(1 xor k). Refuted by an entry off the planes, by J_t + J_t^T != 0, or by a plane rate other
  than 1 on P_0 and t s_m elsewhere, at t in {1/2, 1, 2, -3, -1, 0}.
- K2 (transfer law): J_t^2 is -1 on P_0 and -t^2 on every other plane, so U_t(theta) rotates P_0 by theta and P_m by
  t s_m theta: the transfer probability from e_(2m) to e_(2m+1) is sin^2(theta) on P_0 and sin^2(t theta) elsewhere,
  C_m = cos(2 t theta) and Q_m = s_m sin(2 t theta). Checked exactly at the rational rotation exp(i theta) = w^4,
  w = (3 + 4i)/5, for t in {1/2, 1, 2, -3, -1, 0}, where every rotation w^(4t) is a rational point: the matrix built
  from the plane rotations is orthogonal and commutes with J_t. Refuted by a transfer probability off the law.
- K3 (reference phase pi/4): at theta = pi/4 the pair (reference transfer, ordinary transfer) is (1/2, 1/2) for
  t = 1 and (1/2, 1) for t = 2, by cos(2 t theta) = T_|t|(cos 2 theta) at cos 2 theta = 0 for integer t. The
  commutative product t = 0 gives (1/2, 0). Refuted by another pair.
- K4 (aliasing): at theta = pi/4 the pair (C_m, s_m Q_m) depends on t modulo 4 only: t = -3 and t = 5 give
  (0, +1), the pair of t = 1, and t = 3 gives the pair of t = -1, (0, -1). On the half-integer grid -8 <= t < 8 the
  values of t whose (C, Q) equal those of t = 1 at every delay of a ladder are {-7, -3, 1, 5} for the ladder
  {pi/4}, {-7, 1} for {pi/8, pi/4} and {1} for {pi/16, pi/8, pi/4}: a shortest delay theta_1 fixes t modulo
  pi/theta_1. Mechanism: the readout is the phase 2 t theta modulo 2 pi. Refuted by another alias set.
- K5 (two programmed angles): in the plane basis J_t has the entries J[2m+1, 2m] = r_m and J[2m, 2m+1] = -r_m with
  r_0 = 1 and r_m = t s_m, and no other entry, so U_t(theta) is the multiplexed rotation of register qubit 0 with
  the sixteen angles 2 theta r_m selected by qubits 1 to 4. A compile of that table takes t as an explicit angle on
  fifteen selector values. This is the design the supplied note rejects. Refuted by a nonzero entry elsewhere.
- K6 (left and right evolutions): J_t = ((1 + t)/2) L_(e_1) + ((1 - t)/2) R_(e_1) with the operators of A_5;
  L_(e_1) and R_(e_1) commute; R_(e_1) = L_(e_1) on P_0 and R_(e_1) = -L_(e_1) on the other fifteen planes. Hence
  U_t(theta) = exp(theta (1 + t)/2 L_(e_1)) exp(theta (1 - t)/2 R_(e_1)): two evolutions of t-free operators whose
  spectra are both {+-i} with multiplicity 16, in which t enters as two durations and the rates 1 and t arise from
  the planes on which e_1 commutes or anticommutes with the basis. Checked exactly at exp(i theta) = w^4 for the t
  of K2. Refuted by a failed identity. With the sign of one column of R_(e_1) reversed the product must differ from
  U_t(theta).
- K7 (what the e_1 clock cannot see): a product that differs from A_5 only at e_2 e_4 and e_4 e_2 (both signs
  reversed) has the same J_t for every t, since J_t reads the row and the column of e_1 in the sign table and no
  other entry. Refuted by a changed J_t.
- K8 (sign mutants): (a) with e_1 e_2, e_2 e_1, e_1 e_3 and e_3 e_1 all reversed, J stays skew, every transfer
  probability is unchanged and Q_1 changes sign; (b) with e_1 e_2 alone reversed, at t = 1 the plane P_1 carries the
  symmetric block e_2 -> -s_1 e_3, e_3 -> -s_1 e_2, J is no longer skew, its characteristic polynomial is
  (x^2 + 1)^15 (x^2 - 1), and for general t it is (x^2 + 1)(x^2 + t^2)^14 (x^2 - t). Refuted by other polynomials or by
  a changed transfer probability under (a).
- K9 (same real kernels, different clocks): for the zero divisors e_1 + e_26, e_1 + e_10, e_3 + e_20 and
  e_1 - e_10 + e_18 + e_25 (nullities 4, 8, 12, 16) the left and right kernels in B_2 equal those in B_1 = A_5 as
  subspaces, while the pairs of K3 differ. Mechanism: statement 1 of the scalar-mutation record. Refuted by a
  differing kernel.
- K10 (twists): for the definite twist q1 = diag(7/5, 1/5) on (e_2, e_3) the left multiplication by e_1 is not skew:
  on P_1 it is e_2 -> (1/5) s_1 e_3, e_3 -> -(7/5) s_1 e_2, its square there is -7/25, and its characteristic
  polynomial is (x^2 + 1)^15 (x^2 + 7/25). For the indefinite twist qind (-1 on e_10) it is symmetric on P_5 with
  square +1 and characteristic polynomial (x^2 + 1)^15 (x^2 - 1), while its Gram trace stays 32. In both cases
  i J is not Hermitian, so no unitary clock of the stated form exists and the evolution exp(theta J) is not
  orthogonal. Refuted by a skew J for either twist.
- K11 (conjugation): J_(-t) = -C J_t C with C the conjugation, so J_t and J_(-t) have one spectrum; in the fixed
  basis the orientation of P_0 is the same and the orientation of every other plane is reversed. The sign of the
  ratio of an ordinary phase to the reference phase is therefore t s_m under the declared sign table, and the clock
  reads |t| without it. Refuted by a failed identity at t in {1/2, 2, -3}.
- K12 (a zero divisor as the generator): for u = e_1 + e_10 the operator L^(t)_u is skew with characteristic
  polynomial x^8 (x^2 + 2)(x^2 + 2 t^2)^7 (x^2 + 4 t^2)^4 for t in {1/2, 1, 2, -3}: the reference plane <1, u> at
  rate sqrt 2, eight static directions (the kernel, the same subspace for every t != 0), seven planes at
  sqrt 2 |t| and four at 2 |t|. For u = e_1 + e_9 (nullity 0) it is (x^2 + 2)(x^2 + 2 t^2)^15. Mechanism:
  L^(t)_u = t L_u on the complement of <1, u>, and the squared singular values of L_u are 0 (8), 2 (16), 4 (8)
  ([photonic crosschecks](../a5-photonic-crosschecks/README.md)). Refuted by another polynomial.
- K13 (basis inputs): at t = 1 and u = e_1 + e_10, with P_g the spectral projector of G = L_u^T L_u at g, the
  weights (<e_j|P_0|e_j>, <e_j|P_2|e_j>, <e_j|P_4|e_j>) are (0, 1, 0) for exactly 16 basis inputs and
  (1/2, 0, 1/2) for the other 16; for u = e_1 + e_9 they are (0, 1, 0) for all 32. Every input has
  sum_g g w_g = 2, the identity behind the equal herald probability 1/2. The survival probability of a basis input
  under exp(theta L_u) is cos^2(sqrt 2 theta) on the first kind and cos^4(theta) on the second: the two operands
  agree through order theta^2 on every basis input and differ at order theta^4 (coefficients 4/3 against 5/3) on 16
  of them, and on the other 16 at no order. Mechanism: G = 2 + S with S = L_(e_1)^T L_(e_10) + its transpose, a
  signed permutation sum sending e_j to 0 or to +-2 e_(j xor 11). Refuted by another weight table.
