# Identifiability paper: outline

Working title: *Identical real annihilator geometry in nonisomorphic Cayley-Dickson mutations*.

This outline orders the claims of a paper on what the zero-divisor atlas of A_5 (the 32-dimensional
Cayley-Dickson algebra) determines about the multiplication that produced it. Each claim cites a row of the claim
ledger ([the findings ledger](../evidence/a5-exceptional-fibers/README.md), ids `A5-nnn`) or a Lean declaration of
gororoba-math `lean/GororobaMath/CayleyDickson/ScalarMutation.lean` (sha256
`04d414bb707ef9659484031aba3765bce931ff7a2d8713cd5da74420016658df` at gororoba-math commit
`2ea0758909e2f58125ac35516b1117504074b6da`, namespace `CayleyDickson.Tower`). A sentence without a citation is
marked `hypothesis:` or `open:`.

## Thesis

The atlas classifies annihilator geometry and does not identify the product. A one-parameter family of pairwise
nonisomorphic algebras shares every real zero-product pair and every left and right kernel with A_5, so every
statement of the atlas about real kernels holds verbatim in each of them. One calibrated metric observable beside the
atlas separates the family, and a second premise (definiteness) bounds how far that separation extends.

## 1. Setting and conventions

- The product specification is `gororoba_quantum/cd_core.py`; the scalar mutation is
  x *_t y = (xy + yx)/2 + t (xy - yx)/2, with B_1 = A_5 (A5-684).
- Convention trap to state once: the Lean `mutMul t x y = (1 + t) (x y) + (1 - t) (y x)` is twice that product
  (`mutMul_one`). Every trace formula in the paper names which normalization it uses.
- Coefficient fields: real statements over ordered domains or Q; complex-kernel statements over Q(i); two prime
  fields (32009, 32029) where a row says so.
- The definite twists x <>_Q y = (xy + yx)/2 + Q((xy - yx)/2), Q symmetric definite on the pure subspace, are the
  wider comparison family (A5-690); B_t is Q = t I.

## 2. What the atlas recovers

- The strata by nullity and their real kernels, which are the objects every row of the incidence table
  ([incidences.tsv](../evidence/a5-exceptional-fibers/incidences.tsv)) describes; the status by layer is in
  [a5-exceptional-fiber-status.md](../notes/topics/a5-exceptional-fiber-status.md).
- Limits of kernels along real arcs at a boundary orbit, where a row proves them (A5-741 for W8 -> N-).
- Within the scalar family, the atlas together with one calibrated Gram trace recovers abs(t) (A5-688), and within
  the definite twists the Gram form recovers Q^2 (A5-729, A5-735). Section 4 states the premises.

## 3. What the atlas cannot recover

Each item is a structure that A_5 and every B_t with t != 0 share.

1. Real zero-product pairs and left and right kernels as subspaces (A5-684; `mutMul_eq_zero_iff`).
2. Complex nullities of pure operands, with kernels moved by the real-coordinate scaling D_t (A5-685;
   `mutMul_eq_zero_iff_mul_scaleRe_inv`).
3. Compression pencils on kernel frames up to the scalar t, hence their commutants and generated Lie and
   associative algebras (A5-686; `dot_mutMul_of_re_eq_zero`).
4. Second-order forms and their correspondence with line nullities (A5-693).
5. The derivation algebra g_2 (A5-695).
6. Nonisomorphism: B_s and B_t are isomorphic exactly when s^2 = t^2 (A5-687; `exists_mutMul_equiv_iff`,
   `sq_eq_sq_of_mutMul_equiv`, `star_mutMul`).

Beyond the scalar family:

7. Every symmetric definite twist keeps the real zero products, a 496-parameter family (A5-690).
8. The bilinear maps that vanish on every real zero pair are known: the zero tensors span dimension 868 (A5-692).
   This counts maps that vanish on the span and classifies no product.
9. A sufficient skew-twist condition yields only the scalars (A5-691); it is a statement about one construction,
   not about all products with this geometry.

open: which members of the wider families have no further real zero pairs, and the admissible class in which A_5
is characterized up to a stated equivalence.

## 4. Observables that distinguish the retained controls

| Observable | Separates | Row | Limit |
|---|---|---|---|
| Unit Gram trace 2 + 30 t^2 | B_t by abs(t) | A5-688; `sum_dot_mutMul_e_self` | needs one calibrated scale |
| Gram form h_Q | definite twists by Q^2; isotropy exactly at B_t | A5-729, A5-735 | sign of Q lost; an indefinite involution is isotropic |
| Scalar-referenced projections p_0, p_+- of e_a <>_Q (e_a + e_b) | the signed entries of Q, including the Gram-blind pair (I, qind), qind being I with -1 on e_10 | A5-755 | sign holds in the labeled basis, not up to isomorphism; no circuit designed |
| J on the fixed pair (e_1, e_2) | B_t from every non-scalar definite twist | A5-736 | operator-trace invariant, no circuit designed |
| Pair moments of two units | some twists on single pairs, others only across pairs | A5-730 | property of the twist, not of the family |
| Nullity of the non-pure 1 + (i/q) e_1 | B_t by t^2 | A5-685, A5-720 | complex scalars |
| Mod-p nullity of 1 + (c/q) e_1 | B_s pairwise up to s^2 | A5-689 | two primes |
| Basis associator (t^2 - 1) e_2 | t^2 | A5-720 | compares two multiplication paths |
| Kernel orientation t e_0 + i e_3 | abs(t) | A5-723 | preparation must stay separate from the operator |
| Heralded perpendicular share t^2 / (1 + t^2) | abs(t) | A5-725 | additive offsets survive a label swap |

Controls that the paper keeps beside these:

- A principal isotope with moved annihilators that is not quadratic and is isomorphic to no B_t (A5-694).
- The twin control for an independent reproduction: two scalar twists with one kernel graph and different Gram
  traces (A5-684 with A5-688), and conjugation B_t -> B_(-t) as the isomorphism control (A5-687).

## 5. Consequence for hardware readouts

- Every pure-complex nullity is the same in every B_t, so no repetition of the retained complex kernel map at any
  precision separates A_5 from its mutations (A5-688, A5-720); the retained Garnet reading stays what its row says
  (A5-669).
- The observables of section 4 that a device could read are continuous or non-pure; the successor design is a
  proposal ([record](../evidence/a5-scalar-mutation-identifiability/README.md)), and no job follows from this paper.
- The held-out projection benchmark
  ([note](../notes/topics/projection-identifiability-benchmark.md)) tests inference from incomplete observations in
  exact arithmetic; the paper cites it as the method check for "which observation distinguishes which hypothesis".

## 6. Statements the paper keeps separate

- **The global-atlas theorem.** The registry claim `dimension32-global-topology` is open. The retained-slice
  computations, the real-limit proofs and the identification of slice maps are reported at their ledger status; no
  incidence has a machine-checked fiber theorem, and the slice identifications that rest on a germ hypothesis say
  so. The identifiability results of sections 3 and 4 depend on none of it.
- **Physical spacetime.** A_5 gives a method to reason about what an observation distinguishes and no map from its
  basis vectors to spacetime coordinates (scope boundary of the benchmark note).
- **The Cataldo wormhole comparison.** The general-omega ledger and stability record
  ([note](../notes/topics/casimir-wormhole-zpe-reconciliation.md)) and the Lean identities of gororoba-math
  `lean/GororobaMath/Relativity/CataldoWormholeMass.lean` are a separate mathematical comparison. They supply no
  A_5-to-spacetime map and appear, if at all, as a remark.

## 7. Position in the literature

- Zero divisors and annihilators of Cayley-Dickson algebras: Moreno; Biss, Dugger and Isaksen (Lemma 9.5 enters
  A5-692); Biss, Christensen, Dugger and Isaksen on eigenspaces; Cawagas on sedenion zero divisors.
- Mutations and isotopes of nonassociative algebras as the classical source of the family B_t.
- open: a priority search for the nonidentifiability statement. The paper claims what its rows and Lean theorems
  prove and states the search performed.

## 8. Order of work

1. Fix the normalization table of section 1 and the theorem list of section 3 with their Lean names.
2. Write section 4 from the retained records, one paragraph per row of the table, each with its rejecting control.
3. Independent reproduction of the common corpus in gororoba-open (signed products, exact kernel ranks, the twin
   control) and its comparison record.
4. Draft; then the review order of the workspace guide.
