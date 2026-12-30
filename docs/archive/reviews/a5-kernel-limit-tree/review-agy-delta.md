# Delta Review: gororoba-quantum PR 1384 (`8a6f1a132..4f1364cc0`)

**Scope:** `git diff 8a6f1a132..4f1364cc0` on branch `a5/kernel-limit-tree` (3 commits: `ba9e89a20`, `fa5dff9e2`, `4f1364cc0`; 10 files, +340/-14). Worktree clean at `4f1364cc0`.
**Verification (`computed`):** `ci-py3.14.7/bin/python scripts/a5_kernel_limit_tree.py --check docs/evidence/a5-kernel-limit-tree/result.json` and `--self-test` both exit 0 (6/6 controls pass).

## Findings (ranked by consequence)

1. **Low — Commit-attribution slip in the review record (`docs/archive/reviews/a5-kernel-limit-tree/README.md:21`).**
   - Line 21 states *"the Advisor fixes in the commit that adds these rows."* `git log --oneline 8a6f1a132..4f1364cc0` shows `fa5dff9e2` adds the review record (fixing Advisor 4), while Advisor 1 (`ledger.tsv:746`) and Advisor 2 (`README.md:132`) land in the next commit `4f1364cc0` (**proved** from git history). All fixes are present in the delta; only the sentence attributing them to one commit is off.

No defects survive in the producer, `result.json`, `docs/evidence/a5-kernel-limit-tree/README.md`, or `ledger.tsv`.

## Claim verdicts

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 1 | Each `require` added in `ba9e89a20` checks the README sentence it backs; no unguarded delta sentence | **Proved** & **computed** | `scripts/a5_kernel_limit_tree.py:653-655` (`whole_kernel_degrees == {"0": 4, "1": 8, "2": 152}`) backs `README.md:54-55` and `ledger.tsv:747` alongside `whole_kernel_certified == 164`; `:629` (`nullity_counts_on_rank8 == {"0": 514}`, computed at `:552-554`) backs `README.md:48-49` (nullity 0 at `s_1 = 1/7` upper-bounds generic nullity to 0); `:628` (`traces == ["0", "2"]` over `combinations` at `:255` with `distinct_planes == 6` at `:627`) backs `README.md:51` and `ledger.tsv:746`. Other delta prose is E6 rewording (checked by `unrolled_mismatches == 0`), a deviation note (`README.md:87-88`), open-scope items (`:117-121`), and the 7.3 s timing measurement (`:132`). |
| 2 | E6 rewording (`j = k` for nonzero low part, `j = k - 1` for zero low part and bit `k - 1` set; sign factor `D` of `L_(e_m) = X^m D`) matches `unrolled` | **Proved** | `unrolled()` (`scripts/a5_kernel_limit_tree.py:287-309`): `k = 1` always has `low = 0` and emits no indicator (`affine[0] ^= 1` if `alpha`); for `k = 2..n`, `low != 0` appends two length-`k` indicators (`:298-299`), and `low == 0, alpha == 1` appends one length-`(k - 1)` indicator (`:308`). `left()` (`:152-157`) places `(-1)^{f_m(q)}` at `(m ^ q, q)`, which is `X^m D`. Matches `README.md:66-68` and `ledger.tsv:748`. |
| 3 | Switching `plane_summary` to `combinations` changes no `result.json` field other than `"traces"` | **Computed** & **proved** | `git diff 8a6f1a132..4f1364cc0 -- docs/evidence/a5-kernel-limit-tree/result.json` changes only three hunks: adds `first_order.nullity_counts_on_rank8` (from `build_result`), changes `first_order.traces` from `["0", "2", "4"]` to `["0", "2"]`, and updates `hashes["scripts/a5_kernel_limit_tree.py"]`. `plane_summary` (`:252-255`) already used `combinations` for `complementary_pairs`. |
| 4 | Review-record dispositions add up to the three retained reports and the Advisor rows | **Proved** (with finding 1) | Every numbered defect, novelty note, and conjecture in `review-agy.md` (1–4, novelty, C1–C2), `review-savant.md` (1–7, quantum i–ii, novelty, C1–C3), and `review-mistral.md` (1–5, robustness, a–d) maps to a row in `docs/archive/reviews/a5-kernel-limit-tree/README.md:25-58`. Every pass-2 and Advisor `Fixed` row is verified in the delta (`ba9e89a20`, `fa5dff9e2`, `4f1364cc0`), aside from Advisor 3 (PR body, external to git) and Advisor 6 (branch id check). |
