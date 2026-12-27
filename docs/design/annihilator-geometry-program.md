# Annihilator geometry program: derive algorithms from the algebra's structure

Owner direction of 2026-11-28 (PST): derive algorithms from the actual structural properties of the Cayley-Dickson
algebras, and use quantum processors to read compositions, interference, transport and higher-order relations that the
existing rank classification does not expose. Reverse the usual problem at every step: specify the desired annihilator
geometry first, then solve for the algebra elements that realize it, and admit a result only after its rank and
geometry are checked exactly.

## Conventions

- The algebra is `cd_core` (`e_p e_q = cd_sign(dim, p, q) e_(p XOR q)`), real coefficients, Euclidean form on the
  basis. The annihilator of `a` is the right kernel `ker L_a = {v : a v = 0}`; the left kernel `ker R_a` is named
  where used.
- A subspace `K` is *realizable* when some `a` has `ker L_a = K` exactly; *contained* when `K` lies inside some
  `ker L_a`. Because `a v` is bilinear, the set `A(K) = {a : a v = 0 for every v in K}` is the intersection of the
  kernels of `R_v` over a basis of `K`, a linear subspace computable exactly.
- Every number in this note is computed (exact rationals or a finite field, named), measured (backend named) or a
  hypothesis with its falsifier.

## Algorithms (owner list, kept verbatim in intent)

| Id | Algorithm | Mechanism and objective |
|---|---|---|
| G1 | Inverse annihilator synthesis | specify a kernel geometry, solve the linear system A(K), admit after exact rank and geometry checks |
| G2 | Restricted synthesis | cheapest operation that agrees with a target transformation on an admitted subspace only |
| G3 | Lossless bridge search | shortest information-preserving transformation between distinct, possibly orthogonal annihilators |
| G4 | Routing through higher nullity | pass through an intermediate higher-nullity sector when a direct bridge is impossible or costly |
| G5 | Path interferometry | distinguish approaches to one singular point by coherent return amplitudes |
| G6 | Latent Clifford discovery | find anticommuting logical generators inside rank-stratum projectors |
| G7 | Spectral collapse | rates, multiplicities and ordering of collapse near singular loci |
| G8 | Word shortening | short equivalent words in non-associatively generated multiplication operators |
| G9 | Equal-local, distinct-global paths | identical transition probabilities, different return amplitudes |
| G10 | Higher-order compatibility | constraints invisible to first-order tangent and kernel analysis |
| G11 | Doubling invariants | which invariants survive doubling, which arise only from inter-component coupling |
| G12 | Discriminating experiment choice | pick the symbolic calculation or hardware run by its power to separate competing hypotheses |
| G13 | Rewriting inference | compact rewriting systems and identities from word spectra and circuit outcomes |
| G14 | Large-annihilator encodings | cheaper encodings, protected sectors or gates inside larger annihilators |
| G15 | Ordered relations | relations that pairwise overlaps and spectra cannot reconstruct (Bargmann invariants) |
| G16 | Adversarial compression | compress a circuit, build states outside its admitted domain, refine circuit or preconditions |

## Questions (open; each becomes a ledger row when a computation settles it)

Kernels and synthesis: which kernels can be specified arbitrarily and realized; which subspaces never occur as
annihilators; can distinct elements share every observable signature; smallest generating set of the attainable
transport operators; which associators act only on selected annihilator sectors; does the atlas hold unidentified complex
or quaternionic structures; which logical structures appear only past a rank threshold; are geometrically distinct strata
computationally equivalent.

Transport and holonomy: can two orthogonal annihilators communicate without leakage; can every pair connect through a
finite chain of lossless bridges; does a higher-dimensional sector give a cheaper route; can two paths share all pairwise
overlaps yet differ in higher-order invariants; which closed loops carry nontrivial holonomy, and do different loops give
noncommuting holonomies; which topological invariants survive doubling; can larger strata be rebuilt from their limiting
annihilators; what obstructs a globally continuous representative of a projector family.

Compilation: shortest circuit that realizes an operator only on its kernel; when a dense multiplication operator becomes a
sparse Pauli operator after projection; which signed permutations reduce to affine Boolean phases on selected sectors;
recursive evaluation without full matrices; the transition network as a compilation graph; distinct circuits with
identical logical action; whether extra intermediate dimensions cut ancilla cost; which constraints give polynomial cost.

Logic and hardware: can annihilator structure supply logical gates; which sectors hold useful non-Clifford operations; can
rank-changing operations act as measurements; can a QPU separate hypotheses that agree under classical low-order
observation; can noise expose differences in operator sensitivity; which degeneracies are robust; can hardware estimate
high-order contractions faster than tensor networks; can outcomes guide a simpler exact identity; what makes a failure
informative rather than a failed acquisition.

The first questions under computation: can two annihilators with zero overlap be joined by an exact information-preserving
algebra operation; is there a shared 8-dimensional annihilator whose 4-dimensional sub-annihilators form the six endpoints
of a Clifford Cl(3,0) structure; does every point of the resulting projector sphere arise as an actual A_5 annihilator;
do nullity 12 and 16 give other signatures.

## First computation (2026-11-28, exact rationals, scratch, unretained)

At y0 = e_1 + e_10 (nullity 8, the W8 point of [A5 nullity transitions](../evidence/a5-nullity-transitions/README.md),
statement 8), with predictions written before the run:

- 36 signed two-term directions w give nullity 4 with kernel inside K8 = ker L_y0, constant along y0 + s w; they span six
  planes in three orthogonal pairs (0, 1), (2, 3), (4, 5). The generators take one plane from each pair, E_1, E_2, E_3 =
  2 P_k - P_K8 for planes 0, 2, 4 (as `ann_geom.py` builds them); each complement gives -E_k, since P_b = P_K8 - P_a. These
  three anticommute, square to P_K8 and are traceless: Cl(3,0) on K8, with n.E = n_1 E_1 + n_2 E_2 + n_3 E_3 below.
- Lossless bridges: for every ordered pair of the six planes, including the orthogonal pairs, the w with L_w A inside B
  form a space whose dimension follows the source plane A: 14 when A is plane 0 or 1 (the E_1 pair), 8 when A is one of
  planes 2 to 5. A generic such w maps A onto B with rank 4 and a Gram
  equal to a scalar multiple of A's: an isometry up to scale. Hypothesis to settle: whether every bridge in the space is
  isometric, and whether a bridge restricts to a Clifford generator.
- Inverse synthesis: each of the six planes is realizable (a generic element of A(K) has kernel exactly K); a fixed
  generic rational 4-plane of K8 is not (A(K) has dimension 4 and its generic kernel is all of K8). Five rational points
  n of the sphere give planes (P_K8 + n.E)/2, each realizable; dim A(K) is 12 at n = (1, 0, 0) and 6 at the other four,
  so the E_1 axis is distinguished. Open: a symbolic proof over the whole sphere.

## Standing limits

- A stabilizer-compatible shortcut is classically simulable; an experiment is not hard because its algebra is exotic. The
  frontier is structure whose restricted operator complexity stays large after classical compression.
- Three pairwise anticommuting orthogonal reflections of an 8-dimensional space give signature (3,0), six rank-4
  projectors and a complex structure automatically; the content lies in which projectors are exact annihilators, the
  largest realizable anticommuting family, and whether the generators are restrictions of algebra operators rather than of
  known symmetries (the A5-254 Klein matrices, the (Z/2)^5 sign characters, the G_2 derivations).
- A statement such as "the bridge is the identity in logical frames" depends on the frames; frame-free invariants
  (holonomy classes, Bargmann traces) carry the claim.
- Hardware serves a scientific purpose: replicated small experiments on disjoint Heron patches, with the deciding
  observables preregistered, numerator and denominator measured separately, the +, -, -, + arms and a null arm
  (docs/notes/algebra_circuit_rules.md#hardware-probes), and a power calculation at routed-CZ visibility before any case.

## Pipeline

Generate candidates (kernels, identities, paths, symmetries, logical operations); falsify cheaply (exact arithmetic,
finite fields, SAT and SMT, elimination, automorphisms, adversarial samples); build competing algorithms (recursive
multiplication, restricted synthesis, stabilizer reductions, tensor networks, quantum-native transformations); execute
classically and on hardware; reconstruct structure and test competing explanations; promote surviving identities to exact
certificates and formal proofs (gororoba-math: Lean, Rocq, Agda; z3 for decision procedures).

## From algebra specification to an executable probe

The multiplication sign and XOR destination in `cd_core` define the basis encoding. A fixed operand gives a signed
permutation of data labels. Two selected operands give the existing SELECT linear combination, and four operands on
an affine two-flat give the existing four-term block on two data and two selector qubits. The domain and range use
different coset labels. An unknown operand in a quantum register requires a reversible sign calculation on both
registers. These are three distinct interfaces with different width, routing and verification costs.

The [research registry](../state/research_state.json) separates exact certificates, circuit conformance, emulator
controls and device inferences. At research baseline `48a89cea0`, its 670 acquisition identifiers partition into
81 IBM, 69 IQM, 182 Quandela and 338 Quantum Inspire entries, across 170 families. A registry row names a run;
one run can include several jobs or an emulator. The 348 registered claims have separate evidence classes.
The [routing table](../notes/machine-routing.md) selects the execution substrate. A provider case owns its
parameters, approval, compilation and acquisition. Raw detector records, readout correction and decision rules
remain bound to that case.

A sign programmed into an Ascella mesh describes that experiment. A coherent sign calculation proposes a different
instrument. The QRNG supplies forms to the finite-field ladder; a coherent query supplies neither an exact finite-field
rank algorithm nor a proof of complexity advantage. The existing W8 planes supply controls for the Clifford
description; realizability and lossless bridges remain geometry questions even at a stabilizer endpoint.

### Acceptance before device allocation

| Item | Question and discriminating check |
|---|---|
| Sign and associator | Compare signed basis action, including restored labels, with both bracketings from `cd_core`. Associativity makes every quaternion triple bright in the return experiment. An octonion triple with opposite bracket signs tests the other outcome. Count one two-register sign query separately from the four queries and three registers of an associator. |
| Weighted attachment | Extract the selector-zero operator at arbitrary positive weight on each of eight cosets. Compare its four columns with independent rows and columns of the full matrix, including the fourth coefficient's sign. Track a fixed kernel vector and its first-order correction separately. |
| Pauli structure | Derive the rational kernel projector and check signed Pauli traces in the declared qubit encoding. Check whether its normalized projector is a convex mixture of stabilizer states before using magic as an endpoint. Test each representative before extending a result along an orbit. |
| Circuit compression | Compare full bound operators for both orientations, the sign mutation and null arms. The routed count depends on compiler, input, coupling graph, placement and seed. Hardware visibility requires a matched acquisition. |
| Fleet comparison | Give each proposed device observable its classical prediction, mutation, noise floor, shot denominator, placement and failure decision. A hardware case takes a separate approval. |

The [merged retention disposition](../archive/reviews/complex-map-shared-visibility/justifications.md) records the
bound-argument, manifest-digest and twirled-shot fixes. Its ledger counts 180,224 physical shots in the twirled job.
The [coset readout](../../results/live/PATHION_KERNEL_MAP_FINDINGS.md) distinguishes sign-fixed nullity contributions
from informative measurements. At dimensions 64 and 128, six of eight and twelve of sixteen blocks respectively
account for 24 and 48 units of the predicted nullity.

### Coherent signs and bracket order

Write the current top bits as u and v and the lower parts as p' and q'. The four branches of
[cd_sign](../../gororoba_quantum/cd_core.py) contribute the sign bit
`u AND (v XOR (q' != 0))`. When v is one the next call exchanges the lower parts. The original early exit at
u = v = 1 and q' = 0 has the same sign as continuing on (0,p'), since the identity basis unit has a positive
left product on every label. This gives an induction on the index width. Reversing the conditional permutations
restores both registers. At the last two-bit level the only remaining phase is CZ on the two low bits, symmetric
under exchange. Omitting that level's pair of controlled swaps preserves the whole operator.

The [sign and associator builders](../../gororoba_quantum/coherent_cd_sign.py) use 2n and 3n logical qubits.
At each level the sign uses a CZ, a lower-part nonzero test and at most m controlled swaps in each direction.
Counting Fredkin gates and the control width of each multi-controlled phase gives quadratic size. A linear-size
ancilla-free multi-controlled-X synthesis on an all-to-all one- and two-qubit basis gives the same asymptotic
bound in that basis. A restricted gate alphabet, fault-tolerant rotation synthesis and physical routing each need
their own cost model. Dropping the inverse swaps generally changes labels.

The four sign queries in the associator compute
`s(p,q)s(p XOR q,r)s(q,r)s(p,q XOR r)`. Two XOR computations and their inverses supply the intermediate labels.
Hadamards before and after the phase turn its mean into the amplitude of the all-zero outcome. On uniform quaternion
triples this probability is 1. On octonion triples 168 of 512 have opposite bracket signs, giving (11/32)^2.
A basis input alone conceals its global phase. Fixed imaginary rows have Boolean degrees 1, 1, 2, 3, 4 and 5
across A1 through A6. The joint sign on both input registers has degrees 2, 2, 3, 4, 5 and 6. A fixed octonion
left unit acts as a Clifford operator; a coherent octonion sign query already contains a cubic phase.
The [exact record](../evidence/annihilator-geometry/kernel-probes.json) gives every fixed row in that finite range.

The sign recursion has published antecedents. The [convention check](../evidence/albuquerque-majid-convention/README.md)
identifies the transposed Albuquerque–Majid cochain. The [associator census](../notes/topics/cd_associator_defect_census.md)
gives (D-2)(D-4)(D+6)/2 opposite-sign triples among D³ labels at D=2^n, n≥1. Substitution gives the uniform
return probability [(28D-48)/D³]². It falls as D^-4. The circuit computes a coherent query; the exact closed form
already predicts this global statistic in constant arithmetic work. A larger-device proposal needs a sector-resolved
observable or interference arm whose signal survives at the chosen width.

### Contact order and state preparation

On either line the coefficient magnitudes are (1,1,b,b). With alpha = 2(1+b), the normalized selector amplitudes
factor into (1,1) and (1,sqrt(b)). A Hadamard and a rotation by 2 atan(sqrt(b)) prepare their product;
the fourth coefficient's sign enters SELECT. Input labels occupy a coset c+V and outputs occupy c+a0+V.
Their independent coordinate orders give eight 4-by-4 maps. Selecting 00 gives B/alpha on each map.
The implementation reuses the [four-term sign table and label map](../../gororoba_quantum/pathion_four_term_block.py).

Write B(e) = B0 + e D. A boundary vector v has B0 v = 0. Its corrected direction
w = -B0^+ Dv leaves linear coefficient (I-B0 B0^+)Dv in the image amplitude. Where this vanishes the surviving
quadratic coefficient is Dw. The norm of v+ew and alpha both enter the probability. The exact replay gives:

| Arc and coset | Weight and input coordinates | Fixed survival | Corrected survival |
|---|---|---|---|
| W8 to N-minus, c=0 | b=1-e, v=(0,-1,1,0), w=0 | e²/[2(2-e)²] | e²/[2(2-e)²] |
| E8-bar to VB, c=4 | b=e, v=(0,0,1,1), w=(-1,-1,0,0) | e²/(1+e)² | e⁴/[(1+e)²(1+e²)] |

The E8-bar corrected vector (-e,-e,1,1) factors into (-e,1) and (1,1). Its preparation uses two single-qubit
gates. The corrected-to-fixed survival ratio is e²/(1+e²), independent of the LCU normalizer. At e=0.01 the
ideal corrected probability is about 9.8e-9, or roughly one event per 102 million attempts. An additive dark
floor does not cancel in this ratio. An experimental fit needs bright and dark controls and the covariance
of their estimated floor and contrast on each placement. A physical exponent remains open.
[Weighted circuit](../../gororoba_quantum/pathion_attachment_probe.py)

### Stabilizer mixtures and ordered projectors

Fix the computational basis and normalize each kernel projector P by its rank r. Four separate properties enter
the interpretation: the dimension, the signed Paulis that fix every vector, an orthonormal stabilizer basis,
and membership of P/r in the convex hull of stabilizer states. The nine representatives all have explicit
convex decompositions. A signed vector on one or two labels of a two-flat is a stabilizer state after normalization.
A full four-label signed vector on that flat has a two-variable Boolean sign function of degree at most two;
affine preparation and a diagonal Clifford prepare it. The certificate sums their rational outer products and
checks equality to the complete projector from the independent nullspace calculation.

| Representative | Rank | Nonzero Pauli coefficients | Signed pointwise stabilizers, including I | Sum of absolute projector coefficients |
|---|---:|---:|---:|---:|
| e1+e26, e2+e27 | 4 each | 8 | 8 | 1 |
| W8 | 8 | 4 | 4 | 1 |
| E8-bar | 8 | 18 | 2 | 7/4 |
| V, VB | 12 each | 8 | 2 | 3/2 |
| N-minus, N-plus | 16 each | 19 | 1 | 9/4 |
| B9 | 12 | 38 | 1 | 11/4 |

For W8 the three signed restricted Paulis on its kernel are YIIXY, YZIYI and -YZIZY in qubit order 4 to 0.
The certificate checks their squares, their pairwise anticommutators and the six rank-four eigenspaces against
the actual directions e1±e18, e1±e24 and e2±e24. This supplies a Clifford control for the geometry program.
Eight representatives have orthonormal stabilizer bases. B9 has eight orthogonal states in six blocks plus three
nonorthogonal pair states in each of two more blocks. The mixture weights are 1/12 and 1/18 respectively.
A B9 projector diagonal entry equals 2/3. An orthonormal stabilizer basis would make every diagonal entry a
sum of dyadic probabilities, ruling out that basis. The distinction survives at fixed encoding; a full algebra
orbit requires a proof that the basis change preserves the property. Efficient state preparation for this mixed
state also leaves the cost of performing its coherent reflection as a separate question.

For the complex right kernels of e1+i e26, e3+i e26 and e1+i e3 the rational Gaussian trace is
Tr(P1 P2 P3)=(5+5i)/2. Reversing the order conjugates it. With Rj=2Pj-I, the pair and single traces are real,
so Im Tr(R1 R2 R3)/32 = 8 Im Tr(P1 P2 P3)/32 = 5/8. Each reflection preserves or flips a label by its term
difference. The three differences span two binary dimensions because their XOR is zero. Eight shared cosets
therefore carry all three reflections. The [quadrature circuit](../../gororoba_quantum/pathion_projector_trace.py)
averages the ancilla contrast over four basis inputs in each coset and uses three qubits. It gives ±5/8 for
the two orders. On each XOR pair the exact reflection is -I, Y or -Y. One data bit selects the pair after
alignment. The circuit emits each controlled reflection separately and reverses their order for the conjugate arm.
Omitting the middle reflection gives zero imaginary trace on every coset. Cosets 4, 5, 12 and 13 have product iI
and contribute 1/2 of the forward contrast. The four remaining cosets contribute 1/8, with mean 1/4 within
that group. Report these groups separately in a device case. Attribution to a specifically A5 geometry requires the generating projectors and rank checks;
a complex Bargmann phase by itself occurs already for qubit states.

### Compilation and experimental handoff

The [routing record](../evidence/annihilator-geometry/routing.json) repeats the first Kingston replica's topology
and transpiler seed for the six real fusion comparisons. Level 3 chooses layouts within the induced graph and uses a CZ
basis without timing, measurement, readout correction or dynamical decoupling. The six minus-arm real operands
require 133–159 CZ before fusion and 89–104 CZ after fusion. Each saves 26.7–36.9% against its own baseline.
The unbound orientation templates use 135–159 CZ before fusion and 89–104 after it.
New circuits use deterministic basic-swap routing at fixed layout and optimization level 0. On that policy the
octonion sign oracle takes 129 CZ at depth 333 on the six-node patch. Each weighted block at b=1/2 takes 52 CZ on a
four-node path. On a three-node path the sequential trace at basis input zero uses 15–52 CZ forward, 12–55 in reverse
and 14–33 in the deletion control. These compile bounds leave optimized placement open. The existing 0.76–0.87 visibilities measure other circuits and
placements. They supply a prior for sensitivity analysis; they do not establish a floor for these circuits.
The [fusion builder](../../gororoba_quantum/pathion_kernel_map_fusion.py) preserves the parameterized orientation,
measurement wiring, sign mutation and the two null templates. Historical producers retain their identities.

The [right-multiplication map record](../evidence/annihilator-geometry/right-map-routing.json) replaces the one fused
diagonal by the right tables (`scripts/right_kernel_map_routing.py`; [predictions](../evidence/annihilator-geometry/right-map-predictions.md)
committed first). R_a = -C L_a C ([S4](../evidence/cd-sign-pauli-structure/README.md#right-multiplication-s4-proved-for-every-n--3))
gives both maps one nullity, and the ideal half-sums agree on all six operands (prediction R1). The right map reads
the left kernel ker R_a = C ker L_a. For a real pure imaginary a, every v in ker L_a has v_0 = 0, because
<L_a v, a> = -<v, a^2> = |a|^2 v_0; C acts as -1 there, so ker R_a = ker L_a and the two maps measure one subspace. The
record checks this exactly on the six operands, checks K_R = C K_L C, and requires the template diagonal to equal the
one derived from the left tables through S4. The half-sum of R1 does not distinguish the two orientation diagonals:
with the left orientation inside the right diagonal every half-sum stays 0, 4, 4, 8, 12, 12, and the diagonal check
rejects it (`--self-test`). Under the same seed and level, the minus arm routes in:

| Operand | Nullity | Fused left CZ (depth) | Right CZ (depth) |
|---|---:|---:|---:|
| e1 + e17 | 0 | 89 (303) | 46 (138) |
| e1 + e26 | 4 | 100 (298) | 93 (215) |
| e2 + e27 | 4 | 99 (300) | 100 (236) |
| e1 + e10 | 8 | 104 (288) | 57 (125) |
| e1 + e18 | 12 | 96 (237) | 62 (156) |
| e1 + e24 | 12 | 95 (294) | 82 (191) |

Prediction R2, a lower count on every operand, fails at e2 + e27 by one CZ; the drop is operand-dependent, 7–47 CZ on the
other five, and the depth falls on all six. For real operands the right map is therefore another compilation of the same
kernel measurement, cheaper on five of the six operands at this seed; for a complex isotropic operand the two kernels differ by C, and a case that adopts the right
map there names its kernel coordinates. Over the retained seed and 20 QRNG seeds (`docs/evidence/anu_qrng/draw-2026-11-30T214535Z.json`, indices 0 to 19;
[orientation record](../evidence/annihilator-geometry/right-map-orientation.json);
[predictions](../evidence/annihilator-geometry/right-map-orientation-predictions.md) committed first) the ordering holds
on every seed: the right map is lower on all 21 for five operands and one CZ higher on all 21 for e2 + e27 (100 against
99).

**Orientation degree (proved for n >= 3).** Because K_R = C K_L C and C changes only the entry with k = 0, the right
orientation differs from the left one at the single point x = i XOR j for 0 < i < j. The left one has odd truth-table
weight for every n >= 3: with m = i XOR j and h its top bit, the weight is the sum of f(i, q) over the half-cube q_h = 1
plus the sum of f(j, q) over q_h = 0; by S2 each row is an affine function, which sums to 0 on a half-cube for n >= 3,
plus the flip indicator of F_p, and |F_p cap {q_h = b}| has the parity of bit h of p (induction on the S2 doubling from
F_3(p) = {0, p}), so the weight is i_h + j_h = 1 mod 2. The top ANF coefficient is that parity, so the left
orientation has degree n and the right one degree at most n - 1. The record checks both at n = 3 to 7 (42 to 16002
signed pairs) and keeps n = 2, where 4 of 6 pairs have even left weight. The proof is the reviewers' (codex and the red
team on pull request 1111); `sign_row_leading` and `sign_row_top` of gororoba-math `rocq/quantum/CdSignRowAnf.v` give
its half-cube sums directly.

**The degree drop alone does not compress.** The record compiles the four combinations of left or right SELECT signs
with left or right orientation under all 21 seeds (median CZ):

| Operand | SELECT L, orientation L | L, R | R, L | R, R (right map) |
|---|---:|---:|---:|---:|
| e1 + e17 | 89 | 91 | 85 | 54 |
| e1 + e26 | 100 | 102 | 93 | 93 |
| e2 + e27 | 99 | 101 | 97 | 100 |
| e1 + e10 | 104 | 102 | 87 | 53 |
| e1 + e18 | 96 | 92 | 93 | 62 |
| e1 + e24 | 95 | 101 | 99 | 82 |

Switching the orientation alone raises the median on four of six operands (e1 + e17, e1 + e26, e2 + e27, e1 + e24).
Both switches together beat either one alone on e1 + e17, e1 + e10, e1 + e18 and e1 + e24; on e1 + e26 the SELECT
switch alone gives the whole drop (100 to 93); on e2 + e27 the SELECT-only variant is the lowest (97), and the full
right map costs three CZ more (100 on every seed, against 99 on every seed for the left map). A mechanism for the
interaction (the Walsh spectrum of the fused diagonal against the patch) is a hypothesis.

| Instrument and dependency | Proposed discriminating measurement | Decision before acquisition |
|---|---|---|
| Heron static, after exact replay | Interleave old and fused orientation arms, a sign mutation and matched dark/bright arms. Freeze physical layouts and reconstruct physical shots. Compare paired visibility by replica with an interval. | Price the entire schedule including controls and DD. Set a minimum useful gain and a power target from held-out placements. A CZ count alone does not price a job. |
| Heron wide, after small-register controls | Specify a Hermitian generator and inter-register coupling, map signs and Pauli strings to physical rotations, then compare operator spreading at fixed time, patch and shot error. Test known Clifford controls at the actual angles. | Benchmark stabilizer and tensor-network baselines with the same observable and tolerance. Verify the target admits the chosen fractional angles and feedback. Dynamic circuits require a distinct DD decision. Width or dense-state memory alone gives no advantage bound. |
| IQM, after matched native compilation | Compare parity synthesis with the existing phase-matched PRX/CZ arms. Record native entanglers, accepted heralds per attempt and predicted signs; fit the retained mutation and null criteria. | A rotated calibration set invalidates the Garnet proposal. Rebind the compiled case before requesting a run. [Garnet case](../../results/iqm/proposals/a5-complex-kernel-garnet/CASE.md) |
| Quandela, after two-photon model | For distinct input and output modes the coincidence amplitude sums the direct and exchange paths. Compare indistinguishable, distinguishable and measured partial-overlap models on the same mesh. | A permanent is a bosonic amplitude. A Pfaffian or determinant requires its own encoding and a mutation that separates the predictions. Check routing health, HOM visibility and coincidences per attempted shot. [Belenos measurements](../notes/quandela/belenos-capabilities.md) |
| Tuna-17, after offline timestamp audit | Compare drift models on held-out contiguous shot blocks with logical-to-physical readout swaps and an independent order control. Keep null and cross-device decisions separate. | Shot order supports lag analysis. A frequency in Hz requires measured shot timing or a calibrated clock. A 50 Hz spectral line alone does not establish coherent phase drift. [Matched-response case](tuna17-zero-divisor-matched-response.md) |

The [work plan](../state/plans/open/annihilator-geometry-program.json) owns dependencies and open decisions.
The two-account 1,180-second total belongs to the November 8 inventories. Later acquisitions require reconciliation
by unique job ID and cutoff. Disconnected circuit replicas share a job; active-chip width, connected logical width
and certified entanglement have different denominators. A fleet-wide upper bound needs an executed-program census.
[IBM evidence and inventory](../notes/ibm_quantum/machine-capabilities.md)
Publication-ready device evidence needs a frozen case, raw shots, calibration identity, compiler and layout,
arm order, exclusions, full sampling denominator, preregistered decision and uncertainty. The exact and
ideal-circuit outputs here have independent replay paths. An article priority claim needs a first-party source
and literature comparison for the precise construction. The existing [finite-field survey](../notes/topics/quantum-linear-algebra-fit-a5.md)
bounds a different algorithmic question.
