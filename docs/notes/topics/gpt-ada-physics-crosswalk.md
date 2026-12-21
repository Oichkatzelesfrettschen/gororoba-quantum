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
| G. B. De Luca, E. Silverstein, G. Torroba, *A Frontier de Sitter model in M theory*, arXiv 2612.30255v1 (hep-th, 2026-12-18), 121 pp. | gororoba-documents-private `physics/quantum-gravity-and-holography/2612.30255v1.pdf`, sha256 83f6742c...a504164, with a text-layer transcription | github.com/gbdl/ds-frontier at 17e778f (MIT), Lean 4.35.0 and Mathlib 56a00585 in `appendix-f/` |
| N. Craig, *Hamiltonian Formulation of Chiral Lattice Gauge Theories*, 224 pp. including the supplement, no arXiv record on 2026-12-21 | gororoba-documents-private `physics/field-theory/craig_2026_hamiltonian_formulation_chiral_lattice_gauge_theories.pdf`, sha256 edc1017d...df08caa, no license notice | none published |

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
Casimir winding sum over the five short directions, sum |b_j|^-11, rho^(-10 - 11) = rho^-21; the wall magnetic flux
and the remainder of the tier-one square, rho^-18. The spacing 3 between exponents is twice the excess 5/2 - 1 of a
long length over a short one. A is the remainder of tier one plus the E8 wall magnetic energy, B is the Casimir
density less two flux energies, C is the last flux.

Window. With x = rho^-3 the stationary points solve 6A - 7Bx + 8Cx^2 = 0, and a positive local minimum exists exactly
for 1/4 < A C / B^2 < 49/192 [P][E]. For exponents p < q < r the upper endpoint is q^2/(4 p r) and the relative width
of the window is (q^2 - p r)/(p r), here 9/432 = 1/48 [E]. The narrowness is structural: equally spaced exponents
put q^2/(p r) = 441/432 within 2.1 percent of 1. The paper reports Lambda/M_4^2 of about 7e-35 at its flux choice
(N = 4, g_eff = 79966) [P]; the numerical value of A C / B^2 there is not recomputed here (ds-frontier
`python reproduce.py --paper main.tex`, not run, recorded in the results).

Casimir term. The Casimir energy enters as the negative middle term of tier two, computed from a winding sum on the
torus with antiperiodic fermions, a sourced quantity of the compact geometry. This contrasts with the
[Cataldo audit](casimir-wormhole-zpe-reconciliation.md), which derives consequences of an assumed metric with no
realizable source: the two notes share the Casimir sign and length scaling, not a mechanism.

E8 wall. ds-frontier's Lean appendix proves the wall periods, a joint flux congruence and the Chern-Simons
quantization of the bulk flux; its Python cross-check enumerates the 240 E8 roots and reports all 36 normalized trace
entries equal, Tr248/30 = Tr27/3, on the six Cartan directions of SU(3)^3 in E6 [E, run 2026-12-21]. The physical
comparison in `compatible_wall` assumes the stated restriction laws [P]. gororoba-math's E8-bar is a germ-ideal stratum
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

## Contact with the Cayley-Dickson tower: norm-multiplicative subspaces

Result [E][N][T]. Left multiplication by a in A_n satisfies |a x| = |a| |x| for every x exactly when a is
alternative. The largest linear subspace of such elements has dimension 2^n for n <= 3 and n + 5 for n >= 3:

| n | dim A_n | rho(2^n) | largest norm-multiplicative subspace | basis spans attaining it |
|---|---|---|---|---|
| 3 | 8 | 8 | 8 | 1 |
| 4 | 16 | 9 | 9 | 2 |
| 5 | 32 | 10 | 10 | 4 |
| 6 | 64 | 12 | 11 | 8 |
| 7 | 128 | 16 | 12 | 16 |

- Construction: e_0..e_7 together with e_8, e_16, ..., e_(2^(n-1)); exact norm residuals vanish on rational operands,
  and the imaginary units of the span pairwise anticommute as left multiplications. [E]
- Upper bound for basis spans: an exhaustive maximum-clique search over anticommuting imaginary basis units. [E]
- Upper bound for every linear subspace: Moreno, *Alternative elements in the Cayley-Dickson algebras*
  (arXiv math/0404395), Proposition 3.1 and Theorem 3.3, give the pure alternative elements of A_(n+1) as
  (r a, t a) + s e_(2^n) with a pure alternative in A_n; a linear space of pairs with dependent halves is a space of
  rank-one 2 x 2^n matrices, so the maximum V_n of pure alternatives obeys V_(n+1) = max(V_n, 2) + 1 from V_3 = 7. [T]
  At A_6 a gradient search for eleven anticommuting imaginary generators stays at defect 1 from twelve starts while ten
  reach 1e-27, and the same search at A_5 attains nine and fails at ten. [N]

Consequences.
- The Hurwitz-Radon bound is attained inside Cayley-Dickson left multiplication exactly at A_3, A_4 and A_5. A_5 hosts
  nine anticommuting complex structures on R^32 through left multiplication by imaginary units of its ten-dimensional
  norm-multiplicative subspace, an irreducible Cl(0,9) module: the maximal uniform-gap family of a 32-Majorana register.
- Craig's register needs eleven on R^64; A_6 left multiplication carries ten, one short, and no Cayley-Dickson algebra
  reaches the Kitaev-Wen family through left multiplication. The pairing matrices are Clifford, not Cayley-Dickson.
- At A_4 the span O + R e_8 gives eight anticommuting left multiplications on R^16, a Cl(0,8) action from the sedenion
  product itself. The persona-corpus note builds Cl(8) by doubling octonion left multiplication and records its failure
  on the 42 sedenion zero-divisor index pairs ([persona-corpus note](persona-corpus-verified-results.md)). Those 42 pairs
  are exactly the 105 - 63 index pairs whose left multiplications fail to anticommute [E]: since
  L(e_i + s e_j)^2 = -2 I + s {L_i, L_j}, a non-anticommuting pair is a non-alternative two-term element, and at A_4
  every such element is a zero divisor.
- The deficit rho(2^n) - (n + 5) is 0, 0, 0, 1, 4 for n = 3..7 and grows as 8a + 2^b - n - 5: the zero-divisor geometry of
  the tower and the Clifford count separate from A_6 on.

Novelty bound. The alternativity criterion and the recursive form of alternative elements are Moreno's; the dimension
n + 5 of the largest linear subspace, its comparison with rho(2^n), and the count 2^(n-3) of maximal basis spans were
not found in that paper or in arXiv and OpenAlex searches for Cayley-Dickson with Hurwitz-Radon, alternative elements,
Clifford anticommuting and norm multiplicative (2026-12-21). They are elementary consequences and may be folklore.

## ChatGPT archive: tulip, fold-merge and surreal

Sampling: the current-node branch of every conversation in `conversations-*.json` of the 2026-10-27 export
(`~/chatgpt-backup`, extracted from `~/Documents/chatgpt-full-history.zip`), 846 conversations with a keyword hit; the
`codex-*.json` files, `shared_conversations.json` and `chat.html` were not searched. After removing paragraphs that
recur in three or more conversations, 25, 150 and 120 conversations keep an assistant paragraph with mathematical
notation for the three keywords. The words became working vocabulary across unrelated software threads, so the
substantive content concentrates in a dozen threads, read below by their defining passages. Earlier distillations of the
same threads sit in gororoba-documents-private `user_documentation/manuscripts/` (the Tulip, Surreal Quantum Kernel,
FoldMerge poster and surreal-noncommutative manuscripts). Conversation text stays private.

| Claim class (threads) | Verdict | Reason |
|---|---|---|
| Tulip's theory: quantum corrections to the Einstein tensor vanish as hbar -> 0 ("Quantum Gravity Adventure", 2023-07; "Mathematical Summary of Tulip Theory", 2024-09) | no content beyond the correspondence principle | every quantization meets the limit; no action, regulator or observable is defined |
| Tulip's theory: finite quantum corrections to matter fields; Tree, Web, Fractal and Tulip of Thoughts in a quantum superposition | unsupported | no computation or definition to check |
| FoldMerge recursion F(K_n) = K_(n-1) + sum f_i K_(n-i), sum f_i = 1 ("EXPANDED SUPERFORCE", 2025-02) | elementary | a convex averaging recursion; its fixed points are constant sequences |
| FoldMerge operator as a product of 26 + 28 + 10 kernels, stable by Banach's fixed-point theorem ("UMSF Framework Review", 2025-02) | unsupported | the kernels and the contraction constant are never defined |
| FoldMerge poster: conserved barycenter beta u + alpha v and decay (1 - alpha - beta)^n of disagreement | survives, elementary [E] | the left Perron vector of a two-state stochastic matrix |
| FoldMerge kernel as homotopy transfer of an A-infinity structure from the sedenions to the octonions; m_3 = epsilon((ab)c - a(bc)) "retains weak associativity" ("Inverse Cayley-Dickson Framework", 2025-02; gororoba-open registry narrative row) | fails [E] | with m_1 = 0 the n = 3 Stasheff relation forces m_2 to associate, and the octonion triple (e_1, e_2, e_4) does not; a zero-differential contraction would need i p = id on a 16-dimensional space through an 8-dimensional one |
| dim(A_n) = sum (-1)^i rank K_i(A_n) and dim(A_n) = -dim(A_(n-1)) by Bott periodicity (same thread) | fails | dim A_n = 2^n > 0; K-theory is not defined for the nonassociative A_n by that formula |
| Surreal algebras S(alpha) for fractional or negative alpha by inverse Cayley-Dickson recursion ("Surreal Tensor Holography Framework", 2025-03) | unsupported | Cayley-Dickson halving exists only at dimensions 2^n; no product is defined at other alpha |
| Hurwitz's theorem under a surreal extension ("Unified Algebraic Structures", 2025-02) | settled [R] | MATH-260: first-order laws of A_n over a real-closed field such as No add nothing beyond scalar extension; the valued (Hahn, Levi-Civita) tower is gororoba-math PR 161 |
| Functorial embedding of surreal noncommutative algebras into E8 with F(A x B) not F(A) x F(B) ("Surreal Algebras Framework", 2025-03) | unsupported | no functor is defined |

## Open items

Pool rows in gororoba-infrastructure `handoff/pool/`: MATH-421 (this crosswalk and its record), PROOF-289 (Lean
statement of the norm-multiplicative subspace bound, beside PROOF-249), MATH-422 (ds-frontier coefficient replay),
MATH-423 (archive search of `codex-*.json`, `shared_conversations.json` and `chat.html`), MATH-424 (the refuted
FoldMerge transfer row of gororoba-open's registry through its mutation workflow), DOC-166 (transcription lint and
verification of the two filed preprints).
