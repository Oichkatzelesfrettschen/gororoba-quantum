# Review record: the Riccati enclosure of the outer decaying data (gororoba-quantum PR 1224)

- **Tier.** T3 under `workspace/review_tier.py`: hard numerics, and over 300 lines.
- **Readers.** `agy` (gemini-4-neon-high) read 1bf2fc6f5 (predictions b33ffc8d3, logging 40cb9fe14, results
  1bf2fc6f5) on one brief with seven claims and their falsifiers. `codex` (gpt-6.2-sol, high, read-only, no MCP
  servers or apps) read 6ebe66217, after the corrections of the agy round, on the same claims. The owner chose the
  pair alone for this round on 2026-12-10.

## Verdicts

Both readers confirm the inward error equation de/dt = (2 L~ + e) e + D, the first-exit argument of the scalar
comparison bound, the mean-value form of the anchor mismatch on the convex parameter box, the principal-root branch for
Re s > 0, the pole set {0, -1, -4/3} with the Cauchy tail, and that 40cb9fe14 changes logging only. Both reject the
defect bound as stated (rounding at the step taken, conversion of the Q midpoints, underflow) and parts of the record.

## Findings

| # | Reader | Finding | Outcome |
|---|---|---|---|
| 1 | agy | The end-interval enclosure never required hi <= rho_j, so a step ending inside (lo, hi) extrapolated the step polynomial; hi - rho_j rounded before the ball | Fixed in e43281d52: every step snaps to hi or lo, the enclosure requires hi <= rho_j and forms ball(lo, hi) - rho_j |
| 2 | agy | The defect and tail bounds were computed at the trial step, and rho_j - h rounding lengthened the step taken | Fixed in e43281d52: the snap precedes the bounds, which are recomputed when the length changes; 95b1aadd5 adds the Sterbenz condition 2 rho_new >= rho_j |
| 3 | agy | g = 2 sre + cap and the Cauchy radius rounded to nearest | Fixed in e43281d52: both formed in balls and rounded up |
| 4 | agy | The anchor lacked eps < 1 and finite-derivative guards | Fixed in e43281d52 |
| 5 | both | The Q midpoints entered as doubles without their conversion error; products and weights below the normal range round to zero, outside the gamma factors | Conversion fixed in e43281d52 (distance from each double to its ball). Underflow fixed in 95b1aadd5: nested Horner for the weighted sum and an absolute subnormal allowance in both bounds; codex's two cases now return bounds at or above the exact values |
| 6 | codex | The tracked comparison used the error at the serialized center without the spread of the polynomial over the C interval or the serialization of the center | Fixed in 95b1aadd5: L_box_rad is measured from the serialized center and added on both sides; the record states that each tracked bound encloses L at the binary64 s |
| 7 | codex | A box at its last halving was accepted above REL_TARGET, a failed box left exit 0, and the prose said "by construction" | Fixed in 95b1aadd5 (over_target list, nonzero exit, allow_nan=False) and c913bdbeb (prose) |
| 8 | both | Record numbers: 3.9e-4 for V_upper 4.05227e-4, upper bounds rounded down, 1.73e-4 absent from the record, "two stderr lines per item" | Fixed in c913bdbeb (erratum, one line per item) and 9bcba078a (bounds rounded up, the value marked as from the log with parents now recorded) |
| 9 | both | The Higham citation was not opened, and the complex-product step needs separate factors on ac, bd, ad, bc | The citation is withdrawn; the docstring carries the componentwise derivation (95b1aadd5) |
| 10 | codex | The 8.8e-5 bound is a residual of the polynomial, not a radius over a box (L_box_rad 2.32e-4 in the first box) | Stated in the reading (c913bdbeb); the count evaluates the polynomial or a smaller box |
| 11 | codex | Q1' to Q3' unscored, the first run's numbers called final | Scored in c913bdbeb: Q1' fails on a changed halving set from the earlier snap, Q2' and Q3' pass; the first run is marked historical, and Q1'' to Q4'' predict the final rerun |
| 12 | codex | The kernel conjecture's mu interval left out 3.6 < C < 4.4; C = 4 and rho_b = 36 unsampled; the log-derivative needs the derivative of K | Fixed in c913bdbeb: mu in [sqrt(6), 2.562], grid extended (largest ratio 1.2467), conjecture weakened to c <= 4/3, derivative gap stated |
| 13 | agy | _kron unused, shifted ignores n_max, comment errors (D', the 1e-2 shift, C exact, the sqrt claim) | Fixed in e43281d52 |
| 14 | agy | Commit bodies of b33ffc8d3, 40cb9fe14 and 1bf2fc6f5 exceed 72 columns | Boundary: published history keeps its bytes (no force-push); later bodies wrap at 72 |
| 15 | codex | The kernel commit body says the sample bounds the sector | Boundary: commit history stays; the record and the script call it a sample |
| 16 | both | Inward extension to rho near 1 and the cost of the error-bounded count | Carried to item 1 of the work row as its cost estimate; outside this change |

## Reruns

The corrected rerun from e43281d52 and the final rerun from c913bdbeb are scored in
[outer-tail-riccati.md](../../../evidence/cataldo-stability-continuation/outer-tail-riccati.md), predictions first.

## Confirmation

One `agy` pass (gemini-4-neon-medium) read `git diff 1bf2fc6f5..9bcba078a` on a seven-claim brief. It confirms the
componentwise rounding derivation and the underflow allowances, the step logic with the Sterbenz condition, the
tracked comparison with L_box_rad from the serialized center, the scoring of the corrected rerun, the order of the
predictions Q1'' to Q4'' before their run, and the kernel conjecture against its record. Its findings and their
outcomes:
- a failed box or a nonfinite bound raised in json.dumps before the record was written: fixed in 89fff5971 (nonfinite
  values written as null, per_end skipped without boxes);
- Q1'' printed its reference maxima to four digits, coarser than its 1e-6 tolerance: the final scoring reports both
  readings;
- row 8 above credited c913bdbeb with edits of 9bcba078a: corrected.

## Final rerun

Q1'' passes against the rerun's record values and fails against the four-digit values it printed; Q2'' and Q4''
pass; Q3'' fails on three tracked bounds that moved by up to 2.83e-5 relative. A diagnostic run of
the previous script on the same aarch64 host reproduces the final values to 4.7e-11, so the movement comes from the
change of host, not from the code (outer-tail-riccati.md, "Results of the final rerun").
The 14 tracked centers are bit-identical on the two hosts, so the enclosures overlap on every row. A trace at
self-test scale finds the first difference in numpy.convolve, which the defect bound uses; the Taylor coefficients
agree bit for bit.

No reader has read 89fff5971 (the record of a failed box), d4af2527e and later (the final-rerun text), the merge of
main (290e226e2, ee3fae778) or the even-count probe (b9a194875, b658fcb14); the Advisor reads them last.

## Advisor and hosted round

The Advisor read the branch last, through the merge of main and the even-count probe, in two passes; its requests
(the cross-host overlap check, the probe record with its script, the numpy.convolve trace, the byte replay, the
record wording) are carried out above. A second run of c913bdbeb on the aarch64 host wrote identical bytes (sha256
c891f4f4). The hosted Codex round on 26c96fb24 (one round, requested by scripts/codex_review_request.sh) ended clean
at 04:45 UTC on 2026-12-11.
