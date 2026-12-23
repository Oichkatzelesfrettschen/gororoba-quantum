# Adversarial review record: `notes/gpt-ada-companions-and-archive-pass2` (PR #1404)

- Date: 2026-12-23
- Repository: `gororoba-quantum` (`public`)
- Pull request: `#1404` (`notes/gpt-ada-companions-and-archive-pass2`)
- Reviewed commit: `131645a7e021bada89d3a89696cc59bfeb0f4543`
- Review tier: `T3` (`review_tier.py`; `>300` changed lines)
- Owner selections:
  - Pass 1 independent reader: free OpenCode (`opencode-go/subq-savant-1.4-free#high` attempted first, failed at step 8 with `provider.no-route: Model unavailable`; substituted via `auto-free` free Go/Zen ladder to `opencode/nemotron-3.5-lightning-free`, `$0 zen-free`, 19/19 steps, 14,215 chars).
  - Further local T3 readers: owner chose no further local readers (`2026-12-23`), retaining the mandatory pre-merge consultation after full `pr.yml` checks and hosted `@Codex review`.
  - Hosted Codex round: owner authorized `CODEX_REVIEW_UNKNOWN_USAGE=proceed` after `codex_usage.py` exit `4` (`remaining=unknown used=97 resets_at=2026-12-21T22:07:41Z source=rollout`).

## Claims under review

1. **C1 (`overlap_ginsparg_wilson_luscher`, `arXiv:2610.09093v1` eqs. 1-7)**: Exact 4D Euclidean Dirac/overlap operator checks across all 16 Brillouin corners (1 massless, 15 doublers), Ginsparg-Wilson identity `{gamma_5, D} = a D gamma_5 D`, Lüscher modified chirality `gamma_5 D + D hat_gamma_5 = 0`, chiral projector factorization `P_+ D = D Pi_hat_-`, and nonzero-index check `Tr(gamma_5 + hat_gamma_5) = -2 = 2 index(D)` for `index(D) = -1`.
2. **C2 (`klein_spinor_r1_sign_imbalance`, `arXiv:2602.12176v2` / `C-777`)**: Split-quaternion `M_2(R)` Klein `(2, 2)` determinant norm, exact free-sign zero-imbalance counts `2^(n-2) / 4^(n-2)` for `n = 3..6`, and exact integer agreement between eq. (39) `_r1_product_formula` and `_berends_giele_r1` recursion across seven kinematic configurations (`[-1, 1, -1, 0, -1, 0, 1]`).
3. **C3 (`scripts/chatgpt_archive_checks.py` pass-2 audit)**: Exact algebraic witnesses refuting `dim(E_11) = 133,496` (`det(A(E_11)) = -2` and positive root `alpha = (1,1,2,4,6,8,10,12,8,4,6)` with `alpha^T A alpha = -2`), `E_8 -> E_6 + su(3)` branching `248 = 78 + 8 + 81 + 81`, `p`-adic topology and norm refutations, modular `zeta(2)`, `j(2i) = 66^3 = 287,496`, `(1/2) ln(196,884)`, and `j(tau/2)` `S`-invariance refutation, plus 128D Cayley-Dickson Hamming-weight-2 control across 768 basis products.
4. **C4 (`g2_iso_core_dmw_conjugacy`, `arXiv:2401.10534v1` Tables II & III)**: Exact rational proof that correcting the two printed minus-sign errata at `i(i l)` and `j(j l)` in Table II yields an alternative octonion algebra `O_DMW` isomorphic to `O_cd_core` via `P = diag(1, 1, 1, -1, -1, 1, 1) in O(7)`, giving `P Der(O_DMW) P^T = Der(O_cd_core)` (`dim 14`, compact Killing signature `(0, 14, 0)`) contrasted with split `Der(O')` from Table III (`dim 14`, Killing signature `(8, 6, 0)`).
5. **C5 (gates, timing, and privacy hygiene)**: Pinned `ruff 0.17.4` format/lint, `mypy 2.4.1`, `scripts/check_markdown_links.py` (2,379 files), `pytest` (28/28 passed), `parallel.ordered_map` on loops >100 ms, 4/4 draft CI checks passing, and zero private conversation titles, UUIDs, timestamps, verbatim prose, local paths, or private-repository text.

## Acting adversarial review (`agy`, timestamped `2026-12-23T22:08:00Z` before independent dispatch)

| # | Finding | Disposition |
|---|---|---|
| A1 | Pre-commit draft used `sp.simplify` (936 ms) and serial loops in `cd_128d_triple_hamming_control` (206 ms) and `g2_iso_core_dmw_conjugacy` (482 ms). | `Fixed in 131645a7e`: replaced with `sp.expand` and `parallel.ordered_map`. |
| A2 | `G_2` conjugacy establishes Lie-algebra conjugacy `P Der(O_DMW) P^T = Der(O_cd_core)` inside `so(7)` for the compact `g_2` factor, not an embedding of `A_5` itself into `e_8(-24)`. | `Boundary:` stated explicitly in `docs/notes/topics/chatgpt-archive-verified-results.md`. |

## Pass 1 independent reader (`opencode/nemotron-3.5-lightning-free`, `$0 zen-free`, read `131645a7e`)

- Initial attempt `opencode-go/subq-savant-1.4-free#high` exited `1` at step 8 (`provider.no-route: Model unavailable`); partial JSONL stream inspected and contained zero findings (tool-read progress messages only).
- Substituted free reader `opencode/nemotron-3.5-lightning-free` completed 19/19 steps (14,215 chars). Worktree `HEAD` (`131645a7e`) and `git status` verified intact after reader exit.

| # | Item | Disposition |
|---|---|---|
| N1 | Hypothetical note on `_r1_product_formula` docstring (`2^-(n-2) prod_{m=2}^{n-1} (sg_{m,m+1} + sg_{1,2..m})`) vs code dividing each factor by `2` (`// 2`). | `Refuted:` there are `n - 2` factors in `range(2, n)` and every `sg` takes values in `{-1, +1}`, so every sum `(sg_{m,m+1} + sg_{1,2..m})` lies in `{-2, 0, +2}`; dividing each of the `n - 2` factors by `2` is exact and algebraically identical to multiplying the full product by `2^-(n-2)`. Verified across all 7 kinematic cases and `n = 3..6` free-sign grids against `_berends_giele_r1`. |
| N2 | All five claims C1-C5 reviewed; zero defects found in code, mathematics, tests, or notes. | Confirmed; no code edits required. |

## Hosted `@Codex review` round (read `b88fa3a8f`)

| # | Finding | Disposition |
|---|---|---|
| C1 | `docs/notes/topics/chatgpt-archive-verified-results.md:312`: at `tau = 2i`, `sum_{n>=1} j(2i/n)/n^beta` diverges for every finite real `beta` because `j(2i/n) = j(n i / 2) ~ exp(pi n)`, and `modular_fractal_and_j_2i()` checked only the `n = 2` term rather than divergence or a finite truncation. | Fixed in follow-up commit: `modular_fractal_and_j_2i()` now checks exponential `j(n i / 2) > exp(pi n)` growth across `n = 2, 4, 6, 8` (proving divergence for every finite real `beta`) and explicitly checks `S`-non-invariance of the finite `N = 2` truncation `F_2(tau) = j(tau) + j(tau/2)/4`; updated unit tests and `docs/notes/topics/chatgpt-archive-verified-results.md` `[E][T]` verdict accordingly. |

## Validation summary

- Pinned tools (`ci/pinned_tool.py`): `ruff 0.17.4` format/check and `mypy 2.4.1`: 0 errors.
- `scripts/check_markdown_links.py`: 2,379 files checked, 0 broken links.
- `pytest tests/scripts/test_gpt_ada_crosswalk_checks.py tests/scripts/test_chatgpt_archive_checks.py`: 28/28 passed.
- Hosted `@Codex review` round on `b88fa3a8f`: 1 P2 finding fixed and re-verified under pinned `ruff`/`mypy`/`pytest`/link check and full 6-check `pr.yml` CI.
