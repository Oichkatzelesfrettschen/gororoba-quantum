# Review of PR 1384, kernel-limit tree (branch a5/kernel-limit-tree, head b6ed5c031)

**Session limits.** The launcher named no report path, and this session permits only read-only git (`git status`, `git diff`); Python execution and file writes were denied, so the report is delivered here and nothing was rerun. The workspace files under `WORKSPACE/...` were denied as external; I read this worktree's `AGENTS.md` and `ci/AGENTS.md` instead. "Computed" verdicts below are read from `result.json`, not independently reproduced.

## Ranked findings

1. **The 164 are not certified (defect, highest consequence).** `README.md:54` says "The 164 keep the whole kernel", but `direction_item` skips the certificate exactly when `nullity == dim K` (`scripts/a5_kernel_limit_tree.py:223`). The record holds only `rank C2 = 0` and `nullity = 8` at `s1 = 1/7` (`result.json` `second_order.pair_counts "0,8": 164`). If `1/7` is a jump point (generic nullity < 8), the limit is a proper subspace and the sentence is false while every gate passes. Falsifier: a 164-direction whose `s^0` kernel span is proper. Cheapest test: run `certificate([L0, Lw], 8, 8)` on the 164 and require `same_span(head, K)`.
2. **The dropped-partner count is stated for every n, checked to n = 10 (defect).** `README.md:64` and `ledger.tsv:748` (A5-783) say `2^(2n-1)` mismatches "at each n"; `validate` loops over `sign_rows`, n = 1..10 (`scripts/a5_kernel_limit_tree.py:599-606`). `README.md:66`'s "the deduction covers every n" covers the identity and the odd-m maximum, not this control count.
3. **A5-782 cites A5-771, which does not exist (record defect).** `ledger.tsv:747`: "2 of the 6 first-order planes of A5-771"; the ledger has no A5-771 row. It should cite A5-781 (`ledger.tsv:746`).
4. **A5-785 records a rank the record does not compute (defect).** `ledger.tsv:750` says "odd complex rank 3"; the self-test only requires `block_rank % 4 != 0` (`scripts/a5_kernel_limit_tree.py:645-646`), i.e. odd complex rank (1, 3 or 5), and `result.json` stores no sesquilinear rank. The value 3 is from the float exploratory run (`predictions.md:81-83`).
5. **Claim 6 is false as stated.** Not every sentence has a `require`: `README.md:54` (finding 1), `README.md:64` (finding 2), `README.md:74-75` ("reach C_20 n C_30 and C_30", from A5-741, not checked here), `README.md:91` (left kernel is `K^T`, no check), `README.md:109` ("takes seconds", no timing), and the per-level indicator description at `README.md:62-63` (only the evaluated function and counts are checked). The narrower claim "every quantitative E1-E5/E7 statement and E6's identity and maximum" does hold in `validate` (`scripts/a5_kernel_limit_tree.py:578-617`).
6. **"Along the line" is read at one point.** `ledger.tsv:747` (A5-782) says "nullity 8 along the line"; the code evaluates only `s1 = 1/7` (`scripts/a5_kernel_limit_tree.py:207`). The 200 case (nullity 0 at s1) is closed because generic nullity is 0; the 164 is not (finding 1).
7. **Minor.** `README.md:4` says six self-test controls; `self_test` appends six (`scripts/a5_kernel_limit_tree.py:628-649`). `complex_span_rank` (`:487-488`) is unused. `tree()` recomputes `frame()` for all 930 directions (`:203,238`), wasteful but not a rule violation.

## The six claims

| # | Verdict | Basis |
|---|---|---|
| 1 Certificate lemma | **proved** (argument), implementation read correct | The span of `s^0` parts has dimension at most the Q(s) nullity g (a lowest-order dependence among p_i(s) would make the p_0^i dependent), and the limit has dimension at most g; reaching `nullity(A(s_1)) >= g` forces equality. Block layout (`system[(col+k)*size+a][col*size+b]`, `:186-191`) and head extraction (`:193`) are correct, so the stated falsifier does not fire. |
| 2 Valuations | **proved** | Standard Smith/Toeplitz formula; `counts[n] = #{v >= n+1}`, so `counts[n]-counts[n+1] = #{v = n+1}` (`:458-463`). Checked on `[9,16,23,28,33,38]`, g=5 -> `[1,1,3,3]`; arc a `[9,14,19,24,29,34]` -> `[1,1,1,1]`. The guard `counts[-1]==0` rejects any v >= 6. |
| 3 E2-E5 | **computed exact**, one gap | Counts are in `result.json`; `L0 X = -Lw K` is checked entry by entry (`:218-220`). The non-orthonormal-K worry does not bite: `K^T M z = K^T K K^T z = K^T Lw K = 0` and `K^T L0 = 0`, so `K^T z = 0` and `L0 L0^T z = Lw K`. The 164 sentence is finding 1. |
| 4 E6 | **computed n<=10**, deduction for the identity | The recursion is (R)+Lemma 1; the unrolling algebra is correct level by level; the `2(n-1)` maximum and odd-m equality follow combinatorially. The control count is finding 2. |
| 5 E7 | **computed exact** | `C_ENTRY`/`SAFE` parsing, the `j^2=-1` reduction (`dj%4 in (2,3)`), `real_form`, `complex_transpose` and the complex-nullity formula were read and are correct. The half-sum = ten-Pfaffian-order equality is a **measured** consistency with A5-741, not derived. |
| 6 Records | **false** (finding 5) | |

## "Proposed: a quantum readout" (README.md:103-111)

Correctly **labeled** ("Proposed", no circuit compiled) and **bounded** at small n ("A_5 to A_7 ... takes seconds, so a device run answers nothing new"). Two sentences exceed E6: (i) "a k-term operand has a block encoding of poly(n) size" - E6 bounds the diagonal of one basis element `L_(e_m)`; an LCU of k terms costs k times that plus state preparation, so `poly(n)` needs `k = poly(n)`, which is not stated; (ii) "P_0 onto ker L_(y_0) ... has a gap fixed by y_0" is undefined - the relevant gap of `L^T L` degenerates as the limit is approached, and no bound is given. Mark both **hypothesis**, not consequence.

## Conjectures (nothing posited)

- **C1: the second-order forms stay in the pencil.** For all 384 directions with `C1_w = 0`, `C2_w = K^T L_w X_w` lies in the 7-dimensional pencil span of `K^T L_u K` (nullity-transitions statement 5). Then rank `C2_w` is in {0,4,8} and a rank-4 kernel is one of the six planes `P(±e_1),P(±e_2),P(±e_3)` - which E5 already sees on both its planes. Falsifier: a nonzero component of `C2_w` outside the pencil. Cheapest test: append `C2_w` to a pencil basis and compare exact 8x8 ranks (one rank per direction).
- **C2: the two second-order planes are an antipodal pair.** `P + P' = P(K)`, with 2 of the 4 constant directions each. Falsifier: a projector sum different from `P(K)` or a 4/0 constant split. Cheapest test: `plane_summary` already computes `complementary_pairs` for the second-order planes in `build_result` (`scripts/a5_kernel_limit_tree.py:522`) and discards it; record it.
- **C3: the 164/200/20 split is the rank stratification of one quadratic map.** `Pf(C2_w)` is a quartic on the compression kernel: 200 have `Pf != 0` (rank 8), 20 are the smooth rank-4 points (on the isotropic conic of statements 6-7), 164 are `C2_w = 0`. Sharper: the 20 are exactly the directions whose `C2_w` is proportional to a rank-4 pencil element. Falsifier: a 20-direction with nonzero `Pf`, or a 164-direction with `C2_w != 0`. Cheapest test: C1's coordinates plus `Counter` of the plane index over the 20 (not recorded today).

## Novelty

- **E1, E3** reduce to nullity-transitions statements 3, 4, 5 and 8: kernel 8 and Gram structure at `e_1+e_10` (4, 5, 12), the six planes are the normals `±e_1,±e_2,±e_3` with `tr P P' = 2(1+n·n')`, and statement 3's two planes are one antipodal pair (statement 8). E3's certificate is a new method, its conclusion is not new.
- **E2** is statement 8's "32 have rank 4" plus a new census: skewness gives ranks in {0,4,8}, and the 514/384 split is the new count.
- **E4, E5** are not in statements 3-8; the closest is statement 15 (20 lines at `e_1+e_10` with zero first-order form and limiting plane `e_3`), but the 384 directions and the 164/200/20 split are new.
- **E6** explicitly reduces to (R) and Lemma 1 of `cd_phase_degree.md` (Theorem 1 is already Rocq-proved); the unrolled indicator form is a restatement, the odd-m maximum a corollary.
- **E7** refines A5-741: the invariant-factor valuations and the limit-plane separation are new, and the half-sum equality is a consistency check with its ten-Pfaffian orders, matching the normalized-order hypothesis recorded there.
