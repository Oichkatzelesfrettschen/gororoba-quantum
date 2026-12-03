# Review record: Held-out projection identifiability benchmark and A_5 transverse perturbations (PR #1147)

Three local reviewers audited PR #1147 (`scripts/projection_identifiability_benchmark.py`,
`tests/scripts/test_projection_identifiability_benchmark.py`,
`docs/notes/topics/projection-identifiability-benchmark.md`,
`docs/notes/papers/2507.17884.md`, and `docs/notes/papers/2610.31458.md`) at
fixed head `ad98d2774` under the burgundy-team brief: `codex`
(`gpt-daybreak-blue-latest`, `high` effort), `opencode` (`opencode-go/glm-5.3`),
and `agy` (`gemini-4-neon-xhigh`).

## Brief summary

Claims under review:

1. Exact linear row-span identifiability, dual-axis grading (originality
   isolated from correctness), and held-out-view witness disagreement hold
   without edge-case loopholes.
2. 4D skew-segment, 5D affine-rank-5, 32D `B_t` scalar-twist, and 64D chingon
   controls are exact and non-vacuous.
3. Exact `A_5` transverse first-order perturbation ranks (`3, 7, 9, 19`) are
   basis-independent under `GL_k(Z)`.
4. Collider dataset notes keep Run 2 reinterpretations separate from Run 3 and
   avoid model fitting or private path leaks.

## Findings and dispositions

1. **Inconsistent redundant `obs_views` silently passed `grade_submission`
   (Blocking — `agy`).** Upheld. Added `obs_views_consistent(obs_matrix, obs_views)`
   verifying `obs_views in colspan(obs_matrix)` before solving or grading;
   inconsistent inputs now fail `grade_submission` cleanly (`obs_views_consistent: False`)
   and raise in `predict_unique_held_out`.
2. **Uncaught `RuntimeError` on `(0, 0)` projections, malformed candidate
   shapes, ragged matrices, and `float`/`bool` acceptance (Blocking — all three
   reviewers).** Upheld. Handled `cur_rank == 0` in `solve_row_coefficients` by
   returning a zero `k x m` matrix, guarded `row_span_contains` and `affine_rank`
   via `_is_exact_matrix_q` (rejecting ragged matrices, empty rows, `bool`, and
   `float`), guarded `math.isfinite(originality_score)`, and made
   `grade_submission` return `passed=False, score=0` on malformed candidates.
3. **Missing `docs/README.md` map rows (Blocking — `opencode`, `agy`).**
   Upheld. Added map rows in `docs/README.md` for `2507.17884.md`,
   `2610.31458.md`, and `projection-identifiability-benchmark.md`.
4. **Segment intersector false negatives on collinear, degenerate, and
   4D-transverse cases (Reachable — all three reviewers).** Upheld. Replaced
   both helpers with one exact arbitrary-dimension rational solver
   `_segments_intersect_exact` checking all `binom(d, 2)` coordinate pairs plus
   rank-1 collinear interval overlap and rank-0 degenerate points, with full
   regression tests.
5. **Vacuous 64D grading control, unverified doubling oracle, and `Z_2`
   automorphism commentary error (Reachable — all three reviewers).** Upheld.
   Added an independent recursive Cayley-Dickson doubling oracle verifying
   `e_33 * e_19 = -e_50`, verified `sigma` as an exact algebra automorphism on
   all 4,096 basis pairs, corrected the external-frame vs intrinsic-automorphism
   distinction, and constructed explicit exact witnesses `w_+ = e_1 + e_33` and
   `w_- = e_1 - e_33` verified through `verify_witness_pair_and_separator`.
6. **Content-free 4-boolean `grade_bt_twist_submission` quiz (Reachable — all
   three reviewers).** Upheld. Required exact submitted `Fraction` dictionaries
   for `submitted_gram_ratios` and `submitted_signed_products_e3` verified
   against live `ssm.mutated` reference values.
7. **`_unimodular_change_of_basis` had `det != +-1` for `k >= 4` (Reachable —
   all three reviewers).** Upheld. Rewrote as `M = L * U` with unit-diagonal
   integer triangular factors (`det == +1` in `SL_k(Z)`), verified with
   `abs(int(_to_fmpz_mat(m).det())) == 1`.
8. **Collider citation provenance hygiene (Reachable — `agy`).** Upheld.
   Removed unverified `"merged with CMS-EXO-21-010"` wording in `2507.17884.md`,
   marked `CMS-PAS-EXO-25-004` (`CDS 2947130`) explicitly as an unfiled external
   reference cited by `2610.31458v4` (`~90 fb^-1` partial Run 3), aligned
   `Ref. [1]` attribution in `2610.31458.md`, and fixed `$A_5$` markup.
9. **Parallel dispatch, runtime budget, and novel elucidations (Style /
   Elucidation — all three reviewers).** Adopted. Replaced repeated slow
   recursive `B_t` table calls with precomputed `cd_sign` tables cross-checked
   against `ssm.mutated` and dispatched operand/point workers via
   `parallel.ordered_map` (`--self-test` now runs in `1.65 s`), removed dead
   `_to_frac`, documented the `so(k) = u(k/2) (+) m` mechanism and `W^perp`
   range rank drop, and added **Family 6** covering positivity-constrained
   uniqueness, unlabeled-point correspondence ambiguity, and the second-order
   `A_5` Schur/Kuranishi trichotomy (`0, 4, 8`) at `e_1 + e_10`.

## Post-fix verification

- `scripts/projection_identifiability_benchmark.py --self-test`: PASS (1.65 s).
- `ruff check`, `ruff format --check`, `mypy`, `pytest tests/scripts/test_projection_identifiability_benchmark.py`: PASS.
- `scripts/check_markdown_links.py`, `ci/local_path_guard.py`: PASS.
