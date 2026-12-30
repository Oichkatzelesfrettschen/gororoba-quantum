# PR 1321 review reconciliation

Reviewer: agy gemini-4-neon-low (agy 1.6.1), head b3d4fbd40. Report: agy-neon-low.md.

| # | Finding | Disposition | Evidence |
|---|---|---|---|
| 1 | random.Random(seed) with literal seeds breaks AGENTS.md "Seeds" | survives, fixed: the random corpus is replaced by enumerated corpora (support-two over values 1 and 2, all 882 pure pairs), so the test takes no seed | 5b67aeba7 |
| 2 | _rational accepts bool and float | survives, fixed: same int-or-Fraction check as cd_core._exact_vector; test covers True and 0.5 | same commit |
| 3 | Docstring omits finrank_ker_mulLeft_mk_eq_zero_or_four | survives, fixed; docstring also names path, sha256 and commit | same commit |
| 4 | Serial any() over generic ranks in the mutant test | survives, fixed: mutant_pair runs through ordered_map | same commit |
| C | Callers (cd_astro_nulling, a5_left_table_census, a5_nullity_transitions) | boundary: each is pinned by digest, sits at dimension 32, or uses non-ordered scalars; cd_astro_nulling cross-checks its criterion against an independent rank on purpose | report section "Existing Callers" |

Second reader: opencode-go subq-savant-1.4-free, head 5b67aeba7. Report: opencode/opencode-go%2Fsubq-savant-1.4-free.md. The hosted types job on 5b67aeba7 failed (tests line 81, list[float] argument), which the reader's finding 2 anticipated in kind.

| # | Finding | Disposition | Evidence |
|---|---|---|---|
| S1 | Serial loops at the scaling test and a repeated CONSTRUCTED check | partly survives: the repeated check now reads the pooled pairs; the scaling loop stays, since each call is a 16-coordinate arithmetic check and not CPU-bound work | e22e6a9aa |
| S2 | Typing not established | survives: the hosted types job failed on the inexact-scalar test; fixed with a list[Any] operand; mypy passes on both files | e22e6a9aa |
| S3 | Counts differ from the brief (1,410 operands) and the zero operand is never compared | survives: the zero operand joins every corpus; the brief count was for the earlier random corpus | e22e6a9aa |
| S4 | The cited commit is not the gororoba-quantum Rocq pin, and no gate checks the Lean digest | boundary, then fixed: the pin covers Rocq sources; the PR body cites the sha256 at the fully gated commit 1865b884 (green lean-full-gate and rocq, same digest), and the docstring names the theorems and the path, as the other gororoba_quantum modules do | ff2b25c4d, PR body |
| S5 | "a finite field" overstates: over F_3 the dimension-2 algebra is F_9, a field | survives: both docstrings now say dimension 4 and 8 split over every finite field of odd order and dimension 2 splits when -1 is a square | e22e6a9aa, d3de8ff0 |
| S6 | orthogonality_mutant accepts dimensions below 16 | survives: it now refuses them, with a test | e22e6a9aa |
| S7 | Fold and control share left_mult_matrix_exact | boundary: the matrix is the subject definition; the Rust side checks against cd_multiply independently | PR 360 |
| S8 | support_two(16) rebuilt; scaling test is self-referential | survives (rebuild removed); the scaling test checks invariance only, by design | e22e6a9aa |

Repair read: opencode-go subq-savant-1.4-free on the final files (brief-repair.md): all five claims hold, no defect.

## Advisor (last reviewer, 2026-12-20T22:52Z)

| Item | Disposition |
|---|---|
| Repair commit e22e6a9aa unread | fixed: the repair read above |
| Owner consult before merge | made through the question tool after this record |
| Records only in an ignored directory; row S4 stale | fixed: this record; row S4 updated |
