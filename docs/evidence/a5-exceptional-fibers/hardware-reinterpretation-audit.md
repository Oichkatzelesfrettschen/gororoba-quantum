# Reinterpretation audit of the retained hardware runs against the newer A_5 results (FC-038)

This audit answers pool row FC-038. It maps each hardware-backed findings row of [the findings ledger](README.md) to the newer rows that bear on it, and gives each a verdict: confirmed, refuted or unresolved. It was read on 2026-11-30, read-only, with the exact checks run on the compute workstation: the verdicts at gororoba-quantum 2cba33710, and the row set recomputed at 9640afd2d.

## Row set

The ledger's `kind` column never names hardware, so this audit selects rows by text, in three groups (48 rows):

- **38 rows name the hardware.** Their claim, status, basis, evidence or falsifier names ibm_fez, ibm_kingston, ibm_marrakesh, Heron, Garnet, Tuna-17, Ascella or Quandela, or cites a run under `results/`. The mechanical match gives 40 rows. Two of them are dropped: A5-327, a computer-algebra run, and A5-720, a bearing row.
- **3 rows analyze the retained IBM runs without naming them:** A5-233, A5-240 and A5-266.
- **7 analytic rows concern the measured operands and have no run:** A5-207 to A5-212 and A5-219.

The last two groups come from reading, not from a stated rule, so they may be incomplete.

Rows left out: A5-238 (estimator algebra, no run), A5-178, A5-243, A5-262, A5-317, A5-359, A5-630 and A5-631 (analytic), A5-651 and A5-659 (they name the module `hardware_orbits.classify` only), and the bearing rows A5-684, A5-688 and A5-720.

## How the newer results bear

- **Scalar mutations (A5-684 to A5-695) and the identifiability record (A5-720).** Real kernels, nullities and strata are the same in every B_t with t != 0 (A5-684, A5-685). So are the ideal Fez selector contrast N/16 and the complex nullities of pure operands (A5-688, A5-720). The sign network is scaled by t (A5-648, A5-693).
  - An audit computation, in exact Fractions with `a5_scalar_mutation.left`: the sign pattern of K = L_i^T L_j for 8 two-term operand pairs equals that of A_5 at t = 1/2 and 2. At t = -3 the pattern differs in the index-0 row and column, as the reflection D_t of A5-685 predicts.
  - The sign pattern of L_x for 22 pure operands equals A_5's at t = 1/2, 2 and 3. At t = -3 it does not flip globally: a check run on review of the ledger change (exact Fractions, 50 pure operands, not retained) finds the entries outside the index-0 row and column flipped and those of the index-0 row and column kept, as the factor t / (d_a d_b) of the congruence predicts.
  - The nullity sharing is proved (A5-684, A5-685). The sign-network checks were computed during the audit and not retained, so their reach is a hypothesis. For t = 1/2, 2 and 3 they suggest that the nullity and sign-network readouts are shared by every B_t with t > 0. A5-648 and A5-693 prove the cocycle relation and the congruence, not the compiled SELECT sign network, and the compiled circuits were not compared. Review of the ledger change (QPU-136) found that the operator sign pattern follows from A5-693 for every t > 0: D_t multiplies the real coordinate by t > 0, so each entry of L^(t)_x = t D_t^-1 L_x D_t^-1 at a pure x, and of K for a pair of units, is the A_5 entry times a positive factor. Ledger row A5-726 retains that check ([select-sign record](../a5-select-sign-mutation/README.md)). Every basis product of B_t is a signed monomial in t, so the patterns of L_x, of K and of the SELECT table equal A_5's for every t > 0 and equal them up to the gauge S = diag(-1, 1, ..., 1) for every t < 0. The compiled circuits reproduce their recorded ideal laws on every replica region, and the B_t design reads the same law for every signed member at every t != 0 of the grid. The cocycle-free controls depart at t < 0 through the orientation oracle alone.
- **Zero-product jets (A5-700 to A5-721).** They bear on no hardware readout. Each readout is a function of L_x0 alone, and the jets concern the pair scheme at (x0, y0). The measured VB operand e_1 + e_18 and the unobstructed V operand e_1 + e_24 both read nullity 12, so the obstruction is invisible to these readouts, consistent with A5-232.

## Verdicts

| Rows | Run | Newer rows | Verdict | Reason |
|---|---|---|---|---|
| A5-179 | ibm_fez full map, `results/live/2026-11-06T183538.809814Z` | none | confirmed | device-noise refutation, with no algebra content |
| A5-180 | same run | A5-606, A5-648, A5-684, A5-688 | confirmed | the reproduction of the cd_core signs holds, and the twin is a bit-4 exchange (A5-606); the sign network is shared by B_t, t > 0, and up to the gauge S for t < 0 (A5-726) |
| A5-182, A5-192, A5-230 | Fez and Marrakesh coset blocks; Fez and Kingston parallel placements | A5-606, A5-684, A5-688 | confirmed | real nullities are mutation-invariant, and the twin lines are bit-flip controls |
| A5-193 to A5-198 | same runs | none | confirmed | null-operand offset, readout asymmetry, drift and crosstalk |
| A5-199 | IBM against Ascella block classes | A5-693 | confirmed | flat +-1 blocks; the sign pattern is B_t-invariant for t > 0 |
| A5-213 | IBM rank-sector run, `results/live/2026-10-13T032011.664435Z` | A5-651, A5-684 | confirmed | real nullities; the path parameter t is a different symbol |
| A5-228, A5-229, A5-231, A5-232, A5-233, A5-234, A5-239, A5-240, A5-241, A5-266 | five retained IBM runs | none | confirmed | estimator algebra and device bias; A5-232 stays refuted |
| A5-242 | ibm_kingston merged run, `results/live/2026-11-28T053047.595383Z` | A5-606 | unresolved | as the row states; neither falsifier fires |
| A5-184 to A5-187 | Tuna-17 coin series and the one-CZ case | A5-684, A5-688, A5-693, A5-726 | confirmed | the sign network is read as stated but is not specific to A_5; A5-185 stays refuted |
| A5-188 to A5-191, A5-200 to A5-204, A5-372 | Ascella jobs | A5-693 | confirmed | a programmed mesh confirms its programmed matrix; A5-202 stays open |
| A5-206, A5-211, A5-212 | orbits of the measured operands | A5-359, A5-659, A5-669 | unresolved | the Garnet case lies outside the enumerated programs; A5-206's falsifier fires only if a Garnet operand lies in Iso, X+, X-, V^a+-, N+, which is undecided because `classify` takes real terms only |
| A5-207 | V(Q) and V(G) membership | A5-684, A5-720 | confirmed | membership is a property of the operand; A5-684 keeps the real kernels for t != 0 (corrected on review of the ledger change) |
| A5-208 to A5-210, A5-219 | probe-candidate arcs and singular-value orders, no run | A5-651, A5-652, A5-684, A5-693 | confirmed | strata statements; the D_t congruence should keep the vanishing orders (inference for A5-219) |
| A5-669, strata | IQM Garnet job 01a22041 | A5-685, A5-688, A5-720 | confirmed | the readback matches; pure-complex nullities are shared by every B_t, so this observable cannot separate A_5 from B_t |
| A5-669, s124 residual | same job | A5-720 | unresolved | 5.64 standard errors from the case prediction; the three estimates share one null reading |
| A5-632 | no run, open | A5-669, A5-685, A5-688 | unresolved | a Heron reading of the complex map would also be mutation-invariant |

No row is refuted by a newer result. A5-206 waits on the classification of the Garnet complex operands over Q(i). Apart from A5-232, refuted on 2026-11-08, no hardware row claims an A_5-specific discrimination.

## Wording that overreaches

Each item narrows a reading and changes no number. The ledger edits land in a later change, one row per item.

1. **A5-184:** "reads the A_5 sign network". **A5-180:** "one compiled A_5 SELECT ... reproduces the cd_core sign network". Both need a note that the network is shared by every B_t with t > 0, and up to the gauge S for t < 0. That sharing follows from A5-693 for the operator sign pattern (section above), and A5-726 retains the check, with the compiled IBM circuits. For A5-180, the twin e_17 - e_2 is the primary with the bit-4 states exchanged (A5-606), a control and not a second operand.
2. **A5-192:** "all 32 signs of each of eight operands". The eight readings are six operands, the cocycle-free control and the bit-4 exchanged twin.
3. **A5-182:** "twin difference 0.008 and 0.014". These are bit-flip controls (A5-606).
4. **A5-372:** "does not discriminate A_5 from A_4". Add "or from any scalar mutation B_t" (A5-693).
5. **A5-669, the s124 sentence:** it also lies 5.64 standard errors from the case prediction, and the three subtracted estimates share the s808 null reading.
6. **A5-206 and A5-212:** the Garnet complex case is "a hardware case outside the enumerated programs" in A5-206's falsifier. The falsifier fires if a Garnet operand lies in Iso, X+, X-, V^a+- or N+. e_1 + i e_3 has complex nullity 16 (A5-630, A5-631), but its scalar i lies outside the doubling coordinates z_k = y_k + i y_(16+k) in which A5-357 and A5-359 define the strata, so its stratum does not follow from the nullity. "No measured operand lies in N+" (A5-206, A5-211, A5-212) needs a Garnet scope sentence until the complex operands are classified.
7. **A5-207:** withdrawn on review. Membership in V(Q) and V(G) is a property of the operand, not of the product, and A5-684 keeps every real kernel in B_t for t != 0, so the row needs no B_t sentence. The "G" that the scalar-mutation record leaves to check is the fiber tangent cone, not the hypersurface V(G) of A5-357.

The FC-038 worker also proposed changing "on a Heron device" in A5-632 to "on a device". That edit is declined: A5-632 is an open prediction for Heron, and the Garnet reading answers a different case.

## Not covered

- The prose findings documents.
- Raw run data beyond the Garnet `analysis.json`.
- A half-to-half z of 4.56 for the s016 complex circuit appears in that `analysis.json`, and no row names it. It is an open lead.

Review: [review record](../../archive/reviews/a5-reinterpretation-audits/README.md); ledger corrections: [review record](../../archive/reviews/a5-ledger-audit-wording/README.md).
