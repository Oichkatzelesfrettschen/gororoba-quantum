# Threshold hypotheses at the Cataldo neutral root (PR 1190): local review

The standing reviewer pair read one brief at head 7be43f6ee: codex `gpt-daybreak-blue-latest` at medium, and agy
`gemini-4-neon-medium` as red team. The brief covered the producer `scripts/cataldo_threshold_hypotheses.py`, its
record, the predictions and results in
`docs/evidence/cataldo-stability-continuation/threshold-hypotheses.md`, the tests and the gate. Neither reviewer
changed a file.

Both confirmed the following:
- D = W / X_i removes the exp(kappa l_out) scale of the inward start.
- The robin start picks the decaying real root on every stencil point.
- The Richardson stencils and pairings are correct; agy recomputed every stored partial from the evaluations.
- The implicit-function comparison is not circular.
- Every verdict matches the JSON.

The Advisor read last.

| Finding | Reviewer | Disposition |
|---|---|---|
| The gate's derivation section omits the gate from the index's Gates line; tests/ci/test_gate_derivations.py fails | agy (blocker) | fixed: the gate is listed in docs/notes/topics/flagship-derivations.md |
| A replayed float record is neither bound nor exempt in ci/runner_image_records.json; tests/ci/test_runner_image_records.py fails | agy (blocker) | fixed: the record is rewritten in the runner image through ci/runner_image_records.py write and bound by add; its values equal the host run |
| D shares the zeros of W only where X_i != 0 at the match, and nothing guards it | codex (important), agy | fixed: the record keeps min |X_i| / (|X_i| + |X_i'|) per evaluation (0.937 at the least) and validate() requires it above 1e-3 |
| The spread between two Richardson values is a refinement sensitivity, not an error bound | codex (important) | fixed: the results name it a refinement spread and state that it does not bound the h^(mu - 1) term |
| The control uses central differences in s^2, so nothing exercises the forward stencil of the threshold partials | agy (important) | fixed: a unit test checks both stencils on a quadratic |
| "therefore continues" states branch continuation flat, above the claim ceiling | agy (important) | fixed: the reading says the slope supports it without proving it |
| The two lines of evidence share the solver and discretization | codex | fixed: the status calls them correlated |
| The y0 = 1e-5 norm rows sit at a nearby real mode (s^2 = +1.13e-6), not the threshold mode | codex (nit) | fixed: they are named throat-start controls, and H4 rests on the y0 = 1e-6 rows |
| The table rounds the l_out = 4000 slope to -0.264527; the record gives -0.264528. The prediction text names two delta steps, and the producer uses three | agy (nit) | fixed: both slopes are printed, and the deviation is stated under the results |
| validate() does not check that the threshold mode stays at s^2 = 0; max_abs_imag_d sweeps in control evaluations; the gate omits "workers": "all" | agy (nit) | fixed: all three |
| threshold-expansion.md still said H1 "is not measured directly" and H4 "is not computed at C*" | Advisor | fixed: the H1, H2 and H4 bullets cite the measured values |
| The control's central stencil in s^2 is a second deviation from the prediction text; the run commits were unnamed | Advisor | fixed: both deviations and the run provenance are stated, and the prediction text is unchanged since 2c10236fe |
| Byte replay holds only on the writing CPU's numeric path, and three interpreters on one CPU do not test that | Advisor | measured: on the capped Haswell path 140 fields move, partials by at most 2e-6 relative and norms by 1e-8, with every verdict unchanged; the record states its numeric identity |
| The unmarked test that asserts the retained record's predicted values runs a historical-data check in every pull-request workflow | Codex (hosted, P1) | fixed: the test is removed; the on-demand replay gate compares the record byte for byte |
