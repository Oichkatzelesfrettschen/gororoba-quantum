# Review of the stiffness continuation and the compact QI window (pull request 1170)

Pull request 1170 adds `scripts/cataldo_stability_continuation.py` (the even C = 10 pair of the stiffness law
tracked to the real-mode threshold, the odd branch at C = 10, the finite-part norm) and `scripts/cataldo_qi_compact.py`
(a compact sampling window matched in flat bound, the first-order curvature term of Kontou and Olum, and the static
zero-mode gate), with their records under `docs/evidence/cataldo-stability-continuation/` and section 4 and findings
3 and 7 of [the reconciliation note](../../../notes/topics/casimir-wormhole-zpe-reconciliation.md).

The owner chose three local reviewers: `codex` (gpt-daybreak-blue, high effort, read-only sandbox, MCP servers off
except arxiv and zbmath), `grok` (MCP calls denied) and `agy` (`gemini-4-hydrogen-high`), on one brief of seven
claims with falsifiers, at head 6ae3bf8f8. The Advisor reviewed last. The raw reports carry local paths and stay
outside the repository; this record lists each finding they raised.

## Findings and dispositions

1. `regularized_norm` kept a Newton root below the real axis and applied the outer-flux correction only for
   Im(s^2) > 0, and `validate()` read every row with Im(s^2) <= 1e-8 as a real control, so the C = 105/32 rows
   passed as real modes (codex, grok, agy). **Fixed in 851475152**: the root is conjugated, the correction applies for
   any nonzero Im(s^2), and a row is real only when Im(s^2) is exactly zero.
2. `validate()` left out the predictor error, the stop of each anchor leg, the bracket and wide root counts, the
   threshold and the tail (codex with mutants, grok, agy). **Fixed in 851475152 and e0e36db54**: the predictor
   error, the Newton distance against Im(s^2), the leg stops, the end counts with their phase sampling (largest
   step 0.45 rad), the threshold root against the zero crossing, and the numeric tail against the closed form are
   gated, and `test_record_validates_and_its_mutants_fail` feeds six mutants of the record to `validate()`. The
   winding sampling of each step, the log slopes and the continuity of N_fin stay ungated; the bracket about the
   stop row samples at phase steps up to 1.58 rad and counts as a Boundary, with isolation resting on the end
   counts.
3. The note stated one unstable even mode on [3.2, 10] as a result (codex, grok, agy). **Fixed in 851475152**: the note
   states one tracked eigenvalue, real below the threshold and complex above, and that uniqueness rests on local
   root counts only.
4. Several note figures were absent from the record (-4.057 at C = 3.325, the Dirichlet root at C = 3.45, the 0.05
   percent hold at C = 3.3, an earlier 0.99-gate run) and the Lagrange identity was quoted at y0 = 1e-4 and to
   1e-4 (grok, agy). **Fixed in 851475152 and e0e36db54**: C = 3.3 is an anchor of the record, the note quotes
   record values, and the overlap deficit per squared step is computed from the record rows.
5. The track holds 72 accepted steps and the start row, not 73 steps, and its first step has no predictor test
   (codex). **Fixed in 851475152** in the note.
6. "In any variable" exceeded the rescaling shown (codex). **Fixed in 851475152**: the bound statement is restricted to
   regular real rescalings X = h Z.
7. "Im(s^2) equals the outer flux over N_fin" is singular for a decayed mode (agy). **Fixed in 851475152**: the note
   writes Im(s^2) N_fin = outer flux.
8. The outer tail has a closed form, l^2 V -> C^2/64 - C/8 + 6 (codex, agy by a SymPy expansion), and the threshold
   is the root of W(s^2 = 0; C) = 0, about 3.277023 (codex, agy). **Adopted in 851475152**: `tail_exact` and
   `threshold_root` enter the record and `validate()` compares them with the numeric tail (2e-4 apart) and with
   the line of Re(s^2) (1.4e-7 apart); the note labels the closed form as derived in review and checked
   numerically.
9. Two unmarked tests exceeded the 18.6 s budget of the hosted `tests` check (agy, from job 145445956467).
   **Fixed in 851475152**: they carry the audit mark; the fast tier keeps the record and tail tests, and the
   hosted checks pass at 9a770b27b.
10. A flipped outer-flux sign passed the C = 10 neutral-norm test (codex, grok). **Fixed in 851475152**: the audit test
    runs at C = 4, where the raw finite part is -0.28 of its scale.
11. `odd_scan` could read an overflowed W as sign changes for s^2 >= 12 at l_out = 300 (agy). **Fixed in 851475152**:
    a non-finite W fails the scan; the recorded scans stop at s^2 = 4.
12. Measured values in source comments lacked their evidence class (codex, grok, agy). **Fixed in 851475152**.
13. `up.subs({})` in `cataldo_qi_compact.py` was a no-op (agy). **Fixed in 851475152**; the `--check` of
    `qi_compact.json` still passes.
14. The body of 056ccefa4 carries a 73-column line and says the norm "vanishes" (codex, grok). **Boundary:** the
    commit is pushed and history is not rewritten; the note carries the calibrated statement.
15. Claim 6 (odd branch) holds only as "no growing odd mode found within these checks" (codex). **Boundary:** the
    note already says so; the pull-request body is corrected.
16. The Newton step of 1e-7 exceeds Im(s^2) at the last steps (grok), and Im(s^2) = 6.3e-10 at C = 105/32 lies
    below the anchor spread bound of 1e-5 (Advisor). **Fixed in e0e36db54**: a step's Newton distance must lie
    below a twentieth of Im(s^2), and each anchor gates the spread of Im(s^2) over the variants that keep the
    throat start (0.11 percent at C = 105/32).
17. From C = 4 down the mode peaks at l_out and the overlap on l <= 150 does not see the outer region (grok).
    **Boundary:** stated in the note; the Newton distance, the predictor, the winding count and the variants at
    2 and 4 times l_out carry branch identity there.

## Advisor

The Advisor read the transcript after the three reports and the fixes of 851475152. It upheld dispositions 1, 3, 5,
6, 7, 10 to 14 and 16, and required before the others stood: a gate on Im(s^2) at the last anchor, a narrower
statement of what `validate()` gates, record values in place of an estimate of the overlap deficit, the
provenance of the closed-form tail, a corrected pull-request body, and hosted checks read on the pushed head.
Each is done in e0e36db54 and the body of the pull request. It judged the link of the pair to the real growing mode
well supported (the direct root and the line crossing agree to 1.4e-7), with the threshold law and kappa = 1 left
as hypotheses. The byte-equality `--check` of the record at 9a770b27b: PASS on the workstation (scripts and record bytes equal to that head).

## Hosted review

`@Codex review` on e755dc0a9 raised one finding: `derivative_scale_estimate()` and `riemann_scale()` looped
serially over independent components, against the rule of `AGENTS.md` that such loops run through `parallel.py`.
**Fixed in 9db0bb3a0**: module-level workers `_derivative_component_max` and `_riemann_pair_max` run through
`ordered_map`, the Christoffel symbols are built once per worker process, and the maxima are reduced after collection;
`cataldo_qi_compact.py --check` of `qi_compact.json` passes on the unchanged record bytes.

## Owner wording round (2026-12-05)

The owner held the pull request for one wording fix. A non-real s^2 has a square root with Re(s) > 0, so the tracked
pair grows at every tracked C and Re(s^2) crossing zero is not an instability threshold. The continuation ends at
C = 3.28125 with Im(s^2) = 6.3e-10 still resolved, and no sample lies between that step and the neutral root at
C = 3.277023, so the agreements of the Re(s^2) line with the neutral root and with the real root at C = 3.2 corroborate
the link to the real growing mode without identifying the branch. This supersedes the Advisor's judgment above that the
link is well supported, and the reading of disposition 3 that the branch is one eigenvalue real below the threshold.
The note (findings 3 and 7), the evidence README and the pull-request body now state the endpoint resolution of
Im(s^2), the branch connection and uniqueness as open, and the relaxed match tolerance; the record and the scripts keep
their bytes.
