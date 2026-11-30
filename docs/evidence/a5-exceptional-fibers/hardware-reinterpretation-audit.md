# Reinterpretation audit of the retained hardware runs against the newer A_5 results (FC-038)

This audit answers pool row FC-038. It maps each hardware-backed findings row of [ledger.tsv](ledger.tsv) to the newer rows that bear on it, and gives each a verdict: confirmed, refuted or unresolved. It was read at gororoba-quantum 2cba33710 on 2026-11-30, read-only, with the exact checks run on the compute workstation.

## Row set

The ledger's `kind` column never names hardware. So a row counts as hardware-backed when its claim, basis, evidence or falsifier names ibm_fez, ibm_kingston, ibm_marrakesh, Heron, Garnet, Tuna-17, Ascella or Quandela, or cites a retained run under `results/`. That gives 49 rows.

Hits that were excluded:
- A5-039 and A5-333: they name compute hardware.
- A5-651 and A5-659: they name the module `hardware_orbits.classify` only.
- A5-178, A5-238, A5-243, A5-262, A5-317 and A5-359: analytic rows with no run.
- A5-630 and A5-631: they define the complex circuit only.
- A5-684, A5-688 and A5-720: these are the bearing rows themselves.

## How the newer results bear

- **Scalar mutations (A5-684 to A5-695) and the identifiability record (A5-720).** Real kernels, nullities and strata are the same in every B_t with t != 0 (A5-684, A5-685). So are the ideal Fez selector contrast N/16 and the complex nullities of pure operands (A5-688, A5-720). The sign network is scaled by t (A5-648, A5-693).
  - An audit computation, in exact Fractions with `a5_scalar_mutation.left`: the sign pattern of K = L_i^T L_j for 8 two-term operand pairs equals that of A_5 at t = 1/2 and 2. At t = -3 the pattern differs in the index-0 row and column, as the reflection D_t of A5-685 predicts.
  - The sign pattern of L_x for 22 pure operands equals A_5's at t = 1/2, 2 and 3, and flips globally at t = -3.
  - So every nullity or sign-network readout is shared by every B_t with t > 0. This is an inference for the compiled circuits, which this audit did not compare against.
- **Zero-product jets (A5-700 to A5-721).** They bear on no hardware readout. Each readout is a function of L_x0 alone, and the jets concern the pair scheme at (x0, y0). The measured VB operand e_1 + e_18 and the unobstructed V operand e_1 + e_24 both read nullity 12, so the obstruction is invisible to these readouts, consistent with A5-232.

## Verdicts

| Rows | Run | Newer rows | Verdict | Reason |
|---|---|---|---|---|
| A5-179 | ibm_fez full map, `results/live/2026-11-06T183538.809814Z` | none | confirmed | device-noise refutation, with no algebra content |
| A5-180 | same run | A5-606, A5-648, A5-684, A5-688 | confirmed | the reproduction of the cd_core signs holds, and the twin is a bit-4 exchange (A5-606); the sign network is shared by B_t, t > 0 |
| A5-182, A5-192, A5-230 | Fez and Marrakesh coset blocks; Fez and Kingston parallel placements | A5-606, A5-684, A5-688 | confirmed | real nullities are mutation-invariant, and the twin lines are bit-flip controls |
| A5-193 to A5-198 | same runs | none | confirmed | null-operand offset, readout asymmetry, drift and crosstalk |
| A5-199 | IBM against Ascella block classes | A5-693 | confirmed | flat +-1 blocks; the sign pattern is B_t-invariant for t > 0 |
| A5-213 | IBM rank-sector run, `results/live/2026-10-13T032011.664435Z` | A5-651, A5-684 | confirmed | real nullities; the path parameter t is a different symbol |
| A5-228, A5-229, A5-231 to A5-234, A5-239 to A5-241, A5-266 | five retained IBM runs | none | confirmed | estimator algebra and device bias; A5-232 stays refuted |
| A5-242 | ibm_kingston merged run, `results/live/2026-11-28T053047.595383Z` | A5-606 | unresolved | as the row states; neither falsifier fires |
| A5-184 to A5-187 | Tuna-17 coin series and the one-CZ case | A5-684, A5-688, A5-693 | confirmed | the sign network is read as stated but is not specific to A_5; A5-185 stays refuted |
| A5-188 to A5-191, A5-200 to A5-204, A5-372 | Ascella jobs | A5-693 | confirmed | a programmed mesh confirms its programmed matrix; A5-202 stays open |
| A5-206, A5-211, A5-212 | orbits of the measured operands | A5-359, A5-659, A5-669 | unresolved | the Garnet complex operands were measured after the row; `classify` takes real terms only |
| A5-207 | V(Q) and V(G) membership | A5-684, A5-720 | unresolved | G needs its own check in B_t |
| A5-208 to A5-210, A5-219 | probe-candidate arcs and singular-value orders, no run | A5-651, A5-652, A5-684, A5-693 | confirmed | strata statements; the D_t congruence should keep the vanishing orders (inference for A5-219) |
| A5-669, strata | IQM Garnet job 01a22041 | A5-685, A5-688, A5-720 | confirmed | the readback matches; pure-complex nullities are shared by every B_t, so this observable cannot separate A_5 from B_t |
| A5-669, s124 residual | same job | A5-720 | unresolved | 5.64 standard errors from the case prediction; the three estimates share one null reading |
| A5-632 | no run, open | A5-669, A5-685, A5-688 | unresolved | a Heron reading of the complex map would also be mutation-invariant |

No row is refuted: apart from A5-232, refuted on 2026-11-08, no hardware row claims an A_5-specific discrimination.

## Wording that overreaches

Each item narrows a reading and changes no number. The ledger edits land in a later change, one row per item.

1. **A5-180, A5-184:** "the A_5 sign network". The network is shared by every B_t with t > 0 (A5-648, A5-693). For A5-180, the twin e_17 - e_2 is the primary with the bit-4 states exchanged (A5-606), a control and not a second operand.
2. **A5-192:** "all 32 signs of each of eight operands". The eight readings are six operands, the cocycle-free control and the bit-4 exchanged twin.
3. **A5-182:** "twin difference 0.008 and 0.014". These are bit-flip controls (A5-606).
4. **A5-372:** "does not discriminate A_5 from A_4". Add "or from any scalar mutation B_t" (A5-693).
5. **A5-669, the s124 sentence:** it also lies 5.64 standard errors from the case prediction, and the three subtracted estimates share the s808 null reading.
6. **A5-206 and A5-212:** the Garnet complex case fires A5-206's falsifier clause "a hardware case outside the enumerated programs". e_1 + i e_3 has complex nullity 16 (A5-630, A5-631) and lies in R_16 = N+ u N- (A5-359), so "no measured operand lies in N+" needs a Garnet scope sentence until the complex operands are classified over Q(i).
7. **A5-207:** mark the V(Q) and V(G) split as unchecked in B_t.

The FC-038 worker also proposed changing "on a Heron device" in A5-632 to "on a device". That edit is declined: A5-632 is an open prediction for Heron, and the Garnet reading answers a different case.

## Not covered

- The prose findings documents.
- Raw run data beyond the Garnet `analysis.json`.
- A half-to-half z of 4.56 for the s016 complex circuit appears in that `analysis.json`, and no row names it. It is an open lead.
