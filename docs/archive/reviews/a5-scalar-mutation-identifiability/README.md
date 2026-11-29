# Review record: exact check of the scalar-mutation identifiability claims (MATH-300)

The owner chose the reviewers on 2026-11-29: `codex` on gpt-daybreak-blue-latest at high effort and `grok` as reviewers, and `opencode` and agy on gemini-4-neon-high as red team. All four ran read-only at head b63be24e4 on one brief (the red-team brief adds the instruction to break each claim). `git status` was clean after every run. Every CLI ran with its MCP servers off; codex kept `arxiv` and `zbmath`. The paid opencode model `opencode-go/glm-5.3` was refused by the allowance gate of the red-team script, and the free `opencode-go/hy4-flash-free` ran after it, which the public repository admits; its harness denied Python and most git subcommands, so it reviewed by reading. The Advisor reviewed last.

No reviewer refuted a claim. codex, grok and agy recomputed claims 1 to 9 and 11 independently or read them back, and confirmed the claim-8 text at `36fa79c79:docs/evidence/a5-scalar-mutation/README.md` lines 84 to 94; opencode checked the claims by reading the code and records, without running them.

## Findings and dispositions

1. **The claim-10 forms were checked for rank alone** (codex, agy, opencode). A rank-preserving replacement (codex: x_1 y_1; agy: the product coordinates without `cd_sign`, or the index pair (0, 1) in place of (0, 16)) passed `validate` while failing to vanish on real zero pairs. Fixed: `zero_tensors` builds the 40 tensors x (x) y from the integer kernel frames of four zero divisors of nullity 4, 8, 12 and 16. `validate` requires all 156 forms to vanish on every one of them. The I10 control now uses the unsigned product coordinates, which keep rank 156 and violate vanishing. Run once against the 40 tensors, codex's x_1 y_1 replacement keeps rank 156 with 1 violation and agy's (0, 1) index variant keeps rank 156 with 65 violations, so both are caught.
2. **`validate` accepted empty or partial sections** (agy, grok, codex). An empty claim-6, claim-7 or claim-8 dict passed, and so did a missing s016 row or a changed `z_predicted_noisy`. Fixed: `validate` requires the exact key set of every section and the schema, the Garnet job id and verdict, every claim-11 number that the record README states (the noisy prediction 3.948193, z = 5.64, -1.73 and -0.92, the raw estimate at 7.54), and each residual inside the tolerance 2.0. Two of the three tamper controls are new: the empty claim-6 dict and the changed z.
3. **I5 had no control** (codex, agy, grok). Fixed: the mutant is the definite twist diag(2) on e_2, whose e_1 Gram trace is 35, so the witness trace of x_2 at t = 1 moves from 40 to 163/4. The record's Q leaves e_1 at 32, since (7/5)^2 + (1/5)^2 = 2, so it cannot serve as this mutant.
4. **The I11 control compared two strata** (grok, opencode). Fixed: `garnet_readback` takes the analysis as an argument, and the control doubles the s124 standard error.
5. **The I1 control's mutant called another function** (agy). Fixed: the mutant runs `congruence_item` on the twist at t = 1 and t = 2.
6. **The variance check of claim 4 follows from the k = 1 and k = 2 laws** (codex, agy). Kept as a recorded consequence, with a code comment and a README note.
7. **Operand label and coverage** (agy). e_3 + e_20 has nullity 12 (VB), not W8. Fixed in the docstring. e_1 + e_26 (nullity 4) joins the claim-1 operands, and `validate` requires the operands to reach nullities 4, 8, 12 and 16.
8. **Claim-8 provenance** (codex, agy, opencode). The producer reads the current sibling README, since a pull-request checkout may lack the history. The README now says so and gives the `git show` locator that the reviewers confirmed.
9. **Successor design** (agy, grok).
   - The nullity sentence for x_q read as a contradiction. It now states the formula and its values 16 and 1.
   - The blind arm requires an independently built operator: withholding t guards against analyst bias only.
   - The shot law's symbols and the kept-fraction division are defined, and the law is marked unverified.
   - The preregistration adds the noise-simulation question and the same-job coherent-parameter rule of [Hardware probes](../../../notes/algebra_circuit_rules.md#hardware-probes).
   - "The table" became "the campaign", since the section has no table.
10. **First-order readout** (grok, computed by hand there). The normalized contrast of the squared singular values of one ordinary block, -2r/(1 + r^2), which equals the analysis's selector X law, is stationary at r = 1. The selector Z expectation (1 - r^2)/(1 + r^2) moves at first order. The README now names the selector observable and marks it a hypothesis until a circuit is compiled.
11. **Raw s124 displacement** (agy). Before the shared null subtraction, s124 reads 4.834440 with standard error 0.110601, 7.54 standard errors above 4. Added to the record and to `validate`. Ledger row A5-669 already records the s124 displacement at 5.2 standard errors; the README cites it.
12. **Conjecture, codex** (computed in the review, not retained): for a definite twist Q, the pure Gram quadratic form h_Q(u) = 2|u|^2 + Tr(Q^2 A_u A_u^T) determines Q^2. The linear map from the 496 entries of a symmetric H to the 496 coefficients of h has exact rank 496, so an isotropic Gram form forces Q = c I within the definite twists. This is the lead of pool row MATH-301, whose test is a retained record of that rank with a kernel mutant.
13. **Scope of "for t != 0"** (opencode). The verdict table states the computed t values. The general statement rests on the congruence and on the Lean theorem of the sibling record. Kept.

## Advisor

The Advisor reviewed last, at d2ee1ca57, with every finding above and its disposition. It falsified none of the
thirteen dispositions and asked for these corrections, all made before the push:

- The record's first summary credited opencode with recomputation and the claim-8 commit check, which its harness
  denied. It now names codex, grok and agy for both.
- "No retained measurement separates them" was an unchecked absence claim. It now reads "this record separates none of
  them", and the README cites ledger row A5-669's existing 5.2 standard errors.
- The I5 mutant compared two closed forms. It is now a product mutant (the twist diag(2) on e_2), and the vacuous
  row-count clause is gone.
- The squared-singular-value contrast is named as such and tied to the analysis's selector X law.
- codex's x_1 y_1 and agy's (0, 1) mutants were run against the 40 zero tensors: 1 and 65 violations, both caught.
- Two unmarked tests cover the review fixes: the unsigned forms fail to vanish, and `validate` rejects an empty claim-6
  section.

## Validation at the fixed head

- `--out`, then `--check`: bytes equal (2.3 s wall, 8.2 CPU s on the build host, ci-py3.14.7).
- `--self-test` in normal and `-O` modes: 14 controls passed.
- `pytest tests/gororoba_quantum/test_a5_scalar_mutation_identifiability.py`: 9 passed.
- ruff format, ruff check and mypy through `ci/pinned_tool.py`: clean.

Reports: `docs/local/reviews/pr1081/` in the session worktree. The directory is ignored, and each report's findings are carried above.

## Hosted Codex round (head 32c510020)

1. P1, `scripts/a5_scalar_mutation_identifiability.py`: the claim-10 vanishing check ran 6,240 independent form and
   tensor pairs serially after the pooled batch, against the rule of `AGENTS.md` ("Layout and gates"). Fixed:
   `pooled_violations` maps chunks of 13 forms through `parallel.ordered_map`, each worker building the forms and
   the tensors once, with the exact Fraction sums kept. `--check` gives equal bytes under the default pool and under
   `GOROROBA_WORKERS=1`.

The same head failed the `tests (core)` shard: `tests/test_a5_findings_ledger.py` requires every A5 evidence
directory to be cited by a findings-ledger row. Fixed: ledger row A5-720 cites the record. The local core shard then
passed (4195 passed, 32 skipped).

