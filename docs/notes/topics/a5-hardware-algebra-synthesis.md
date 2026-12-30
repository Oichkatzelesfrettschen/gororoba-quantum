# A_5 nullity strata on hardware and in algebra: one object, two instruments

Status: synthesis of 2026-11-07, living. This note joins the quantum-hardware programs (IBM pathion kernel and coset
maps, the IBM drain, Tuna-17, Ascella) to the A_5 exceptional-fiber program. It decomposes both to the object they
share, states which results carry over between them, records the conflicts found and how each resolved, and sets the
roadmap. Each fact has its home elsewhere: this note links the home and gives the decisive number. Ledger rows are in
[the findings ledger](../../evidence/a5-exceptional-fibers/README.md), with the A5- prefix omitted below.

## The shared object

For a in the 32-dimensional Cayley-Dickson algebra A_5, the nullity of left multiplication L_a stratifies A_5. The
locus of nullity at least 8 is the union of twelve orbits of H = G_2(C) x SO(2, C) x C^* and the origin:

- nullity 8: W8, E8-bar, Iso, X+, X-;
- nullity 12: B9, V, VB, V^a+, V^a-;
- nullity 16: N+, N-.

The orbit table, closure equations and incidences are in
[a5-strata-regularity](../../evidence/a5-strata-regularity/README.md).

The two programs measure the same function from opposite sides:

- **Hardware** reads observables of L_a at a point. Only the IBM kernel and coset maps estimate the nullity directly,
  as N_hat (`gororoba_quantum/pathion_kernel_map.py`). Tuna-17 selector contrasts, Ascella conditional levels and the
  IBM rank-sector probes measure block or selector observables of operands whose nullity is computed classically.
- **Algebra** reads the attachment between strata. For each incidence Y -> Z, the fiber cone F(I) of the Pfaffian
  kernel-coordinate ideal on the closure of Y is the coordinate ring of the limit set. That limit set holds the
  directions by which Y approaches the nullity-12 or nullity-16 locus
  ([purpose](../../evidence/a5-exceptional-fibers/working/purpose.md)).

A point reading cannot see an attachment. A reading along a path that enters the boundary can.

## What the hardware establishes about the algebra

1. **Every measured operand of nullity at least 8 lies in a named orbit, exactly (rows 206 and 207).** The placement
   is a classical computation on the operands the hardware measured: closure equations, cd_core nullity and tangent
   rank.
   - W8: e1 +- e10.
   - E8-bar: C8 = e1 + e8 + e18 + e27.
   - B9: B12 = e1 + e10 + e20 + e31.
   - V: e1 + e24.
   - VB: e1 + e18 and e17 - e2.
   - N-: A16 = e1 + e10 + e18 - e25.

   cd_core nullity equals the orbit's nullity for every operand
   ([hardware-orbits](../../evidence/a5-exceptional-fibers/hardware-orbits/README.md)). On ibm_fez e1 + e18 reads
   N_hat 12.65 [11.87, 13.42], which resolves its nullity of 12. e1 + e10 reads 7.30 [0.85, 13.74], consistent with 8
   but unresolved, since the interval also holds 4 and 12 ([findings](../../../results/live/PATHION_KERNEL_MAP_FINDINGS.md)).
   These point readings carry the estimator's bias (rows 228 and 231: the replica-mean N_hat of e1 + e18 reads 12.75
   from a class-mean gap of 0.030). The full map's resolution rests on its interval and misses the 31 of 32 sign rule
   (26 of 32 on pooled laws), while the coset-block runs read 32 of 32 signs on every operand. In Walsh form
   N_hat = N lambda_0 / lambda_bar (row 238): the coset-block bias follows a local output-bit channel near 0.021 per
   bit whose predicted ratio of N_b = 3 to N_b = 2 bias matches the wide runs (row 239), while the full-map bias
   survives readout correction and is ordered by the orientation qubit's character (row 242, open).
2. **Two incidences of the fiber program have both ends measured.**
   - W8 -> N- along a(b) = e1 + e10 + b (e18 - e25) (row 208).
   - E8-bar -> VB along a(b) = e1 + e18 + b (e8 + e27) (row 209).

   Both lines are four-term operands, the block class the Ascella and IBM coset-block cases already run (row 199: IBM
   and Ascella agree within 0.07 on B12 and C8).
3. **The order of contact separates the two incidences in the exact matrices.**
   [contact_order.txt](../../evidence/a5-exceptional-fibers/hardware-orbits/contact_order.txt) shows what happens as
   the operand leaves the boundary by eps:
   - On W8 -> N-, eight singular values of L_a open linearly: four as 1.414 eps and four as 2.000 eps.
   - On E8-bar -> VB, four open quadratically, as 2.000 eps^2.

   This is a classical prediction about L_a. Hypothesis: a hardware contrast scanned toward the boundary shows the same
   orders. Testing it needs an observable-specific noisy forward model, because a probability can scale as an amplitude
   squared and normalization or a noise floor can change an exponent, and then a calibrated scan. Second hypothesis:
   the order is the order of the limit vectors in
   the arc certificates. The X certificate's limit vectors have order 2
   ([arcs-x](../../evidence/a5-exceptional-fibers/arcs-x/README.md)), and the quadratic opening on E8-bar -> VB is the
   same phenomenon. Falsifier: an incidence whose arc limit order differs from its singular-value order.
4. **Blind spots.**
   - Nullity 12 spans V, VB and B9, so an N_hat of 12 does not identify the orbit.
   - The block profile of a coset tiling does not identify it either: of the 252 two-term operands of nullity 12 the
     sorted profile (2, 2, 4, 4) occurs in V (24), VB (108), V^a- and V^a+ (6 each) and only (0, 4, 4, 4) is VB-exclusive
     (row 232); the measured pair e1 + e24 and e1 + e18 separates because its orbits were known first. The blindness
     is structural (row 243): for all 252 operands the misaligned pairs form a linear 2-plane, so every one of the 35
     admissible tilings gives the same profile signature in V, VB, V^a- and V^a+, and no sign or block-nullity
     observable of the kernel map separates these orbits.
   - No measured operand lies in Iso, X+, X- or N+ (rows 211 and 212).
   - The doubling image e1 + e10 - e18 + e25 of A16 is the unmeasured N+ end.
   - The IBM rank path joins W8, VB and N- through nullity-4 points and probes no incidence (row 213).

## What the hardware establishes about the instruments

Every deviation found so far is a property of the instrument's realization, and none contradicts an ideal nullity.
The algebra's exact predictions therefore turn each run into a calibration of its instrument.

| Instrument | Finding | Rows and records |
|---|---|---|
| Ascella (photonic) | each served mesh carries a fixed error of rms about 0.025 in level, persistent at r 0.9966 under verbatim replay; the two-block mirror failure is that fixed error divided by one anchor mesh per slot; per-mode efficiencies carry most of a frozen map's reach, and a shifter map beyond them is not established (p 0.041 post hoc) | 200 to 204; [runbook](../../runbooks/ascella-block-run-design.md) |
| IBM Heron r2 | the null operand's selector reads zero within 0.006 on Fez and Kingston; the pooled X90 over-rotation is -0.0015 +- 0.0014 rad; no packing effect above 0.015 on the packed null-k0 minus arm at the tested one-hop layouts (90 percent intervals); the calibration's confusion matrix overstates the asymmetry the circuits see by about 0.09 (hypothesis) | 192 to 199 |
| Tuna-17 | the null selector offset +0.0164 is consistent with a coherent X90 over-rotation (+0.03 rad); IBM's own pooled angle sits 4.3 sigma below that value, so the offset is Tuna-specific; an assignment-level q12 readout flip is excluded at 14.5 se; the 6-CZ null-block case (named one-CZ), approved 2026-11-07, ran from 20:27Z and is retained by PR #789 (merged 2026-11-08); its preregistered rule read unresolved_batch (b0 base replicates, chi2 34.9 against 10.83), so row 186 stays a hypothesis, and a post-schedule q12 correlation stays open | 186; [c2_q12_bracket.txt](../../evidence/pathion-kernel-map/conjectures/c2_q12_bracket.txt) |

The design rule this yields for every platform: calibrate against an operand whose ideal nullity is exact and known,
on the same instrument realization (mesh, routing, readout context) as the measurement. One anchor mesh per slot
failed that rule and produced the two-block mirror failure. X-only readout preparations outside the template context
would have failed it (the design review caught it before any run), and a confusion matrix taken outside the circuit
context is the hypothesis of row 196.

## What the algebra establishes, and the new method

The Iso -> N- question is whether F(I) = k[y]/K2 (row 007). It reduces to one number.

- K2 holds the quadratic relations of F(I) (`k2_hilbert.py`).
- k[y]/K2 is a five-dimensional domain of degree 23 (rows 058 to 060).

So F(I) = k[y]/K2 holds exactly when the analytic spread is 5, and the multiplicity condition of row 011 is
redundant. The 23-variable blowup chart that tried to decide it failed six times (rows 070, 071, 174, 176, 181, 205;
the last ran 23.5 h to degree 15 with a pair list of 37,018 at 25.7 GB).

The successor works in the six t-variables alone
([tslice](../../evidence/a5-exceptional-fibers/structure/arcs-iso-w8/tslice/README.md)):

- **Criterion.** The origin lies on the closure of V(J) minus V(I) cut by k generic forms in G exactly when
  dim E0 >= k.
- **Saturation.** The test saturates by t2, since L0 lies in {t2 = 0} (row 068).
- **Junk.** The 4-dimensional junk JK, the closure of V(J, G) minus V(t2), misses the origin at both primes.
- **Controls, all as predicted.** X+ and X- read on at k = 2 and off at k = 3 (row 214). Iso reads off at k = 5
  (272 s) and on at k = 3 (16 s) (rows 215 and 216).
- **Result (2026-11-08).** The preregistered Iso k = 4 rows (row 217) read on with two independent form families at
  p = 32009 and p = 32029, by both saturation routes, in 486 s each at 304 MB (twins 2,130 s), against the 23.5 h and
  25.7 GB of the last chart attempt. Both form families at both primes are consistent with E0 = V(K2), hence with
  l(I) = 5 and F(I) = k[y]/K2 in every degree, and row 067 moves to survives. The readings certify none of these: a
  genericity witness or a bound on deg(E0) is the step that would.
- **What "on" means.** One sampled slice that reads "on" is evidence consistent with dim E0 >= 4, not a certification:
  a special slice can meet a lower-dimensional E0. The slices meeting a 3-dimensional E0 form a hypersurface of
  degree about 4 deg(E0) in the form coefficients, and nothing in the record bounds deg(E0), so no numerical
  confidence is attached. The original family uses the same integer coefficients at both primes, so an independent
  ANU family per prime entered the preregistration and read on as well (result below).

Limits found while building it:

- The X controls are forced by linear algebra, since three generators make Q_3 = (J, G). They test the implementation
  and the t2 support, not genericity.
- The t2 saturation is guaranteed only at k >= 4.
- A slice of codimension l - 1 cannot decide a same-dimension component, so the W8 degree-30 component and the
  E8-bar -> VB degree-3 component need a point-count or branch-count variant (row 218, rejected for the plain ladder).

Quantum algorithms: the cited survey and the bounded addendum search found no algorithm with exact finite-field output
and an end-to-end speedup for a standard basis, a saturation or an exact rank over F_p, which are the ladder's and the
engine's stages. The quantum hardware's contribution to the ladder is the genericity of its
QRNG forms ([survey and addendum](quantum-linear-algebra-fit-a5.md)).

## Conflicts found and their resolution

| Conflict | Resolution | Where it stands |
|---|---|---|
| A5-202 recorded as refuted from a post-hoc decomposition without a null | seed-block permutation of the increment: gain p 0.28, offset p 0.041; status open | row 202 |
| the ladder brief expected Iso k = 3 to cost most | it cost 16 s against 272 s at k = 5; hypothesis: the saturation exponent (1 against 4) or the final standard-basis structure drives the cost | tslice README |
| "the X controls are the strongest check" (design review) | they are forced by linear algebra; Iso k = 5 off is a theorem; both test implementation, not genericity | tslice README |
| the Tuna Ry control quoted at 9 jobs per template | 33 jobs resolve 0.0164 at 3 se; 9 reach only +-0.03; Ry dropped by owner decision | Tuna CASE.md |
| the Tuna b0-like band admitted a wrong refutation in 48 percent of runs if Rz is not virtual | band narrowed to 2 se with doubled b0 shots: 7.7 percent; Rz on Tuna-17 stays unverified | Tuna CASE.md |
| an FX4 run extended past its limit was killed by a daily auto-shutdown schedule invisible to the run | records retained; the schedule is checked and moved before any run past its first day | row 205; [run rulebook](../../runbooks/run-rulebook.md) |
| row 011 states (spread, multiplicity) as the criterion | the multiplicity half follows from row 060's primality | row 011 basis |
| the Codex review read the one-CZ case as unapproved and unsubmitted | the case's status line predates the owner's approval; batches run since 20:27Z; the submitted case keeps its bytes and the retention change records approval and stamp | PR #789 run directories |

## Findings across the open acquisitions (2026-11-08)

This section joins PR #788 (IBM 64- and 128-dimensional wide case), PR #789 (Tuna-17 6-CZ null-block series) and
PR #790 (h_5 at p = 32029), all merged to main by 2026-11-08T18:21Z. Codex daybreak-blue and Grok each reviewed them adversarially
([brief and reviews](../../archive/reviews/findings-32d/brief.md)), and every statement below was checked against the
cited record or recomputed.

**The doubling ladder: owned, and now measured at its top.**
- The two-term nullity recursion is proved on paper in [singular_sector_dynamics.md](../singular_sector_dynamics.md),
  and `scripts/singular_sector_dynamics.py` checks it through D = 512. It states nullity = |S+|/2: halves double
  (a nullity-n operand of A_h has nullity 2n as (a, 0) or (0, a) in A_2h), and a mixed pair e_i +- e_(h+j) with distinct
  nonzero i, j has nullity h - 4 - 2 n_h(e_i +- e_j), 0 when j = 0 or j = i.
- The maximum D/2 - 4, BDI II Proposition 8.2, follows. So do two corollaries the record leaves implicit. The count at
  the maximum in A_2h is twice the invertible two-term count in A_h (84, 252, 684, 1740 from the octonions' 42). The
  support is palindromic and the interior counts mirror under r -> D/2 - 4 - r, but the endpoint counts differ:
  at D = 32 the unsigned counts at nullities 0 and 12 are 171 and 126, at D = 64 those at 0 and 28 are 435 and 342
  (`pair_sizes` of scripts/singular_sector_dynamics.py, rerun 2026-11-08). A session recheck by exact rank (python-flint)
  of every two-term operand from D = 8 to 256 agreed with the recursion at every operand; that check duplicates the
  owned checker and is not retained.
- PR #788 measured Proposition 8.2 elements on hardware: whole-operand nullities 28 and 60 at D = 64 and 128. On
  ibm_kingston they read 27.995 and 60.126, and the ratio 2.148 sits on 60/28 = 2.143. On ibm_fez they read 28.071
  and 59.978. A point reading confirms the instrument against a known exact answer and adds no evidence for the law. Of
  the 28 and 60, algebra forces 24 and 48 (six of eight and twelve of sixteen blocks have all four XOR pairs aligned
  and read 4 on any data), so the ratio test rests on the informative 4 and 12 (row 234).
- The halves rule ties the 16-dimensional sedenion program to A_5 directly. The W8 operand e1 + e10 has nullity 8
  because e1 + e10 is a sedenion zero divisor of nullity 4, doubled. [a5-zero-divisor-strata](../../evidence/a5-zero-divisor-strata/README.md)
  already describes W8 through pairs of A_4 zero divisors. The restriction holds set-theoretically and fails as a
  scheme ([a5-w8-a4-restriction](../../evidence/a5-w8-a4-restriction/README.md), ledger A5-222, p = 32009). The W8
  ideal restricted to x_16..x_31 = 0 is J = (y_0, y_8, U - V, W): prime, a complete intersection, dimension 12,
  degree 4. The A_4 zero-divisor ideal PB (the order-6 Pfaffians of the doubly pure encoding) has radical J, the same
  dimension and degree, and J as its only minimal prime with multiplicity 1. But U - V and W lie outside PB, the
  Hilbert series differ, and PB carries embedded components over a dimension-6 locus. So restriction to the
  sedenion half carries the variety, degree and multiplicity to the Pfaffian scheme PB but not its ideal or Hilbert
  function. The W8 ideal itself does carry over at the ideal level, as the twisted product J(z) + J(z') with squared
  Hilbert series (A5-223); what no fold supplies is the fiber ring k[y]/K2 behind the h_d ladders.
- Rocq: the nullity doubling of a half operand is proved in gororoba-open for every pure operand.
  `proofs/theories/CDPureDoublingKernel.v` there proves `zero_upper_half_product` ((a, 0)(c, d) = (ac, da)),
  `pure_doubling_kernel_decomposition`, `zero_upper_half_matrix` (L_(a,0) is block-diagonal with blocks L_a and R_a),
  `pure_doubling_rank` and `pure_doubling_nullity` (nullity L_(a,0) = 2 nullity L_a in mathcomp rank, real part of a
  zero). This repository's gororoba-math `rocq/quantum/CdHalfFold.v` proves the kernel identity for every operand,
  pure or not, and for the second half: (a, 0)(c, d) = 0 iff a c = 0 and a d = 0, and (0, b)(c, d) = 0 iff b c = 0
  and b d = 0, at every level over any ordered domain, from `kernel_equality` and `lemma_9_2` (integer instance closed
  under the global context, real instance on the Stdlib reals' two axioms;
  [replay bundle](../../evidence/cd-half-fold/README.md), Rocq 9.3.0). `RealHalfFoldDimension` there turns the kernel
  identity into the basis count: a basis of n vectors of ker L_a gives bases of 2n vectors of ker L_(a,0) and
  ker L_(0,a), and the rank 2^k - n doubles (the existence of bases and the invariance of their size are the
  hypotheses of the standard finite-dimensional facts). gororoba-open closes its pure-only gap by showing that an
  operand with nonzero real part has full rank: its pull request 266 (merged 2026-11-08, merge commit 58784c60b)
  proves `doubling_nullity` for every operand (`CDUnconditionalDoublingNullity.v`). The twisted-product identities Re f = (f(z) + f(z'))/2 and Im f = (f(z) -
  f(z'))/(2 i) for the W8 equations, with the ideal exchange for every ideal, are
  gororoba-math `rocq/quantum/CdTwistedProduct.v` ([replay bundle](../../evidence/cd-twisted-product/README.md)).
  The mixed-pair rule's census Theorem 3 step is the open formal target; its statement, with the index ranges
  h = 2^k, k >= 3, 0 < i < h, 0 <= j < h, is in the header of `CdHalfFold.v`.

**Instruments: two faults, an estimator property that hides one of them, and a sharper contact-order test.**
- Tuna-17 (PR #789): b0's two base replicates read 0.0162 and 0.0393, and the replicate gate failed (chi2 34.9 against
  10.83). Between those batches q11's e10 misassignment moved 0.095 -> 0.434. All five flagged readout shifts of the
  night sit on q11, a data qubit of b0's region. Row 186 stays a hypothesis.
- ibm_fez (PR #788): the null controls fail (n64 -0.531, n128 -1.056) and per-block localization fails on k28, at
  visibility 0.53 to 0.65 against 0.96 to 0.97 on Kingston's k28.
- The target blocks hide the fault: a block whose four XOR pairs are all aligned has B- empty and reads N_hat = 4 for
  any data (row 229), so Fez's o128 k28 reads exactly 4.000 at visibility 0.649 while its null twin fails. Only null controls and null-referenced
  differences see a dead placement.
- Two explanations compete. Grok's: single-site readout or placement collapses. Codex's: logical-role error amplified
  by circuit depth, after A5-187, where Tuna's `ba` misses follow the logical bit d2 across physical qubits. The data
  separate them by what the loss follows. At Fez it follows physical qubits (k28's placement, below), and Tuna's b0
  replicate failure is a readout jump of physical q11, a different observable from A5-187's misses; both favor the
  single-site reading for these two faults, while A5-187 stays a logical-role finding. Falsifier of single-site: a
  Fez rerun that moves k28 to other qubits and keeps the loss, or a Tuna batch with q11's readout steady and b0's
  replicates still disagreeing.
- PR #788's first analysis summed marginal per-placement variances, although every block of an arm shares one fused PUB
  with aligned per-shot records. The reanalysis propagates the covariance of per-shot influence values across each
  PUB's placements (`results/live/pathion_wide_coset_analysis.json`, merged to main with PR #788). Across its 32 interval pairs the
  two standard errors differ by at most 0.93 percent, and no rule verdict changes: ibm_kingston passes all 23 rules, and ibm_fez fails eight (sign
  resolution o128, both null controls, both null-referenced differences, two per-block localizations, the visibility
  floor). The shot data show no measurable cross-placement correlation. Fez's copy-agreement z of -11.4 (n64) records
  placement-level error far above shot noise, which no shot covariance captures.
- ibm_fez's k28 block ran on placement 7 (physical qubits 79, 92, 93, 94) in every operand, at mean visibility 0.595,
  against 0.888 to 0.973 on the other placements; no qubit of it is among the drain case's excluded placements. The
  loss follows those qubits (inference, moderate confidence).

- The matrix orders of A5-219 are 1 (W8 -> N-) and 2 (E8-bar -> VB) in the opening singular values.
  The fixed boundary inputs on the two witness blocks both give order 2 in selector-zero probability.
  First-order input correction exposes order 4 on E8-bar -> VB. The exact coefficients and the circuit observable
  appear in the [annihilator geometry program](../../design/annihilator-geometry-program.md#contact-order-and-state-preparation).

**Algebra: what the three PRs move.**
- PR #790 certifies h_5 = 952 for E8-bar -> N- at both primes (A5-183, A5-220). Rows A5-100 and A5-009 are reconciled
  in that PR.
- The fourth finite difference of h_1..h_5 = 21, 83, 225, 495, 952 is 11, and the K2 record's HF(k[y]/K2, 6) = 1666
  gives a second fourth difference of 11, the degree of V(K2) (projective dimension 4, degree 11). That is consistent
  with a Hilbert polynomial from degree 1, and proves nothing: with h_0 = 1 the first fourth difference is 10, and
  k[y]/K2 for E8-bar -> N- is not Cohen-Macaulay (generic-section h-vector [1, 16, 3], length 20 against degree 11, at
  both primes, `k2-cm.jsonl`), so no regularity bound supports polynomiality. h_6 = 1666 needs the degree-6 rank.
- The E8-bar -> N+ value at degree 5 is h_5 = 952 at both primes (A5-082, A5-088). The t8, t9 sign flip
  carries every J and G generator to plus or minus its N- partner at each producer prime and fixes the origin
  (`witnesses.jsonl`, sign-isomorphism rows), so F(I+) and F(I-) are isomorphic graded rings and the N- certificates
  transport; `claims_resolved.json` records them as `transported_from` once `build_registry.py` scans `n18-laptop/`.

## Folding: what it reaches and what it does not (2026-11-08)

Folding here means reading an A_5 (32-dimensional) object off A_4 (sedenion) data along the Cayley-Dickson doubling.
Each statement below carries its class; the computed ones bind to an evidence directory or are marked scratch until
their record lands.

| Statement | Class | Evidence |
|---|---|---|
| Half fold: ker L_(a,0) = ker L_a x ker L_a for every a, nullity L_(a,0) = 2 nullity L_a whenever ker L_a has a finite basis, and the same for nullity of every operand in gororoba-open (pull request 266, merged 2026-11-08) | proved | gororoba-math `rocq/quantum/CdHalfFold.v` (`RealHalfFoldDimension`); gororoba-open `CDPureDoublingKernel.v` (`pure_doubling_nullity`) and pull request 266 (`doubling_nullity`) |
| Mixed fold on basis pairs: n_2h(e_i +- e_(h+j)) = h - 4 - 2 n_h(e_i +- e_j), 0 when j = 0 or j = i; maximum D/2 - 4 | computed through D = 512 | [singular_sector_dynamics](../singular_sector_dynamics.md) |
| Twisted product: with z = x + i x' and z' = x - i x', the 32-coordinate W8 ideal is J(z) + J(z'), J the sedenion zero-divisor ideal; dimension 24, degree 16, Hilbert numerator N_J(t)^2 | generator-level ideal equality proved in Rocq (`W8_ideal_exchange` of gororoba-math `rocq/quantum/CdTwistedProduct.v`: Re f, Im f and f(z), f(z') generate one ideal over any ring holding i and 1/2); the disjoint variables of J(z) and J(z'), the product of varieties, dimension 24, degree 16 and the Hilbert numerator computed at p = 32009 and 32003 | ledger A5-223, [cd-twisted-product](../../evidence/cd-twisted-product/README.md), [a5-w8-twisted-product](../../evidence/a5-w8-twisted-product/README.md) (mutation controls: one flipped sign of i breaks both containments) |
| Restriction to the sedenion coordinates is the diagonal z = z' and returns J; J is the radical of the A_4 Pfaffian ideal PB, not PB | computed at p = 32009 | ledger A5-222 (status refuted for the claim that the restricted ideal equals PB; the row records what holds), [a5-w8-a4-restriction](../../evidence/a5-w8-a4-restriction/README.md) |
| Nullity sum rule n_32(x) = n_16(z) + n_16(z') | refuted: holds at 800 QRNG-seeded random points (200 each on W8, the diagonal, off W8 and generic), fails on 480 of 512 mixed basis pairs | ledger A5-224, [a5-w8-twisted-product](../../evidence/a5-w8-twisted-product/README.md) |
| On every mixed basis pair n_16(z) = n_16(z'), and (n_32, n_16) takes four values: (0,0) x32, (0,8) x60, (4,4) x168, (12,8) x252; on the 420 pairs with i, j >= 1 and i != j, n_16(z) = 8 - n_16(e_i +- e_j), so n_32 = 2 n_16(z) - 4; the exceptions are i = 0, j = 0 or i = j (92 pairs), where n_32 = 0 | proved from the doubling recursion and the complex two-term law (512 of 512 computed; ranks over Q agree with F_32009) | ledger A5-225, [a5-w8-twisted-product](../../evidence/a5-w8-twisted-product/README.md) |
| The twist splits the fiber ring: k[y]/K2 of W8 is a tensor product of two algebras on 12 fiber generators each | refuted by Macaulay's bound: a tensor product A (x) B of two 12-generator algebras has h_2 = h_2(A) + h_2(B) + 144 (the 12 x 12 cross monomials), so h_2 = 156 forces h_2(A) + h_2(B) = 12, which caps h_3 at 167 against the measured h_3 >= 551 | ledger A5-235; A5-139 (h_2 = 156) and its receipt `a5-w8-receipt-p1` (generator and relation counts); findings note "A value below the count" |

What folding reaches. The nullity of every half operand, from one level down; the nullity of every two-term basis
element, through the mixed rule (a reflection n -> h - 4 - 2n, which is why the support of the spectrum is palindromic); and the
geometry of the W8 component (its dimension, degree, irreducibility and Hilbert series come from the 16-variable
ideal J in seconds instead of a 32-variable computation). These are the points of the nullity atlas whose values are
known exactly before any rank computation, and they are the operands a hardware probe can use with a known answer.

What folding does not reach. The nullity of a general element: the sum rule fails, and the four-cell basis spectrum
shows the passage across the twist is nonlinear. The strata that are not products: E8-bar has mu' nonzero
(strata record, "R_8 = W8 u E8-bar"), so it lies off the doubled-cone picture, and Iso and X are not built from it.
Ideals and Hilbert functions across the restriction: A5-222 shows they differ while radicals agree. The fiber
ladders h_d: the product does not lift to k[y]/K2, so the degree-6 computations (Iso, W8, E8-bar at N = 19 to 22)
keep their size; their cost is the export of k[t]/(J + m^N), which folding has not touched.

The twisted-double conjecture after review ([Codex final report](../../archive/reviews/fold-32d/review-codex-final-report.md),
checked against the records). The W8 closure is the i-twisted double of the sedenion zero-divisor cone: the ideal
equality, dimension 24, degree 16, the squared Hilbert numerator and the diagonal restriction to J survive. The
generator equality holds over every ring containing i and 1/2 (`W8_ideal_exchange`, proved); dimension, degree, the
numerator and the restriction are computed at p = 32009 and 32003 and stay F_p statements. Faithfully flat descent
from Q(i) to Q would carry a Hilbert series known over Q(i), and none is computed there (roadmap item 10 of the
findings note). The strengthening that W8 nullity is a function of the
pair (n_16(z), n_16(z')) is refuted on W8 itself: on the real slice a W8 point is a half operand, whose L is block-diagonal
with blocks L_z and R_z (gororoba-open `zero_upper_half_matrix`, a field-generic identity) and rank R_z = rank L_z for
pure z, so n_32 = 2 x 8 = 16 when the F_p factor has nullity 8 (ledger A5-226, [a5-w8-twisted-product](../../evidence/a5-w8-twisted-product/README.md#w8-pair-table); exact over Q(i) at the witnesses
x = e_1 + e_18 (n_32 = 12) and z = z' = e_1 + i e_2 (n_32 = 16)), while the 168 mixed basis pairs on W8 read
n_32 = 12 at the same pair (8, 8) (A5-225); the relative position of the two factor kernels carries information their
dimensions do not. Seeded W8 classes (ANU draw 2026-11-08T170257Z, values 7 and 8) give the rest of the pair map: (4,4) -> 8,
(4,8) and (8,4) -> 10, (4,16) and (16,4) -> 20, (8,16) and (16,8) -> 22, (16,16) -> 32. At (8,8), independent
random deep points read 12 (64 of 64); 16 occurs on the diagonal, on the sedenion conjugate z' = -z and on 2,016 of
the 28,224 ordered pairs of basis-type deep points, where a rule fitted to that enumeration (p xor q = p' xor q' with a
sign condition) has no held-out test yet; the Gaussian conjugate e_a - i s e_b reads 12. The generic-stratum sum
relation n_32 = n_16(z) + n_16(z') holds on an open dense set (A5-227) and fails at x = e_1 + i e_26, where both
coordinates have nullity 4 and n_32 = 12; the exact rule sums over two bordered blocks (A5-767). The product does not decide A5-218 or the degree-30 W8 component C30, because
those live in V(K2) of the fiber ring, not in the base. The factor swap z <-> z' is (x_low, x_high) -> (x_low, -x_high)
and is not the equality of character blocks 2 and 3 seen in every W8 run; that equality has no located proof, and a
proved block swap would save at most 4/3 of the products, rank and closure, not the export.

Quantum and free resources. No quantum allotment shrinks the N = 19 export: it is exact linear algebra over F_p with
a forecast near 137 GiB, and the free quantum tiers (Open Quantum Spark, IQM Resonance, Quantum Inspire, Quandela) run
circuits of at most a few hundred qubits with sampling noise. The always-free classical hosts in gororoba-infrastructure
(its host chart and cloud pages) hold 24 GiB or less. Their role is the
hardware side of the atlas: an operand whose nullity folding fixes exactly (a half operand, a two-term element) is a
probe with a known ideal value and a mutation that changes it.

## A Lorentzian slice with an explicit kernel frame (2026-11-26)

On the slice y = sum x_a e_a + t e_26 of A_5, a in {1, 3, 4, 5, 6, 7}, the nullity is 0 off the cone r^2 = t^2 and 4
on it, and the kernel on the cone is the explicit frame (t - K(x)) T, T = span(e_2, e_8, e_18, e_24) (rows 612 to 614;
[evidence](../../evidence/a5-null-slice-boost-algebra/README.md)). The defects K_a carry the so(6,1) relations (613),
while no boost acts covariantly on L_y (615), so a Lorentz reading of the slice stops at the defect operators.

- measured: the operand e_1 + e_26 of `gororoba_quantum/pathion_kernel_map.py` is the cone point x = e_1, t = 1 of
  the slice. The full kernel map on ibm_fez left it unresolved (23 of 32 signs); the coset-block map read
  N_hat = 4.25 on ibm_fez and 4.28 on ibm_marrakesh, 4.02 and 4.05 after readout correction, with 32 of 32 signs
  ([findings](../../../results/live/PATHION_KERNEL_MAP_FINDINGS.md)). The runs read a nullity count and contrast
  signs. The defect K_1 is the symmetric part of the module's signed permutation L_1^T L_26, whose aligned pairs are
  the support of K_1. No new operand is proposed.
- hypothesis (row 630): the complex strata become device observables through Hermitian involutions built from the
  same signed permutations: for anticommuting tables the kernel of L_(e_a + i e_b) is the +1 eigenspace of the Hermitian involution i L_a L_b (row 629), and for e_1 + i e_26 that holds only on ker K_1, so a kernel
  map with selector phase i and orientation phases +-i s_k reads N = 16 at e_1 + i e_3 and N = 12 at e_1 + i e_26,
  by the complement law N(e_a + i e_b) = 16 - N(e_a + e_b) of row 629, the sector split of [singular sector dynamics](../singular_sector_dynamics.md) read on S-. The exact statevector
  confirms it on all 465 pairs, and the complex map is the real map with two S gates and the same cz count (rows 630
  and 631, [record](../../evidence/a5-complex-kernel-map/README.md)); a device reading (row 632) needs its own written
  case.
- The second record ([evidence](../../evidence/a5-null-slice-associator-envelope/README.md), rows 622 to 628) adds
  the strata a hardware estimator could not reach on the real slice: nullity 12 and 16 appear only where the
  Euclidean form r^2 + t^2 vanishes, which needs complex or modular coefficients.

## Roadmap

1. Done 2026-11-08: the Iso k = 4 rows read on with two independent form families at both primes (row 217), and row
   067 survives as an F_p statement. Remaining strengthening: a genericity witness or a bound on deg(E0) that turns the
   reading into a certificate.
2. Iso characteristic zero (task umbrella, rows 042 and 073 to 075). Hypothesis: a two-prime rational reconstruction
   of the slice witness lifts the statement. Reduction mod p can change the analytic spread, so the lift needs its own
   argument.
3. A branch-count variant of the ladder for same-dimension components (W8 degree 30, E8-bar -> VB degree 3), with the
   X and E8-bar arc certificates as controls.
4. A hardware arc-probe case on the four-term lines of rows 208 and 209, one with the doubling N+ end. Its first
   step is an observable-specific noisy forward model of contrast against b. The retained IBM sign circuits encode
   unit-magnitude coefficients and Ascella's mesh sets real coefficients. The four-qubit weighted block sets b
   continuously with a selector rotation. The candidate measurement compares the corrected and fixed inputs against
   the [two predicted survival laws](../../design/annihilator-geometry-program.md#contact-order-and-state-preparation).
   A written case and owner approval precede a hardware scan.
5. Close the running acquisitions:
   - the Tuna-17 6-CZ null-block case ran (PR #789) and its preregistered rule read unresolved_batch, so row 186 stays
     a hypothesis; a rerun needs the q11 guard below. Its design separates dropout from the bounded over-rotation, with a
     post-schedule q12 correlation left open; the registry claim `hw-tuna17-pathion-six-cz-null-blocks` holds the
     decision and its numbers;
   - the IBM 64D/128D wide case (PR #788) reads the doubling ladder's top elements on two devices; the covariance-aware
     reanalysis is retained and the registry claim `hw-ibm-pathion-wide-coset` holds the verdicts (ibm_kingston passes
     every rule, ibm_fez fails eight), with the implications for the tower and the A_5 program classified in the
     [pathion kernel map](../../evidence/pathion-kernel-map/README.md#what-the-64--and-128-dimensional-readings-imply).

### Remaining computations by host (2026-11-08)

Costs come from retained runs: the E8-bar N = 18 degree-5 rank took 93,763 s at 35.4 GiB on the laptop (PR #790); the
W8 N = 16 degree-5 receipt-bound rank took 2.18 h at 24.9 GiB on an FX4mds_v2; the Iso N = 16 degree-5 rank took
about 1,060 s at 11.3 GB; the Iso k = 4 slice took 486 s at 304 MB. Kaggle CPU sessions end at 12 h. A forecast is
labeled as one.

| Item | Computation | Expected cost (basis) | Host |
|---|---|---|---|
| Iso degree 6 (rows 119, 125) | receipt-bound truncated rank at d = 6, about N = 19 | forecast 2 to 4 h, 13 to 23 GiB (trends forecast; untested receipt path) | laptop after a pilot; Kaggle fits; FX4 fallback |
| E8-bar -> N- degree-4 control at p = 32029 | truncated rank at d = 4, N = 18 | hours (the p = 32009 control) | laptop |
| E8-bar -> N+ degree 5 (rows 082, 088) | done: transported from N- by the t8/t9 sign isomorphism (`witnesses.jsonl`) | none | none |
| W8 degree 6 | receipt-bound rank at d = 6, N = 19 (the 3d + 1 law), target 8,624 | measured on the laptop 2026-11-08: Singular standard basis 2,774 s at 0.49 GB (export kept, 109 MB), preflight 375.62 GiB (D = 235,543), so `--max-gb` must exceed 375; peak RSS forecast 137 GiB from the W8 fit, about 160 GiB from the degree-5 receipt ratio 24.9/58.9, low confidence; 17 to 20 h. The earlier 40 to 70 GiB figure scaled the product count only and is withdrawn | FX12mds_v2 (252 GB, $1.641/h) with `--max-gb 380` on the forecast, or E48ads_v5 (384 GiB, $3.144/h) clearing the preflight; a proof that C30 lies in the fiber removes the run |
| E8-bar degree 6, h_6 = 1666 | rank at d = 6, about N = 21 | forecast multi-day, about 50 GB receipt-bound | FX4 with its shutdown schedule moved (A5-205); no other host |
| Same-dimension components (A5-218) | branch-count variant, validated on a small E8-bar control first | unknown until implemented | laptop or Kaggle for the control |
| Scheme-theoretic A_4 restriction of W8 | done: refuted for ideals, holds for radicals (A5-222); PB primary decomposition stalled at 3600 s | seconds for the decisive checks | laptop |
| PR #788 reanalysis | done: covariance-aware intervals from the retained per-shot records (`results/live/pathion_wide_coset_analysis.json`) | none | none |
| Tuna-17 rerun of row 186 | the [injected-rotation scan of b0](../../../results/quantum_inspire/cases/pathion_null_rotation_scan_tuna_17/CASE.md): 21 batches with a readout admission around every data batch | 43 to 48 min execution plus queue; owner approval | Tuna-17 only |
| Characteristic zero | good-reduction argument for J, K2 and the receipts | proof work | none needed |

No available host finishes the 23-variable Iso chart, the Rees route of E8-bar -> VB (209 GB without finishing) or a
full W8 standard basis (out of memory at 77.8 GiB on an 84 GB VM); those routes stay closed.

The pinned five-provider (`ibm`, `iqm`, `kaggle`, `quandela`, `quantum_inspire`) provenance join, `A5-242` boundary
confirmation, and tightened Tuna-17 raw-shot timing gate live in
[a5-qpu-granular-data-audit.md](a5-qpu-granular-data-audit.md).
