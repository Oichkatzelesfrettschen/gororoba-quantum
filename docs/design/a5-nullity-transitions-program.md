# A_5 nullity transitions: program

This note states what is established about passages between the annihilator dimensions of A_5, what is open, and
the next computations with their acceptance checks. The exact record is
[a5-nullity-transitions](../evidence/a5-nullity-transitions/README.md) (ledger rows A5-650 to A5-668, A5-670, A5-671, A5-676 to A5-683); the
[review](../archive/reviews/a5-outside-transition-report/README.md) records where its paths come from. The
nullity-8 to nullity-12 and nullity-16 limits belong to the
[kernel-attachments program](a5-kernel-attachments-program.md) and the Lorentzian slice to the
[null-slice connections program](a5-null-slice-connections-program.md); this note links them and repeats none of
their tables.

## Four transitions, kept apart

| Transition | Map | Status |
|---|---|---|
| Algebra level, A_n to A_(n+1) | y -> (y, 0) doubles the kernel; a component on the doubling unit adds t^2 I to the Gram operator | proved for every level (A5-261); the Gram identity at levels 16 to 64 (A5-658) |
| Nullity inside A_5 | real lines 4 -> 8 -> 12 -> 16 with exact exceptional sets | proved (A5-650, A5-651) |
| First-order reduction at a junction | w -> K^T L_w K, a skew form on the endpoint kernel; its kernel is the limiting kernel when the rank is the nullity step | rank 4 at four junctions (A5-653); the full pencil at e_1 + e_10 (A5-654, A5-655) and its type at four W8 points (A5-659) |
| Description | Gram radical, skew two-form, kernel projector, Grassmannian point of one operator L_y | identities of A5-622 and A5-658; no new object |

## Mechanism at the W8 point e_1 + e_10

1. **Terms.** K is an orthogonal frame of ker L_y at y = e_1 + e_10 (dimension 8, Gram 2 I). For a direction w the
   line y + s w has L = L_y + s L_w, and the first-order condition for a kernel vector K c to persist is
   K^T L_w K c = 0.
2. **Coefficients.** Twenty imaginary units give the zero form. Units 9, 10, 25, 26 repeat units 2, 1, 18, 17 up to
   sign. Seven independent forms remain, on (e_1, e_2, e_8), e_16 and (e_17, e_18, e_24).
3. **Symmetry.** The commutant of the pencil is a quaternion algebra (dimension 4, noncommutative, negative-definite
   trace form) and the pencil generates sp(2), of dimension 10. A skew form with that commutant has rank 0, 4 or 8.
4. **Invariant.** Pf = 16 ((u.u + m^2 + v.v)^2 - 4 |u x v|^2). The coefficient 16 is the fourth power of the frame
   norm 2. With zeta = u + i v on (z_1, z_2, z_8), G = s^2 (zeta.zeta)(4 + 4 s zeta_1 + s^2 zeta.zeta) on the line,
   and Pf at m = 0 is |4 zeta.zeta|^2: the Pfaffian is the squared modulus of the tangent cone of G, and m, the
   coordinate on e_16, adds m^2 as the Gram identity of A5-658 requires.
5. **Real zeros.** m = 0 and zeta.zeta = 0: the isotropic vectors of C^3, a real 4-dimensional cone over
   V_2(R^3) = SO(3).
6. **Limits.** The limiting plane is the range of (I + n.E)/2 for three anticommuting involutions E_k and
   n = u x v / |u|^2, so the cone maps onto the conic of isotropic lines, a 2-sphere; the overlap 2 (1 + n.n') is 0
   for antipodal normals and 2 for perpendicular ones.
7. **Scope.** Of eight W8 points, six are quaternionic and two, both on gamma_2, have a scalar commutant and Lie
   closure so(8) (A5-659): the mechanism of item 3 belongs to the real point, and W8 is one orbit of the complex
   group only. The number of terms, the half the point lies in and proportionality of its halves each fail as the
   criterion.

## Deliverables

| # | Item | Depends on | Acceptance check |
|---|---|---|---|
| T1 | Proof of the overlap law over the whole Stiefel cone | A5-654 | done: the kernel identity modulo the Stiefel ideal and the Clifford relations (A5-655, proved) |
| T2a | done as a tested rule: the dimension of ker L_p n ker L_q (0, 2, 4) names the type R, C, H with closures so(8), su(4), sp(2) (A5-667, survives) | A5-659 | recorded |
| T2 | A proof of the three-type rule (the red-team derivation of the review record covers dimension 4; dimensions 1 and 3 never occur, since every common kernel of sedenion zero divisors is complex, A5-671, a result of Biss, Dugger and Isaksen). Two leads from the [certificate review](../archive/reviews/a5-pencil-certificates/README.md), both unrecorded computations. Reproduced in the record (A5-678): in the normal form a = (t, kt), b = (alpha t, (alpha k) t) of the proof of Theorem 14.6 of Biss, Dugger and Isaksen, the kernel splits into an alpha-independent Omega x Omega part and a part that moves when alpha leaves <1, k>, and J_k commutes with all 31 compressions at seven alpha; the census of A5-677 finds every one of 3,598 W8 points of the type its dim A names. Proved for every alpha of Case 1 (A5-682, A5-683): J_k lies in the commutant, the commutant has dimension at least 4 on alpha in <1, k>, and dim A is 4 there and 2 elsewhere, from Singular syzygy identities over Q[a0, a1, a2, a3], the constant nullity of Theorem 14.6 and Lemmas 14.2 and 14.3. Open: the upper bounds at special alpha (the commutant exactly C off the plane and exactly H on it, open conditions certified at a generic alpha and nine rational points), and dim A = 0, which gives R and has no normal form; the zero-half points with dim A = 4 are two orbits, computed exactly. Refutation, reviewer-reported and not reproduced: the elements of A do not generate the commutant, because their compressions on the kernel vanish. Then the real orbit structure behind it: the pencil type over the real orbits of W8 (the plane types of the strata record), and the rank-drop locus and limiting planes at a point with scalar commutant | A5-659 | a rule that predicts the type at points written before their runs, starting from the real G_2 invariants of the halves at the eight recorded points and from points drawn from a parametrization of the real points of W8; A5-660 decided in its second clause |
| T3 | done through effective order 3 (A5-680): the second- and third-order Schur terms lie in the pencil, so the first nonzero effective form is a pencil element whose rank-4 kernel lies on the sphere. Open: arcs of effective order above 3. The red team of the change found that the order-4 term alone leaves the pencil, while the total effective forms of orders 4 to 6 on arcs whose lower orders cancel return to it (20 dense arcs; reviewer computation). Two conjectures to test: the Schur complement factors as U(s)^T P(s) U(s) with P(s) in the pencil, and an Sp(2) x Sp(1)-equivariant pair structure on R^32 = K + K^perp forces the closure |  A5-668 | A5-660 decided |
| T4 | done for dimensions and algebras (A5-666) and for the Pfaffians at VB and N+-, each c \|lead Q\|^2 \|lead G\|^2 on the doubly pure coordinates (A5-657, proved; Q of order 1, G of order 2 at VB and 3 at N+-). The full Pfaffians with the coordinate on e_16 are irreducible at VB and N+- (A5-676). The real rank-4 locus at VB is the plane m = lead Q = lead G = 0, and the second-order form decides which of its directions continue into nullity 8 (A5-679); the limiting kernel of a nullity-8 line through it is the kernel of its first-order form | A5-666 | done |
| T5 | Closed Gauss graph of the nullity-4 stratum over a W8 point as a subset of Gr(4, 8), against the Nash blow-up question of the attachments program (section 5) | T1, T3 | the fiber over the point identified as a set with a two-sided certificate (A5-250 for this incidence) |
| T6 | done (A5-664, A5-670): sp(1), sp(2), sp(4), sp(8), sp(16) at levels 4 to 8, the last two by closure bounds that meet. Open: the statement for every level, pencil dimension 2^(n-2) - 1 and closure sp(2^(n-4)) at the embedded element; a derivation is in the review record | A5-664 | a machine proof in gororoba-math |
| T7 | Formal targets in gororoba-math: the Gram identity for the doubling unit at every level, the alternating three-form, the Pfaffian identity at e_1 + e_10, the anticommutation of L_(e_8) in A_4 with the evenness of common kernels (A5-671) | none | a pool row of the formal-proofs workgroup per target; proofs compile there |
| T8 | Hardware observable (hypothesis): overlaps of limiting planes read as contrasts of the coset-block kernel map on two nullity-4 operands near e_1 + e_10 | T1 | a written case and the owner's approval precede any device run |

## Track audit: how the parts connect, and the gaps

- **Chain.** `cd_core.cd_sign` fixes the product; `scripts/a5_*.py` build byte-stable records under
  `docs/evidence/a5-*`; each record has a gate pair in `ci/gates.json`; the claim ledger holds one row per
  statement; `docs/notes/topics/a5-exceptional-fiber-status.md` summarizes by date; gororoba-math holds the
  machine proofs and cites rows by path; open work sits in the pooled ledger of gororoba-infrastructure.
- **Gap 1.** The nullity-4 stratum has no kernel-limit record into any closure before this one (A5-389 open);
  T1 to T5 are the route.
- **Gap 2.** Closed: the pencils at VB and N+- are in the record (A5-666).
- **Gap 3.** The orbit classifier lives under an evidence directory and the record script imports it by path; a
  move into `gororoba_quantum/` is a separate change, since retained records bind the file's digest.
- **Gap 4.** The paper link stays a boundary (A5-628). A correspondence needs a non-abelian algebra or a positivity
  structure on the A_5 side that matches the corner charge; no deliverable here supplies one.
- **Gap 5 (a mechanical first pass of 2026-11-28, not the full track audit).** Four A_5 records sit outside
  `ci/gates.json`. `a5-rank-strata-equations` and `a5-strata-regularity` call themselves retained replays because
  Singular is absent from the hosted image. `a5-w8-a4-restriction` reproduces through its `run.sh`, and
  `a5-w8-twisted-product` through its script. `ci/gates.json` supports `"requires": ["singular"]`, which skips where
  Singular is absent (ci/AGENTS.md), so each can take a gate pair. `a5-gaussian-certificates` stays ungated on purpose,
  since its generator is live in gororoba-math.
- **Gap 6.** The ledger holds 12 open and 10 stalled rows. Ten of the open rows date from 2026-11-08 to 2026-11-12:
  engine hypotheses (A5-258, A5-263, A5-278, A5-283), structure (A5-250, A5-254, A5-259, A5-325) and hardware readings
  (A5-202, A5-242). Open pull requests touch A5-242, A5-254, A5-259 and A5-263. Every stalled row is a computation that
  reached its cap: Singular standard bases, msolve eliminations, and Rees special fibers on E8-bar, Iso and W8 into N+-
  and VB. Each needs a route decision from the cheap-question table of the
  [computer-algebra runbook](../runbooks/computer-algebra.md), not a rerun.
- **Gap 7.** `a5_pencil_certificates.structure_item` refuses an integer kernel frame whose entries exceed 2^20, and 33
  census points of statement 20 fall back to the sympy route. In the probes of 2026-11-28 an LLL-reduced frame
  resolved 19 of 25 such points; the other six still exceeded the bound.
- **Gap 8.** The type rule (A5-667) has a normal form for dim A > 0 (A5-678) and none for dim A = 0. That half rests on
  the census of A5-677, whose points have halves that are both zero divisors, and on earlier samples. W8 points whose
  halves are invertible lie outside that census: the red team found 64 on nullity-8 lines through VB, all of type R.

## Standard of the record as a data source

The record is byte-stable with source digests; its predictions precede the run and the failed clause is kept; each
README sentence has a `require`; controls fail on mutants; an implementation that shares no code reproduces the
first nine values; two red-team reports were reconciled against the source; scope is stated by the loop bounds (the
full pencil at one W8 point, its type at ten named points, 474 representatives and a census); novelty is bounded by the searches of
the prior-art note.
