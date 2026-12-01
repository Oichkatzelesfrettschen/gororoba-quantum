## Review verdict: REQUEST CHANGES

The central one-job measurement survives recomputation. The boundary and provenance claims do not.

### Findings, ranked by consequence

1. **SERIOUS — PROVED: the boundary-completeness claim is false.**

   research_state.json:17473 (`docs/state/research_state.json:17473`) omits:

   - The historical producer’s source mismatch and successor-commit identity from CASE-correction.md:10 (`results/live/2026-11-28T230656.807321Z/CASE-correction.md:10`).
   - Rule 2’s `[0.235, 0.265]` band and `0.015` bias criterion.
   - Rule 3’s `0.45` signal floor.
   - Rule 4’s `[0.47, 0.53]` mean and `[0.45, 0.55]` block limits.
   - Rule 5’s `[0.4, 0.6]` void band.
   - Rule 6’s prohibition on resubmission, all stated at CASE.md:43 (`results/live/2026-11-28T230656.807321Z/CASE.md:43`).

   The boundary also assigns `0.443` to “replica 8.” The retained identities are zero-based: `0.4430999756` belongs to prefix `r7_`, the eighth ordinal replica; record index 8 reads `0.4803771973`. Name it “the eighth replica, index 7.”

   “One placement” is likewise ambiguous: the record contains one fused placement selection comprising 14 distinct physical replica layouts.

2. **SERIOUS — PROVED: the hardware evidence does not independently establish the algebraic nullities.**

   research_state.json:17469 (`docs/state/research_state.json:17469`) moves from threshold classifications to Cayley–Dickson nullities, while `assumptions` and `depends_on` remain empty at research_state.json:17496 (`docs/state/research_state.json:17496`).

   The hardware measured circuits whose signs the client computed. The nullity interpretation separately depends on:

   - Each 2×2 block equaling the corresponding restriction of `left_mult_matrix_exact`.
   - The aligned-block count equaling the exact matrix nullity.
   - The historical source bytes from commit `882f78998`, because the run record names `fc1a3ff40` with modified sources.

   The relevant exact checks exist at test_pathion_gram_moment.py:23 (`tests/gororoba_quantum/test_pathion_gram_moment.py:23`), but this claim binds neither their result nor a conformance claim carrying it.

   **Settling check:** bind the `882f78998` producer bytes and retain a passing exact block-restriction/nullity-count replay, or add an explicit dependency on an already bound implementation claim. This needs no provider run.

3. **SLOPPY — COMPUTED: rules 2 and 3 pass, but the statement reports substituted metrics.**

   Rule 2 defines one mean over 40 misaligned blocks; rule 3 defines one mean over 24 aligned blocks. research_state.json:17469 (`docs/state/research_state.json:17469`) instead reports per-operand ranges. The historical summarizer likewise emitted only per-operand means.

   Independent recomputation from `collect.json` gives:

   - 40-block null: `0.25053275`; offset `+0.00053275`; Student-t 95% interval `[0.24638566, 0.25467984]`. Rule 2 passes without a resolved bias.
   - 24-block signal: `0.47454216`; interval `[0.46443262, 0.48465171]`. Rule 3 passes.
   - First-moment pooled blocks: `[0.484375, 0.5024325]`; mean `0.49195644`. Rule 4 passes.
   - All 14 replica means remain inside the void band. Rule 5 passes.
   - All four counts equal `8, 12, 4, 0` on all 14 replicas. Rule 1 passes.

   Retain these preregistered aggregate statistics in a successor analysis artifact. The current per-operand values remain useful secondary detail.

   The visibility values are `0.8973`, `0.8979`, and `0.9434` for the three positive nullities. Visibility is undefined for the zero-nullity control, so “visibility about 0.9” needs that scope.

4. **SLOPPY — PROVED: the cited collection is not strict JSON.**

   collect.json:85967 (`results/live/2026-11-28T231158.410069Z/collect.json:85967`) and 31 later locations contain bare `NaN`. A strict Python parse returned:

   ```text
   strict JSON parse: non-RFC constant NaN
   ```

   The historical producer emitted `NaN` for the aligned mean of the zero-nullity operand. The current source omits an absent aligned mean, but the retained file is immutable. Record this compatibility limit or cite a digest-bound normalized successor.

### Claim verdicts

- **Claim 1 — MEASURED, narrowed:** every quoted measurement and threshold classification is supported. The words “only what collect shows” overreach because the rule-2/rule-3 aggregates require recomputation and the nullity interpretation requires separate source conformance.
- **Claim 2 — COMPUTED, confirmed:** all three SHA-256 values match exactly.
- **Claim 3 — PROVED false:** the boundary omits explicit case limits and the correction’s source-provenance limitation.

### Assertions beyond the evidence

The change does not establish that Kingston computes Cayley–Dickson multiplication, that the classifications persist across calibrations, or that a particular noise mechanism causes the replica spread. A source-bound exact replay settles the algebraic mapping. Additional independently calibrated runs would be required to establish persistence; this review started none.

### Data-suggested conjectures

- **HYPOTHESIS: replica variation contains a common-mode layout factor.** First-moment versus aligned-mean Pearson correlation is `0.953`; it remains `0.953` after excluding the low eighth replica.
  **Falsifier:** the relationship disappears after conditioning on circuit and calibration fields.
  **Cheapest test:** regress existing per-replica aligned means against first moments and retained qubit calibration fields, with block fixed effects.

- **HYPOTHESIS: aligned blocks divide into a circuit-orientation or sign-pattern stratum.** Several operands show alternating pooled aligned levels near `0.482` and `0.467`.
  **Falsifier:** exact selector sign pattern and routed CZ orientation explain no repeatable block-level difference after replica effects.
  **Cheapest test:** classify the existing 24 aligned circuits by selector matrix and routed orientation, then fit their retained per-replica values. A provider rerun is unnecessary for this first test.

### Verification limits

`git diff --check` passed, and the worktree remained clean. Two targeted pytest attempts stopped before collection because the read-only sandbox exposed no writable temporary directory. The numerical audit used direct read-only parsing instead.
