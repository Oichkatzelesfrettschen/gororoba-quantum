# The map that the change of slice induces for Iso -> N-

This file states the theorem that the identification cell of Iso -> N- needs, with its proof split into four parts,
the status of each part, and the acceptance test that the retained certificates must pass. The test and its predicted
outcomes are in [predictions.md](predictions.md); both were written before the checking program existed.

## Objects

- z in C^15 in original coordinates, and C(z) = sum_k z_k C_k, the 15 x 15 skew kernel matrix, linear in z.
- z_0 = z_0(N-), the retained N- basepoint; rank C(z_0) = 6.
- The group G = G_2(C) x C^*, with C(g z) = rho(g)^-T C(z) rho(g)^-1 (A5-415). The scaling acts through
  rho(lambda) = lambda^(-1/2), single-valued near lambda = 1; parts L3 and L4 use g near the identity only.
- Two nine-dimensional affine slices through z_0:
  - the weight slice S_W: z(s) = z_0 + sum_k s_k n_k, with the torus normal vectors n_k of `build_slice("N-")`;
  - the header slice S_H: z_H(t) = phase(z'_0 + sum_i t_i e_(c_i)), moving the nine split coordinates c_i that the
    header producer `nullity16_basepoints.py` chooses.
- Y, the closure of the Iso orbit; O_W and O_H, the local rings of the two slices at z_0.
- J0 = (s4, s7, s8, s5^2 + 4 s3 s6 + 4 s1 s9), the germ ideal of the retained weight-slice script. A5-744 proves
  that it is the ideal of Y meet S_W at z_0 ([the germ record](../iso-nm-germ-equality/README.md)).
- For a slice, O is its algebraic local ring at z_0 modulo the ideal of Y, O^an the analytic local ring and O^ the
  completion. The fiber cone of an ideal I of a local ring (A, m) is F(I) = sum_n I^n / m I^n.
- I, the ideal of 10-Pfaffians of C(z) in the local ring of Y at z_0. I_W and I_H are its restrictions to the two
  slices, and m is the maximal ideal of each slice.
- A frame P is a constant invertible 15 x 15 matrix over Q(i). It gives the block form
  T_P(z) = P^T C(z) P = [[B_P, X_P], [-X_P^T, D_P]] (6 + 9) and the Schur complement S_P = D_P + X_P^T B_P^-1 X_P.
  Two frames are retained in `map-im-qi.sing`:
  - F, the weight frame, with W = det(B) D + X^T adj(B) X = Pf(B)^2 S_F;
  - FH, the header pivot frame, with N_H = Pf(B_H) D_H + X_H^T A_H X_H = Pf(B_H) S_FH, where A_H is the Pfaffian
    adjugate, B_H A_H = Pf(B_H) I.
- The generators:
  - PF_q = pf4(W, q) for the 126 quadruples q of {1..9}, of which the 17 quadruples sel_k are selected;
  - g_j(z) = pf4(N_H(z), q_j) for the 17 header quadruples q_j, defined on all of C^15;
  - h_j = g_j restricted to S_H, the header-slice generators, and H_j = g_j restricted to S_W.
- Lm = G^-T, where G is the retained map of `../iso-induced-slice-map/induced-im.json`.
- SC, the constants of `../iso-lift-column-certificate/span.txt`, with
  PF_q = sum_k SC[q, k] PF_(sel k) mod J0 + m I_W.

## Theorem

Assume (G0): J0 is the ideal of Y meet S_W at z_0 (proved as A5-744). Then:

1. There is an isomorphism of analytic germs psi: (S_W, 0) -> (S_H, 0) that carries V(J0), the Iso germ of the weight
   slice, onto the Iso germ of the header slice, and whose pullback psi^* carries I_H onto I_W.
2. psi^* induces an isomorphism of the Rees algebras of the analytic ideals I_H O_H^an and I_W O_W^an, and through
   L6 an isomorphism of the algebraic fiber cones F(I_H) -> F(I_W). The fiber-cone isomorphism sends the degree-one
   class of h_j to sum_k Lm[k, j] [PF_(sel k)] for j = 1..17. No map of the algebraic Rees algebras is claimed: psi
   is analytic. Part L' reaches the same fiber-cone isomorphism by a second route, through a polynomial chart and
   completed local rings.
3. Lm is invertible, and it is the only matrix with the property of item 2.
4. Lm = c SC^T M, where:
   - c = Pf(B_H)(0) / Pf(B)(0)^3;
   - M[q, j] = det((E_0 Q)[B u q, B u q_j]), the 10 x 10 minor on rows B u q and columns B u q_j;
   - Q = F^-1 FH, E_0 = [[I_6, B(0)^-1 X(0)], [0, I_9]], and B = {1..6}.

So under (G0), the map that the change of slice induces on I/mI is the retained inverse transpose Lm in the recorded
bases.

## Proof, in four parts

### U, the universal lemma (algebra; status: a paper proof below, not machine-checked; target of the Lean module)

Let R be a commutative local ring with maximal ideal m and residue field kappa = R / m, and write a^- for the residue
of a. Let T be a 15 x 15 skew matrix over R in 6 + 9 block form. Assume Pf(B) is a unit and every entry of
S = D + X^T B^-1 X lies in m. Let E = [[I, B^-1 X], [0, I]], so T = E^T (B (+) S) E. I_S / m I_S is a vector space
over kappa. On a slice, R contains its residue field and a^- = a(0), the notation of the theorem.

- (U1) Pf(T[B u q]) = Pf(B) pf4(S, q) for every quadruple q, because the restriction of E to B u q is unipotent. Every
  10-Pfaffian of T lies in the ideal I_S = (pf4(S, q))_q.
- (U2) For every 15 x 15 matrix P over R and every 10-subset K,
  Pf((P^T T P)[K]) - Pf(B) sum_q det((E P)[B u q, K]) pf4(S, q) lies in m I_S,
  and so, in I_S / m I_S,
  [Pf((P^T T P)[K])] = Pf(B)^- sum_q det((E^- P^-)[B u q, K]) [pf4(S, q)].
  The proof applies the Cauchy-Binet formula for Pfaffians to the product E P:
  Pf((P^T T P)[K]) = sum_L det((E P)[L, K]) Pf((B (+) S)[L]) over the 10-subsets L. The Pfaffian of (B (+) S) on L
  is the product of a Pfaffian of B and a Pfaffian of S. For L = B u q it is Pf(B) pf4(S, q). For every other L it
  is zero or contains a Pfaffian of S of order 6 or 8, which lies in m I_S: its expansion along a row is a sum of
  entries of S times Pfaffians of order 4 or 6. The second form follows because a coefficient in R acts on
  I_S / m I_S through its residue.
- (U3) The coefficients of U2 depend on P and E through their residues only. U3 is a formula for classes. It claims
  no well-defined map of I_S / m I_S attached to P: the classes [pf4(S, q)] can satisfy relations, and parts L and I
  use U2 as an expansion.

### L, the local product (status: deduction, with exact inputs)

- (L1) Equivariance. The 14 G_2 derivations and the scaling solve C(xi e_k) + R^T C_k + C_k R = 0 (A5-415, exact).
  Exponentiating gives the group statement.
- (L2) Transversality. The orbit tangent space at z_0 has rank 6, and together with the nine directions of S_W it
  spans C^15. The same holds with the nine directions of S_H.
- (L3) Chart comparison. By the inverse function theorem, (xi, t) -> exp(xi) z_H(t) is a local biholomorphism at
  (0, 0), where xi runs over a complement of the stabilizer algebra. Hence z(s) = g(s) z_H(psi(s)) with g(0) = 1
  and psi(0) = 0. Both slices are complementary to the orbit, so psi is an isomorphism of germs. Y is G-invariant as a
  set and reduced (A5-744, part P), so its ideal is G-invariant, and psi carries the Iso germ of S_W onto that of
  S_H as germs with their ideals.
- (L4) Generators. C(z(s)) = R(s)^-T C(z_H(psi(s))) R(s)^-1 with R(s) = rho(g(s)) and R(0) = I. The ideal of
  10-Pfaffians is invariant under congruence by an invertible matrix (the Cauchy-Binet formula for Pfaffians in
  both directions), so psi^* I_H = I_W as ideals of O_W^an. Apply U2 in the frame FH over O_W^an, with P^- = I, to get
  [h_j(psi(s))] = [H_j(s)] in
  I_W O_W^an / m I_W O_W^an; L6 carries the class to the algebraic ring. The h_j generate I_H: by part I the classes
  [H_j] are a basis of I_W / m I_W (the 17 selected classes span by SC, are independent by A5-733, and Lm is
  invertible), so the psi^* h_j generate I_W O_W^an by Nakayama's lemma, and the h_j generate I_H O_H^an and, by
  faithful flatness, I_H.
- (L5) Rees algebras. An isomorphism of analytic germs with psi^* I_H = I_W induces graded isomorphisms of the Rees
  algebras and fiber cones of I_H O_H^an and I_W O_W^an. The degree-one map determines the fiber-cone map.
- (L6) From the analytic chart to the algebraic fiber cone. psi is analytic, and the certificates of part I live in
  the algebraic local ring, so the two must be compared. For a local ring (A, m) with residue field k, an ideal I
  and a flat local extension A -> A' with m A' the maximal ideal of A' and the same residue field,
  I^n A' / m I^n A' = (I^n / m I^n) (x)_A A' = (I^n / m I^n) (x)_k (A' / m A') = I^n / m I^n,
  where flatness gives I^n (x)_A A' = I^n A'. So F(I) -> F(I A') is an isomorphism of graded k-algebras that sends
  the class of each element of I to the class of the same element. This applies to A' = O^ and to A' = O^an, on both
  slices. The
  completion of a Noetherian local ring is faithfully flat over it. O^an is Noetherian (Rueckert's basis theorem)
  and has the same completion O^ as O; since O -> O^ is flat and O^an -> O^ is faithfully flat, O -> O^an is flat. The
  map of the theorem is the composite
  F(I_H) = F(I_H O_H^an) -> F(I_W O_W^an) = F(I_W), with the middle arrow induced by psi^*. It sends [h_j] to
  [h_j o psi], which equals [H_j] in I_W O_W^an / m I_W O_W^an by L4 (U holds in every commutative local ring, the
  analytic one included). H_j is a polynomial, so [H_j] is a class of the algebraic I_W / m I_W, where part I
  expands it. The coefficient field is Q(i) in the certificates and C in the geometry; the fiber cone over C is the
  base change of the one over Q(i), so a matrix of the map over Q(i) is its matrix over C.

### L', the polynomial chart (status: deduction from exact inputs; no analytic step)

[The polynomial-chart record](../iso-nm-polynomial-chart/README.md) (A5-751) replaces L3 and L6 for the fiber-cone
clause of item 2. Items 1 and the Rees clause of item 2, which speak of analytic germs, keep L3 to L5.
[The étale chart route](fiber-cone-chart-route.md) reaches the same fiber-cone clause without the formal inverse of
L'3, through restriction from the ambient fiber cone and flat base change.

- (L'1) Six derivations X_1, ..., X_6 of the retained basis are nilpotent in original coordinates (orders 2, 2, 3,
  3, 3, 3), skew, and satisfy C(E_a(u) z) = E_a(u) C(z) E_a(u)^T for E_a(u) = exp(u X_a), a polynomial in u with
  polynomial inverse E_a(-u). Each X_a annihilates the four generators of the ideal of Y, so each E_a(u) carries
  that ideal to itself; this step does not use that Y is reduced.
- (L'2) Phi(u, t) = E_1(u_1) ... E_6(u_6) z_H(t) is a polynomial map C^6 x C^9 -> C^15 with Phi(0, 0) = z_0 and
  Jacobian determinant -2 at the origin; the six tangent vectors with the nine weight normals have determinant
  -4096.
- (L'3) Write A_H = Q(i)[[t]] and A_W = Q(i)[[s]] for the completed local rings of the two slices before
  dividing by Y, and J_H, J_W for the ideals that the four generators f_r of the ideal of Y generate there,
  J_H = (f_r(z_H(t))) and J_W = (f_r(z_W(s))). By the formal inverse function theorem, Phi induces an
  isomorphism of the completed local rings at z_0, and the equations Phi(u, t) = z_W(s) have a unique formal
  solution u = u(s), t = psi(s) with u(0) = 0 and psi(0) = 0, because the inverse is centered at Phi(0, 0) = z_0 =
  z_W(0). The linear part of psi has determinant (-4096) / (-2) = 2048, so psi^*: A_H -> A_W is an isomorphism.
  By L'1, f_r(E_a(u) z) = f_r(z) as polynomials, so f_r(z_W(s)) = f_r(g(s) z_H(psi(s))) = f_r(z_H(psi(s))) with
  g(s) = E_1(u_1(s)) ... E_6(u_6(s)), g(0) = I: psi^* carries the generators of J_H to those of J_W. It
  therefore descends to an isomorphism psi^: O_H^ = A_H / J_H -> O_W^ = A_W / J_W, and
  C(z_W(s)) = g(s) C(z_H(psi(s))) g(s)^T. J_H and J_W are the ideals of Y on the two slices because the f_r
  generate the ideal of Y (the strata record); A5-744 identifies J_W with J0 A_W.
- (L'4) L4 holds over O_W^ in place of O_W^an: congruence by the invertible g preserves the 10-Pfaffian ideal, and
  U applies in the frame FH with P' = FH^-1 g^T FH, which is the identity modulo the maximal ideal. The
  hypotheses of the machine-checked form of U3 (`pfaffianFourClass_mul_fromBlocks_mul_congr`, gororoba-math,
  `lean/GororobaMath/LinearAlgebra/PfaffianSchurClasses.lean`, sha256 4396a2c808dc64c3594290d9000625574f3c3a981a3f4824c0c01d381cc54481, commit fe7603326) are B and D
  alternating, det B a unit, the Schur complement in the maximal ideal, the two congruence matrices equal
  modulo the maximal ideal, and a list of length n + 4. The record computes the alternating check, re-reads the
  pivot, the Schur value and the frame from the A5-743 record, reads the block size 6 from its producer and the 17 header
  quadruples from the retained script, and does not form P'. The theorem equates the classes of the 10-Pfaffians Pf(T[B u q_j]) of the two
  congruent matrices. The passage to the retained generators is the paper argument of L4 and U1:
  the retained form is N_H = Pf(B) S, so by U1 h_j = pf4(N_H, q_j) = Pf(B) Pf(T[B u q_j]) for
  T = FH^T C(z_H(t)) FH with pivot block B, and H_j is the same expression for T' = FH^T C(z_W(s)) FH =
  P'^T T P' with pivot block B'; Pf(B) and Pf(B') have the same unit residue -2 because P' = I modulo the maximal
  ideal, and U1 identifies the ideal of 10-Pfaffians with the Schur ideal. No check of [h_j o psi] against [H_j] on the truncated series is retained.
- (L'5) A ring isomorphism that carries one ideal onto another induces an isomorphism of their fiber cones, so it
  carries the relations among the degree-one classes to relations in every degree. With the first paragraph of L6
  for A' = O^ alone (the completion of a Noetherian local ring is flat over it), F(I_H) = F(I_H O_H^) ->
  F(I_W O_W^) = F(I_W) sends [h_j] to [H_j]. Part I then gives the matrix Lm.

L'3, L'4 and L'5 are deductions and are not machine-checked; of L'4, only the abstract congruence theorem is.
The record lists what a search of Mathlib found for each.

### I, the instance (status: exact certificates)

- A5-731 gives [H_j] = sum_k Lm[k, j] [PF_(sel k)] as exact identities with cofactors.
- A5-733 makes the 17 selected classes independent, so Lm is unique. Its ranks are taken in
  Q(i)[s] / (J0 + (s2^K)), and they bound the local statement: a constant relation sum_k c_k PF_(sel k) in
  (J0 + m I_W) O gives a polynomial w with w(0) = 1 and w sum_k c_k PF_(sel k) in the polynomial ideal J0 + m I_W;
  (w - 1) sum_k c_k PF_(sel k) lies in m I_W, so the relation holds in the polynomial ring modulo J0 + m I_W, and
  the quotient by s2^K maps it to a relation there. Rank 17 at K = 3 therefore excludes it.
- Applying U2 to T_FH = Q^T T_F Q, with (U1) for both frames, gives [H_j] = c sum_q M[q, j] [PF_q]. With SC, item 4
  follows by uniqueness. A matrix check of item 4 confirms the frames, the conventions and the certificates together.
  It compares two retained presentations of one matrix, the Singular lift G of A5-727 and c SC^T M from the frames
  and the span certificate. It computes no induced map independently of them, and it does not replace parts L and
  G. On this instance X(0) = 0 in both frames, so E(0) = I and the dependence of U3 on E(0) is not exercised.

### B, the binding of the header generators (status: exact checks)

- The h_j above are the generators of the header computation:
  - FH equals the pivot frame that the header producer builds at z_0(N-);
  - the q_j are the header producer's 17 selected coordinates of Iso -> N-;
  - on the header slice, the 126 4-Pfaffians of N_H built from the retained FH equal the header producer's Schur
    coordinates.

### G, the germ (status: proved, A5-744)

(G0), that J0 is the ideal of Y meet S_W at z_0, is proved in [the germ record](../iso-nm-germ-equality/README.md):
the four generators of the Iso closure ideal generate a prime ideal whose zero set is Y; their pullbacks along z(s)
are the four polynomials that the retained script assigns to J; and those generate J0 in Q(i)[s1..s9] with
polynomial cofactors in both directions. The equality is one of ideals, not of radicals.

## Acceptance

The identification cell of Iso -> N- stays partial after a pass. A pass checks the instances of U on the two
retained frames, establishes I and B, and checks the exact inputs of L, all on retained data. The cell needs:

- U and L as checked proofs (the Lean module of the formal target).

(G0) is no longer among the open parts (A5-744).

The test runs on the compute workstation and needs no Singular run.
