# OpenAI 2026 -- Exotic four-spheres and the smooth Poincaré conjecture (openai/math family 381)

## Source copy and license

The six manuscripts of family 381 sit in the openai/math repository at commit `231fff3d84657fd4e36282e32c099d048bbe6b68` (4 December 2026)
under its root Apache License 2.0 (sha256 `c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4`). That
license covers the repository as software; no CC BY 4.0 or CC0 grant names a manuscript. Under the
`source_rights_policy` of [SOURCES.json](../../SOURCES.json), the PDFs therefore stay external. The commit-pinned PDF
read through page 9 (Sections 1 to 3) is the [polynomial monopole degree paper](https://raw.githubusercontent.com/openai/math/231fff3d84657fd4e36282e32c099d048bbe6b68/preprints/Polynomial-monopole-degrees-and-infinitely-many-exotic-four-spheres-December-4-2026/paper.pdf). Its optional personal
reading copy is `docs/local_source_cache/openai-math-381-polynomial-monopole-degrees.pdf`; the workspace copy is filed in
gororoba-documents-public, whose admission rule accepts the Apache License 2.0 that covers the repository's files
(owner ruling of 2026-12-10).

Tag convention: [P] marks paper statements; [I] marks repository interpretation; [E] marks an exact or numerical check
retained in this repository. Page numbers are PDF page indices.

## Citation and provenance

- Author: "OpenAI". Per the openai/math README, an unreleased internal OpenAI model produced the manuscripts. They are
  unrefereed.
- Family 381 holds six manuscripts dated 4 December 2026. The table gives the pages and sha256 of each at the pinned
  commit.

| Manuscript | Pages | sha256 | Reading scope |
|---|---|---|---|
| Polynomial monopole degrees and infinitely many exotic four-spheres | 57 | `849f57b6c0224f7ef8532260edb41f5473f7e36f34e6e74edcfe1d9b01cadebc` | pp. 1-9 in full (Sections 1, 2 and 3, the start of Section 4) |
| The exact Yamabe invariant of an exotic four-sphere | 61 | `bf9023c8ef251774d71dd938545a05baf6e1807330e59e8bdca7cd46ce58d3b4` | pp. 1-3 in full |
| The connected-sum monoid of smooth homotopy four-spheres | 37 | `4d678f600db20f4923c3ebb0958100068c4159d9c495f9cc93565a7c7938cb93` | pp. 1-3 in full; the Cayley-Hamilton algebra definition only |
| Exotic four-spheres detected by Khovanov homology | 177 | `fc2b9ce0c5a479ce7c5f6106cace0d3c5aa79b10eb64e9ee08b169982358961a` | abstract only |
| Gluing, sweep operators and skein width in dimension four | 90 | `8a0118b503dfd1490c1103d7bca1566686357d0958749cd2297e4d5024e5bcd7` | abstract only |
| A smoothly knotted two-sphere with infinite cyclic knot group | 43 | `1e5cf1290c73babb77b5d00e92198ead15c60aae8443f20260fffe1059da57f9` | abstract only |

No proof step outside the read pages was checked: the bubble-tree compactification, orientations, gluing, the degree
computation of the companion paper and the Khovanov skein-lasagna arguments.

## Transcribed statements

- [P] Family claim (openai/math CONTENTS.md, family 381): the smooth four-dimensional Poincaré conjecture is false. Two
  independent routes support it, Khovanov skein-lasagna modules and nonabelian monopole degrees.
- [P] Polynomial monopole degrees, Theorem 1.1 (p. 2):
  - S^4 has infinitely many pairwise nondiffeomorphic smoothings X with Y(X) <= -8 sqrt 2 pi.
  - Every metric on each such X has ||R_g^-||_{L^2} >= 8 sqrt 2 pi.
  - The same holds for the spin of L(n, 1) for each positive odd n.
- [P] The equations (pp. 3, 5): generalized Seiberg-Witten equations D_A psi = 0 and F_A^+ = mu(psi).
  - The gauge group is G = SU(2)^4, and the matter is W = (U_A (x)_C U_B (x)_C U_C) (x)_R R^3_D.
  - The product of the three quaternionic structures gives W its quaternionic structure.
  - The moment is <mu(psi), u (x) xi> = (1/4) Re <c(u) xi psi, psi> (equation 2.2).
- [P] Index (p. 6, equation 2.4): d(q) = -12 - 4(q_A + q_B + q_C) - 24 q_D, which vanishes at q* = (-1, -1, -1, 0).
- [P] Theorem 3.1 (p. 7), the sharp moment inequality: for every r >= 1, min |mu_r(psi)|^2 = (1/8) max(4/r - 1, 0) over
  the unit sphere of V_r, the real form of U_0 (x) U_1 (x) U_2 (x) U_3 (x) C^r.
  - In particular |mu(psi)|^2 >= |psi|^4 / 24 at r = 3.
  - Equality forces the reduced density operator on each U_i (x) D to be I/6.
  - The proof writes 8|mu_r|^2 as 4p - 1 plus a sum of squares, with p the purity of the reduced density operator on D
    (equation 3.4).
- [P] Sharpness (p. 8): the real form of each doublet pair is Euclidean four-space, on which the two SU(2) factors act
  through Spin(4) -> SO(4) as left and right rotations, so the real four-doublet space is M_4(R).
  - For 1 <= r <= 4, a unit spinor sum_a X_a (x) e_a minimizes |mu_r| exactly when sqrt r X_1, ..., sqrt r X_r are
    orthonormal matrices diagonal in common oriented left and right frames (Proposition 3.2).
  - At r = 4 they span the four-qubit code fixed by sigma_1^(x4) and sigma_3^(x4), unique by Rains's theorem (p. 9).
- [P] The exact Yamabe invariant, Theorem 1.1 (p. 1): a smooth homotopy four-sphere X has Y(X) = -8 sqrt 2 pi, and
  every conformal class has Yamabe constant strictly below it. The lower bound uses metrics that approach a complete
  Kähler-Einstein metric with scalar curvature -4 and volume 8 pi^2 on an open surface whose log canonical class has
  square 4 (p. 2).
- [P] The connected-sum monoid, Theorem 1.1 (p. 2): the companion sphere E generates a free cyclic submonoid of the
  monoid of oriented smooth homotopy four-spheres. The proof uses polynomiality of the monopole degree: a polynomial
  constant on an infinite set is constant.

## Formal statement

- [P] [`lean/docs/381.md`](https://raw.githubusercontent.com/openai/math/231fff3d84657fd4e36282e32c099d048bbe6b68/lean/docs/381.md) states the scope: the Lean proof also uses torus fillings and a
  nonabelian monopole count, and rules out a diffeomorphism to S^4 without computing the Yamabe invariant.
- [P] The comparator challenge
  [`ComparatorChallenges/SmoothPoincare.lean`](https://raw.githubusercontent.com/openai/math/231fff3d84657fd4e36282e32c099d048bbe6b68/lean/ComparatorChallenges/SmoothPoincare.lean) states
  `smooth_dimension_four_false : ¬ SmoothConjectureFor 4`. Its definition is adapted from Mathlib's
  `Geometry.Manifold.PoincareConjecture`: every Hausdorff smooth manifold of dimension 4 homotopy equivalent to S^4 is
  diffeomorphic to it.
- [P] Its configuration
  [`ComparatorChallenges/SmoothPoincare.json`](https://raw.githubusercontent.com/openai/math/231fff3d84657fd4e36282e32c099d048bbe6b68/lean/ComparatorChallenges/SmoothPoincare.json)
  names the solution module `OAI.Geometry.SmoothPoincare`, the theorem
  `OAI.Geometry.SmoothPoincare.smooth_dimension_four_false` and the permitted axioms `propext`, `Quot.sound` and
  `Classical.choice`.
- [I] The proof module `OAI/Geometry/SmoothPoincare.lean` was neither read nor built here. The library pins
  Lean v4.34.1 and its own Mathlib revision, while gororoba-math pins Lean v4.35.0, so a port would be a migration,
  not an import.

## Repository checks

- [E] Theorem 3.1 at r = 1 to 6 ([spinor-moment-inequality](../../evidence/spinor-moment-inequality/README.md),
  predictions committed before the run):
  - V_r has real dimension 16r.
  - The purity identity (3.4) holds in exact integer arithmetic at 32 Gaussian-integer points of V_r for each r, and
    fails at all 32 control points outside V_r.
  - Least-squares minimization from 64 random starts reaches 3/8, 1/8, 1/24, 0, 0 and 0, and no start ends below.
  - At r = 3 the minimizers have reduced density I_6/6 on each U_i (x) D, to 1.8e-8.
- [I] Hand arithmetic, each step from the read pages:
  - The index: four anti-self-duality operators contribute 8 q_i - 3 each. The real Dirac operator contributes
    -12(q_A + q_B + q_C) - 32 q_D: W restricts to 12 doublets on each of the first three factors, and to eight
    complexified adjoints of Dynkin index 4 on the fourth. The sum is equation (2.4), which vanishes at q*.
  - The Yamabe value: with Ric = -g on a complex surface, c_1^2 = Vol/(2 pi^2), so log canonical square 4 gives
    volume 8 pi^2. The squared scalar curvature then integrates to 16 x 8 pi^2 = 128 pi^2, and sqrt 128 = 8 sqrt 2. This
    matches LeBrun's -4 pi sqrt(2d) at d = 4.

## Alignment with the Cayley-Dickson program

- [I] The sharpness construction runs on quaternion multiplication. Left and right rotations of R^4 by unit
  quaternions are L_q and R_q of the Cayley-Dickson algebra at d = 4. There the left multiplications by imaginary
  units anticommute and L_a^T L_a = |a|^2 I, so the alternativity defect of
  [cd-random-defect-spectral](../../evidence/cd-random-defect-spectral/README.md) vanishes. The family uses the
  quaternions only through SU(2) = Sp(1). It contains no octonion, sedenion or zero-divisor content.
- [I] The connected-sum paper (pp. 23-24, read for this relation only) forms a Cayley-Hamilton algebra by imposing
  u^2 - t(u) u + (t(u)^2 - t(u^2))/2 = 0 on a group algebra with a trace. Every Cayley-Dickson algebra satisfies the
  same degree-two relation with t(a) = 2 Re a: a^2 - 2 Re(a) a + |a|^2 = 0. That quadratic relation also drives the
  alternativity identity a(ab) - (aa)b = (|a|^2 I - L_a^T L_a) b. The paper uses the relation for 2 x 2 trace
  identities of SL_2 characters, with no nonassociative algebra.
- [I] Method lead: Theorem 3.1 bounds a quartic form on a sphere by the purity of a reduced density operator plus a sum
  of squares. The alternativity moment of
  [cd-random-defect-spectral](../../evidence/cd-random-defect-spectral/README.md) is the same kind of object:
  (1/d) tr M_a^2 - 1, a quartic form in a.
  - At d = 16 the identity exists, by hand. For a = (a_0 + u, b_0 + v) on the unit sphere of A_4, with u and v
    imaginary octonions, BCDI Corollary 7.3 with Proposition 3.10 gives the spectrum
    {1^8, (1 + 2|u x v|)^4, (1 - 2|u x v|)^4}. So (1/16) tr M_a^2 - 1 = 2|u x v|^2 = tr(G)^2 - tr(G^2), where G is
    the 2 x 2 Gram matrix of u and v: one minus a purity, times tr(G)^2. Since tr G <= 1, the value is at most 1/2,
    reached where a_0 = b_0 = 0 and G = I/2, the sedenion zero divisors.
  - A top-dimensional zero divisor of A_n has eigenvalues 0, 1 (eight times) and 2^k (four times each, 1 <= k <= n - 3)
    (BCDI Theorem 8.2). So tr M_a^2 = 8 + (4^(n-1) - 16)/3, and (1/d) tr M_a^2 - 1 = d/12 + 8/(3d) - 1: 0 at d = 8,
    1/2 at 16, 7/4 at 32 and 35/8 at 64. Beyond d = 16 no bound by one minus a purity reaches these values.
  - Hypothesis: d/12 + 8/(3d) - 1 is the maximum of (1/d) tr M_a^2 - 1 on the unit sphere of A_n.
  - Cheapest test: maximize tr M_a^2 on the unit sphere of A_5 from random starts and from starts of maximal mixing.
    One value above 88 refutes the hypothesis.
- [I] Hardware lead: the r = 4 equality spinor (1/2) sum_a f_a (x) f_a (x) e_a pairs four orthonormal states of the
  four-qubit code space (the common +1 eigenspace of sigma_1^(x4) and sigma_3^(x4), a code detecting single-qubit
  errors) with four orthonormal vectors of the real factor D. It has Schmidt rank four across that split, so the
  four-qubit register alone is maximally mixed on the code space, and a gate-model preparation holds D in two further
  qubits. Its r = 3 analog has a three-dimensional real factor D, which qubit hardware holds as a three-dimensional
  subspace of two qubits.
  No run is proposed.
- [I] The `OAI/AlgebraicTopology` library (augmented singular homology, Euler characteristics of open covers, homotopy
  spheres) is a lead for a homology diagnostic of zero-divisor loci, subject to the toolchain port above.

## Sweep

A catalogue search of the six PDFs for "quaternion", "octonion", "Cayley", "Clifford", "Sp(1)", "Spin(4)", "SU(2)" and
"SO(3)" on 9 December 2026 found three things:

- quaternionic structures and Clifford multiplication in the two monopole papers;
- "Cayley" only in "Cayley-Hamilton", in three of the four papers that use Khovanov homology (the detection, knotted
  two-sphere and connected-sum papers), and none in the gluing paper;
- no octonion or Cayley-Dickson algebra.
