# Review record: W8 special-fiber sub-loci from `w8-12h` and the minimal mutation test on `span_C(e_0, e_3)` (PR 1090)

Hosted Codex reviewed commit `7f4a04b6b9` on pull request [#1090](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/pull/1090).
Neither finding refuted a W8 geometric invariant or an exact `cd_core` mutation value; both identified reachable
contract boundaries and were fixed before merge.

## Findings and dispositions

1. **P1 (`tests/scripts/test_a5_w8_special_fiber_subloci.py:34`): workflow tests read retained evidence and its
   historical manifest.** The unmarked test `test_validate_accepts_the_retained_record` and the parametrized tamper
   tests loaded `docs/evidence/a5-w8-special-fiber-subloci/result.json` and
   `docs/evidence/a5-weight-slice-unit-cells/w8-12h/SHA256SUMS` inside the hosted `tests (scripts)` lane, contrary to
   [AGENTS.md](../../../../AGENTS.md#layout-and-gates) ("record integrity and scientific behavior are tested on bounded
   fixtures; historical replays, digest and source checks live in `ci/gates.json` and run on demand, never in a
   workflow").
   **Fixed:** `scripts/a5_w8_special_fiber_subloci.py` now provides `synthetic_result()`, optional `manifest` injection
   in `validate(result, manifest=...)`, and optional `sing_text` and `out_text` parameters in `extract_rloc_prefix` and
   `k_ideal_polynomials`. Every unmarked test in `tests/scripts/test_a5_w8_special_fiber_subloci.py` constructs and
   mutates bounded in-memory synthetic inputs without reading `docs/evidence/`, while the on-demand gate
   `core-a5-w8-special-fiber-subloci` replays and checks the retained `result.json` against `w8-12h/SHA256SUMS`.
2. **P2 (`scripts/a5_w8_special_fiber_subloci.py:677`): `C = 10` bounds the `|t| <= 2` campaign values in `[0, 1]` and
   gives `8/5 > 1` at `t = -3`.** On `H_03 = span_C(e_0, e_3)`, the restricted rank-1 operator has squared Frobenius
   and operator norm `2(1 + t^2)`, which equals `10` at `|t| = 2` and `20` at `t = -3`. Under `C = 10`, `fixed_c_p0`
   at `t = -3` is `(1 - (-3))^2 / 10 = 8/5 > 1`, an unnormalized ratio rather than a survival probability.
   **Fixed:** `scripts/a5_w8_special_fiber_subloci.py`, `result.json`, `README.md`, `predictions.md` (with a dated
   post-review note) and ledger row `A5-722` now record both the `|t| <= 2` campaign normalization `C = 10` (requiring
   `0 <= P_0(t), P_1(t) <= 1` on `|t| <= 2` and `P_0(-3) = 8/5 > 1`) and the full-grid normalization
   `C_grid = 20 = max_(t in {0, 1/2, 1, -1, 2, -2, -3}) 2(1 + t^2)`, where
   `(P_(0,20)(t), P_(1,20)(t)) = ((1 - t)^2 / 20, (1 + t)^2 / 20)` lies in `[0, 4/5] subseteq [0, 1]` across all seven
   values, preserves the single-state collision `1/20` at `t = 2` and `t = 0`, separates all seven values as a two-state
   pair, and recovers both `t` and `t^2 / (1 + t^2)`.
