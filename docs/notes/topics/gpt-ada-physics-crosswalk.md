# GPT-Ada physics preprints: decomposition and crosswalk to the Cayley-Dickson tower

Two preprints of December 2026, announced together by OpenAI on 2026-12-21, are decomposed here to their mechanisms,
and each candidate contact with this repository's work is tested or refuted. The same note records the verdicts of an
audit of the owner's ChatGPT archive for the keywords tulip, fold-merge and surreal. The exact checks are
[scripts/gpt_ada_crosswalk_checks.py](../../../scripts/gpt_ada_crosswalk_checks.py) with
[its test](../../../tests/scripts/test_gpt_ada_crosswalk_checks.py); predictions and outcomes are in
[docs/evidence/gpt-ada-crosswalk/](../../evidence/gpt-ada-crosswalk/results.md).

Tags: [E] computed by the check script, [T] proved here from cited results, [P] stated by the paper, [N] numerical
evidence, [R] settled by an existing record.

## Sources

| Work | Reading copy | Code |
|---|---|---|
| G. B. De Luca, E. Silverstein, G. Torroba, *A Frontier de Sitter model in M theory*, arXiv 2612.30255v1 (hep-th, 2026-12-18), 121 pp. | gororoba-documents-private, sha256 83f6742cf4aef68ac63431adcd73976d569bea1dfd206e77ef86a6284a504164, with a text-layer transcription | github.com/gbdl/ds-frontier at 17e778f (MIT), Lean 4.35.0 and Mathlib 56a00585 in `appendix-f/` |
| N. Craig, *Hamiltonian Formulation of Chiral Lattice Gauge Theories*, 224 pp. including the supplement, no arXiv record on 2026-12-21 | gororoba-documents-private, sha256 edc1017dc3439a2aac5f2e74d99513d01d2fcb70858bc2a075acf28f4df08caa, no license notice | none published |
| N. Craig, *A gauge-invariant measure for lattice chiral fermions*, arXiv 2610.09093v1 (hep-lat, 126 pp., CC-BY-4.0) | gororoba-documents-public, `physics/field-theory/2610.09093v1.pdf`, sha256 45c8d3eaecb57f220a444192220464af64f00e3a15cab1d50c4719f62e934382, with Marker + authors' LaTeX transcription | none published |
| A. Guevara, A. Lupsasca, D. Skinner, A. Strominger, K. Weil, *Single-minus gluon tree amplitudes are nonzero*, arXiv 2602.12176v2 (hep-th, public preprint) | public arXiv preprint; `gororoba-open` claim C-777 and `crates/gororoba_algebra/src/physics/amplitudes.rs` | `gororoba-open` `amplitudes.rs` |

Neither paper is in the openai/math repository at its 2026-12-19 head (25d68c071), which holds mathematics manuscripts.

## De Luca, Silverstein and Torroba: a two-tier three-term balance

Mechanism. The compactification is M theory on a seven-dimensional twisted torus with a Horava-Witten E8 wall and four
OM5 planes. Every term of the four-dimensional Einstein-frame potential is a power of the internal lengths, and both
stabilization tiers are the same +, -, + pattern in increasing inverse powers of one length. [P]

Tier one. Curvature of the twisted torus (positive), the negative OM5 tension and the flux the OM5 charge requires give

    A/L^9 - 2 sqrt(A B)/L^12 + B/L^15 = L^-7 (sqrt(A)/L - sqrt(B)/L^4)^2.

The coefficient of the middle term is fixed by the Bianchi identity (twist times flux equals total five-plane charge)
and by local supersymmetry (charge equals tension), so the tier is an exact square, the zero-energy edge of its own
window. [P][E]

Tier two. With (X, Y) = rho^(5/2) (Xbar, Ybar) for the two long lengths, the five short lengths proportional to rho and
the Einstein-frame factor exp(-sigma) proportional to rho^-10, the reference potential is

    V_ref / M_4^2 = A rho^-18 - B rho^-21 + C rho^-24.

The exponents follow from the scaling ansatz [E]: the flux threading both long directions scales as
rho^(-10 - 2(5 + 2)) = rho^-24; the two fluxes threading one long direction, rho^(-10 - 2(5/2 + 3)) = rho^-21; the
Casimir winding sum over the five short directions, sum |b_j|^-11 [P], rho^(-10 - 11) = rho^-21; the wall magnetic
flux, rho^(-10 - (1 + 2(5/2 + 1))) = rho^-18, with the length assignment of the paper [P], and the remainder of the
tier-one square, rho^-18. The spacing 3 between exponents is twice the excess 5/2 - 1 of a
long length over a short one. A is the remainder of tier one plus the E8 wall magnetic energy, B is the Casimir
density less two flux energies, C is the last flux.

Window. With x = rho^-3 the stationary points solve 6A - 7Bx + 8Cx^2 = 0, and V = rho^-18 (A - Bx + Cx^2), so a
positive local minimum exists exactly for 1/4 < A C / B^2 < 49/192 [P][E]: the lower end is the double root of the
value, the upper end the double root of the stationary quadratic. For equally spaced exponents p < q < r = 2q - p the
same two discriminants give 1/4 < A C / B^2 < q^2/(4 p r), a relative width (q - p)^2/(p r), here 9/432 = 1/48 [E].
Unequal spacing leaves no window in A C / B^2 alone: rho -> lambda rho multiplies A C / B^2 by lambda^(2q - p - r), so a
positive minimum at one ratio recurs at every ratio (witness: p, q, r = 1, 3, 4 and (A, B, C) = (10, 1000, 4500), ratio
9/200, positive local minimum near rho = 7.29) [E]. The narrowness is structural: an exponent gap
small against the exponents puts q^2/(p r) close to 1. The paper reports Lambda/M_4^2 of about 7e-35 at its flux choice
(N = 4, g_eff = 79966) [P], and ds-frontier's `reproduce.py` replays V/M_4^4 = 7.0188e-35 there on x86_64 [N]
(results, P3); the two numbers name one quantity, since Lambda = V/M_4^2. At that minimum A C / B^2 is 0.25108 with the shears set to zero and 0.25073 with the shears held at
their minimum values [N], 21 and 14 percent of the way from the zero-energy end of the window to its upper end; the
positive terms cancel against the negative one to one part in 456 at zero shear.

Casimir term. The Casimir energy enters as the negative middle term of tier two, computed from a winding sum on the
torus with antiperiodic fermions, a sourced quantity of the compact geometry. This contrasts with the
[Cataldo audit](casimir-wormhole-zpe-reconciliation.md), which derives consequences of an assumed metric with no
realizable source: the two notes share the Casimir sign and length scaling, not a mechanism.

E8 wall. ds-frontier's Lean appendix proves the wall periods, a joint flux congruence and the Chern-Simons
quantization of the bulk flux; its Python cross-check `appendix-f/check_root_traces.py`, run from a clone of the
repository on 2026-12-21, enumerates the 240 E8 roots and reports all 36 normalized trace entries equal,
Tr248/30 = Tr27/3, on the six Cartan directions of SU(3)^3 in E6 [E]. The Lean build of the appendix
exits 0 with 13 axiom reports of the three standard axioms (results, P3) [E]. The physical comparison in `compatible_wall` assumes the stated restriction laws [P]. gororoba-math's E8-bar is a germ-ideal stratum
of the A_5 Rees scripts and its "root exchange" is the substitution i -> -i, so the shared name marks no shared object;
this repository's Lie-E8 checks are the root splits of the
[archive note](chatgpt-archive-verified-results.md#e7-e8-algebra-amplification-2025-02-19).

## Craig: Kitaev-Wen pairing on a coarse rotor lattice

Mechanism. Fermion doubling (Nielsen-Ninomiya) forces a vectorlike lattice spectrum; the construction keeps the
microscopic content vectorlike and gaps the unwanted mirror partners with a pairing field that preserves the SU(5)
gauge symmetry. Following Wen's two-layer proposal, a ten-component unit vector specifies how sixteen Weyl fermions
pair. Its orientations live on a coarser lattice than the fermions; on the finer lattice the pairing interpolates
between neighboring orientations at fixed strength, which bounds the effect of spatial variation on the gap, and the
fermions change partners in the very transition that reorients the field. One realization proves a mirror gap at
sufficiently weak nonzero gauge coupling, uniformly in volume; the second estimates resolvable chiral gauge dynamics
on a 32^3 lattice at bare coupling 0.01. [P]

Register count. The register R' carries the sixteen SU(5) components 1 + 10 + 5 of a right-handed Weyl field whose
spinor indices the pairing contracts with J = i sigma_2: 32 complex modes, 64 Majorana components. The ten Hermitian
pairing matrices anticommute with the particle-hole sign tau_z and satisfy the Clifford relations [P], so eleven
anticommuting generators act on 64 real components. A quadratic Majorana Hamiltonian has a gap equal to |n| in every
orientation n exactly when its matrices form such a Clifford family, and the Hurwitz-Radon theorem caps the family on
R^m at rho(m) - 1 complex structures, with rho(64) - 1 = 11 [E]. The Kitaev-Wen register is therefore the smallest
real space that carries a uniform gap over the whole ten-dimensional orientation sphere together with tau_z.

## Companion Euclidean overlap measure and Klein-signature gluon amplitudes

Craig (arXiv 2610.09093v1, CC-BY-4.0) constructs a nonperturbative Euclidean lattice measure for SU(5) chiral fermions
in 10 + 5-bar (and the four Standard Model global quotients) using Neuberger's overlap operator
D = (1/a)(1 + gamma_5 sign H), H = gamma_5(a D_W - 1), eqs. (1)-(7) [P]. The check script
(`overlap_ginsparg_wilson_luscher`) verifies in exact 4D Euclidean Dirac matrix arithmetic that [E]:

- at all 16 Brillouin corners p_mu in {0, pi} (r = 1, a = 1), D vanishes at p = 0 and equals 2 I_4 at all 15 doubler
  corners;
- at generic momentum and on a nonzero-index Hermitian sign matrix sign(H) = diag(1, 1, 1, -1), D satisfies the
  Ginsparg-Wilson relation {gamma_5, D} = a D gamma_5 D, Luscher's modified chirality hat_gamma_5 = gamma_5(1 - a D) =
  -sign(H) satisfies hat_gamma_5^2 = I and gamma_5 D + D hat_gamma_5 = 0, the chiral projectors
  hat_P_- = (1 - hat_gamma_5)/2 and P_+ = (1 + gamma_5)/2 are idempotent with P_+ D = D hat_P_-, and the chiral
  Jacobian anomaly trace obeys Tr(gamma_5 + hat_gamma_5) = -a Tr(gamma_5 D) = -Tr(sign H) = 2 index(D) = -2 for
  index(D) = -1.

Structural contrast. Craig's Euclidean construction compares Luescher projectors hat_P_-[U^(n)] across refined lattice
spacings, relying on 10 + 5-bar cubic anomaly cancellation to make the measure current sum converge; it uses no
hypercomplex doubling. In the Hamiltonian Kitaev-Wen paper, by contrast, the 64-Majorana register count matches the
+1/-1 eigenspace halving 64 + 64 = 128 of the A_7 chain volume element `chain_volume_element()` (proved symbolically in
`gororoba-math:lean/GororobaMath/CayleyDickson/ChainVolumeHalving.lean`, `exists_sixtyFour_dim_clifford_eleven_submodule`).

Klein-signature spinors and R_1 single-minus gluon amplitudes (arXiv 2602.12176v2, Guevara, Lupsasca, Skinner,
Strominger and Weil). In (2,2) Klein signature, real spinors act through the split-quaternion algebra M_2(R) ~=
ParamTower(-1, +1) with determinant norm x_0^2 + x_1^2 - x_2^2 - x_3^2 [E]. In the half-collinear region R_1
(omega_1 < 0 < omega_2, ..., omega_n), eq. (39) evaluates the stripped single-minus tree amplitude to
A_n = 2^-(n-2) prod_{m=2}^{n-1} (sg_{m,m+1} + sg_{1,2..m}), cross-referenced in `gororoba-open` claim C-777.
`klein_spinor_r1_sign_imbalance` verifies exhaustively for n = 3..6 that A_n != 0 holds on exactly 2^(n-2) of 4^(n-2)
free sign assignments (exact zero-imbalance support) and matches the exact integer Berends-Giele recursion (eqs. 18-22)
across monotone nonzero and non-monotone vanishing R_1 kinematic configurations [E]. No Cayley-Dickson zero-divisor
obstruction enters eq. (39): the chambers are hyperplane arrangements cut by real 2-brackets [a b] = omega_a omega_b
(z_a - z_b).

## Contact with the Cayley-Dickson tower: norm-multiplicative subspaces

Result [E][N][T]. Left multiplication by a in A_n satisfies |a x| = |a| |x| for every x exactly when a is
alternative: L(conj a) = L(a)^T in every A_n, because each basis unit is alternative, e_i(e_i x) = -x, which by
linearity is the statement (the script checks L(e_i)^T = -L(e_i) and L(e_i)^2 = -I on every basis unit through A_8), so |a x|^2 = <x, conj(a)(a x)>, which equals |a|^2 |x|^2 for all x exactly when
conj(a)(a x) = (conj(a) a) x, the alternative law. The largest linear subspace of such elements has dimension 2^n for n <= 3 and n + 5 for n >= 3:

| n | dim A_n | rho(2^n) | largest norm-multiplicative subspace | basis spans attaining it |
|---|---|---|---|---|
| 3 | 8 | 8 | 8 | 1 |
| 4 | 16 | 9 | 9 | 2 |
| 5 | 32 | 10 | 10 | 4 |
| 6 | 64 | 12 | 11 | 8 |
| 7 | 128 | 16 | 12 | 16 |
| 8 | 256 | 17 | 13 | 32 |

- Construction: e_0..e_7 together with e_8, e_16, ..., e_(2^(n-1)); exact norm residuals vanish on four rational
  operands per level, and the imaginary units of the span pairwise anticommute as left multiplications. [E]
- Upper bound for basis spans: an exhaustive maximum-clique search over anticommuting imaginary basis units. [E]
- Upper bound for every linear subspace: the proof in
  [results.md](../../evidence/gpt-ada-crosswalk/results.md#p7-general-subspaces-of-a_6-confirmed-with-one-deviation)
  combines Moreno, *Alternative elements in the Cayley-Dickson algebras* (arXiv math/0404395, Proposition 3.1 and
  Theorem 3.3; doubling convention matched to cd_core in [the paper note](../papers/math-0404395.md)), with the
  rank-one lemma for 2 x m matrix spaces, giving V_(n+1) = max(V_n, 2) + 1 for the maximum V_n of a linear space of
  pure alternatives, from V_3 = 7. [T]
  At A_6 a gradient search for eleven anticommuting imaginary generators stays at defect 1 from forty starts while ten
  reach 1e-27, and the same search at A_5 attains nine and fails at ten. [N]

Consequences.
- Cayley-Dickson left multiplication attains the Hurwitz-Radon bound on the algebra's own space exactly for n <= 5
  (trivially for n <= 3, where the whole algebra is norm-multiplicative). A_5 hosts nine anticommuting complex
  structures on R^32 through left multiplication by the imaginary units of its ten-dimensional norm-multiplicative
  subspace; since Cl(0,9) is isomorphic to M_16(C), R^32 = C^16 is its irreducible module, so the family is the maximal
  uniform-gap family of a 32-Majorana register.
- Craig's register needs eleven on R^64; A_6 left multiplication carries ten, one short. A_7 carries eleven on R^128
  through its chain units e_1..e_7, e_8, e_16, e_32, e_64, and their volume element omega = L_1 ... L_11 satisfies
  omega^2 = I, commutes with every chain unit and has trace 0 [E]. Its +1 and -1 eigenspaces are two 64-dimensional
  subspaces fixed by the chain, so A_7 left multiplication, restricted to either half, carries the full eleven-generator
  Kitaev-Wen family on R^64, and the volume element of the product itself selects that half. In
  Cayley-Dickson terms, Craig's register is half of A_7 and is not A_6. The basis identities are kernel-checked [T]:
  `gororoba-math:lean/GororobaMath/CayleyDickson/ChainVolumeElement.lean` (commit `0efcf1ba2`, sha256
  `9932756b9ff315719ee9ff95056f64e0538cb82f80b38212860f79ee25141e69`) proves over every non-associative star ring that
  omega squares to the identity on each basis unit (`chainOmega_chainOmega_e`), sends no basis index to itself, hence a
  zero diagonal (`chainAct_index_ne`), and commutes with each chain unit on the basis (`e_mul_chainOmega_e`).
- At A_4 the span O + R e_8 gives eight anticommuting left multiplications on R^16, a Cl(0,8) action from the sedenion
  product itself. The persona-corpus note builds Cl(8) by doubling octonion left multiplication and records its failure
  on the 42 sedenion zero-divisor index pairs ([persona-corpus note](persona-corpus-verified-results.md)). Those 42 pairs
  are exactly the 105 - 63 index pairs whose left multiplications fail to anticommute [E]. The identity
  L(e_i + s e_j)^2 = -2 I + s {L_i, L_j} shows that such a pair gives non-alternative two-term elements. Exact
  determinants (modulo two primes, under the Hadamard bound 2^(dim/2)) show more: at A_4, A_5 and A_6, L(e_i + s e_j) is
  singular for both signs exactly when e_i and e_j fail to anticommute (84, 588 and 3036 singular elements; 126, 342 and
  870 invertible ones) [E]. The A_5 count agrees with the alternative two-term census of the
  [paper note](../papers/math-0404395.md).
- The deficit rho(2^n) - (n + 5) = 4a + 2^b - b - 5 for n = 4a + b is 0, 0, 0, 1, 4 for n = 3..7 and positive from
  n = 6 on: the zero-divisor geometry of the tower and the Clifford count separate from A_6.

Novelty bound. The alternativity criterion and the recursive form of alternative elements are Moreno's; the dimension
n + 5 of the largest linear subspace, its comparison with rho(2^n), and the count 2^(n-3) of largest basis spans were
not found in that paper or in arXiv and OpenAlex searches for Cayley-Dickson with Hurwitz-Radon, alternative elements,
Clifford anticommuting and norm multiplicative (2026-12-21). They are elementary consequences and may be folklore.

## ChatGPT archive: tulip, fold-merge and surreal

Sampling: the current-node branch of every conversation in the conversation files of the owner's ChatGPT data export
of 2026-10-27, 846 conversations with a keyword hit. A second, exploratory sweep (2026-12-21) covers the rest of the
export: the 42 Codex task files, the shared, group, library and feedback lists, the non-current branches of every
conversation, and the HTML rendering. The HTML rendering adds no text: each of its 46,010 keyword hits decodes to a
string of the conversation files. The Codex files use the words as identifiers or in passing, the library list names
uploaded files only, and the branches hold 1,673 hits in 135 conversations, 10 of those conversations outside the first sample; the
new claim classes from the branches and from one uploaded surreal audit are the last five rows below. The counting scripts and their output stay with the private export, so the
counts are a record [R] that the public tree cannot replay. After removing paragraphs that
recur in three or more conversations, 25, 150 and 120 conversations keep an assistant paragraph with mathematical
notation for the three keywords. The words became working vocabulary across unrelated software threads, so the
substantive content concentrates in about a dozen threads, those with the most assistant paragraphs carrying
notation, read below by their defining passages (thread titles stay private; dates give the month of the thread). Earlier distillations of the
same threads sit as manuscripts in gororoba-documents-private (Tulip, Surreal Quantum Kernel, the FoldMerge poster and
the surreal-noncommutative notes). Conversation text stays private; the table paraphrases each claim.

| Claim class (threads) | Verdict | Reason |
|---|---|---|
| Tulip's theory: quantum corrections to the Einstein tensor vanish as hbar -> 0 (2023-07, 2024-09) | no content beyond the correspondence principle | every quantization meets the limit; no action, regulator or observable is defined |
| Tulip's theory: finite quantum corrections to matter fields; Tree, Web, Fractal and Tulip of Thoughts in a quantum superposition | unsupported | no computation or definition to check |
| FoldMerge recursion F(K_n) = K_(n-1) + sum f_i K_(n-i), sum f_i = 1 (2025-02) | elementary | a convex averaging recursion; its fixed points are constant sequences |
| FoldMerge operator as a product of 26 + 28 + 10 kernels, stable by Banach's fixed-point theorem (2025-02) | unsupported | the kernels and the contraction constant are never defined |
| FoldMerge poster: conserved barycenter beta u + alpha v and decay (1 - alpha - beta)^n of disagreement | survives, elementary [E] | the left Perron vector of a two-state stochastic matrix; both coordinates tend to (beta u_0 + alpha v_0)/(alpha + beta) |
| FoldMerge kernel as homotopy transfer of an A-infinity structure from the sedenions to the octonions; m_3 = epsilon((ab)c - a(bc)) keeps a weak form of associativity (2025-02; gororoba-open registry narrative row) | fails [E] | with m_1 = 0 the n = 3 Stasheff relation forces m_2 to associate, and the octonion triple (e_1, e_2, e_4) does not; a zero-differential contraction would need i p = id on a 16-dimensional space through an 8-dimensional one; gororoba-open claim C-611 records the same obstruction as Refuted, kernel-checked in gororoba-math `rocq/open/theories/MinimalUncurvedObstruction.v` (sha256 94da87caa2e0225db895125a8e1451f9455fb555637454b93e4eb2980165cf53, gororoba-math f96667e23) |
| dim(A_n) = sum (-1)^i rank K_i(A_n) and dim(A_n) = -dim(A_(n-1)) by Bott periodicity (same thread) | fails | dim A_n = 2^n > 0; K-theory is not defined for the nonassociative A_n by that formula |
| Surreal algebras S(alpha) for fractional or negative alpha by inverse Cayley-Dickson recursion, and S_(n-1) = S_n tensor S_n^-1 (2025-02 and 2025-03) | unsupported | Cayley-Dickson halving exists only at dimensions 2^n; no product is defined at other alpha, and no inverse algebra S_n^-1 is defined |
| Hurwitz's theorem under a surreal extension (2025-02) | settled [R] | the surreal transfer audit of the work ledger: first-order laws of A_n over a real-closed field such as No add nothing beyond scalar extension; the valued (Hahn, Levi-Civita) tower is gororoba-math PR 161 |
| Functorial embedding of surreal noncommutative algebras into E8 with F(A x B) not F(A) x F(B) (2025-03) | unsupported | no functor is defined |
| Uploaded surreal Cayley-Dickson audit (2026-03): A_n(No) = No tensor_R A_n(R); division through the octonions; zero divisors (e_1 + e_10)(e_5 + e_14) = 0 and (e_3 + e_10)(e_6 - e_15) = 0 in the surreal sedenions | survives [E][R] | the structure constants are integers, so an exact product over Q settles each identity over every field of characteristic 0; both pairs vanish in the check script; the scalar-extension statement is the surreal transfer audit |
| Surreal numbers embedded in a separable rigged Hilbert space, a -> sum alpha_n \|n> + beta_n \|-n-1>, and a surreal Schrodinger theorem (branch, 2025-04) | fails | a separable Hilbert space has the cardinality of the continuum, so no injection exists from No, a proper class, or from any surreal subfield larger than the continuum |
| Surreal noncommutative gauge theory with a \* b = a b + (i theta/2){d a, d b} and a renormalization flow of surreal couplings (branch, 2025-03) | unsupported | the product is the first-order truncation of the Moyal product, associative only to order theta; the surreal field enters no formula |
| FoldMerge kernel as the nonlocal part of an eddy-viscosity closure, tau = -2 nu_t S + (2/3) k I + NL (branch, 2025-02) | elementary | the Boussinesq closure with an undefined nonlocal remainder |
| Tulip's theory extended by the loop-quantum-gravity area spectrum, the evaporation time 5120 pi G^2 m^3/(hbar c^4) and Lotka-Volterra competition (branches, 2023-07 and 2024-10) | no Tulip content | each formula is the standard one, quoted; no coupling to a Tulip construct is defined |

## Settled items

The [record](../../evidence/gpt-ada-crosswalk/results.md) holds the proofs and cites the Lean files by path, sha256 and
commit:

- The largest linear norm-multiplicative subspace of A_n has dimension n + 5 for every n >= 3 (P7) [T], proved in Lean.
- The number of basis spans of the largest dimension is 2^(n-3) for every n >= 3 (P7, step 7) [T], proved in Lean.
- L(e_i + s e_j) for distinct imaginary units is singular exactly at non-anticommuting pairs for every n and both signs
  (P7, step 8) [T], proved in Lean.
- No uncurved A-infinity structure on O, ungraded or graded by Z or Z/2, has the octonion product as m_2, whatever its
  m_1 (P5) [T]. The gororoba-open registry refutes the FoldMerge candidate of RPT-035 in C-611, on the sedenions, and
  C-1804, on O with m_1 = 0; a transfer that changes m_2 is another product and leaves that candidate.
