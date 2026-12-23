# Adversarial Review: gororoba-quantum PR 1384 (`a5/kernel-limit-tree`, head `b6ed5c031`)

Verification run on head `b6ed5c031` (`GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 GOROROBA_WORKERS=2`, `ci-py3.14.7`): `--check`, `--self-test`, `-O --self-test`, and `pytest tests/scripts/test_a5_kernel_limit_tree.py` (9 passed in 0.26 s) all exit 0 (**measured**).

---

## 1. Defects in code, claims, and records (ranked by consequence)

1. **Unproved quantifier on the 164 directions (`docs/evidence/a5-kernel-limit-tree/README.md:53`, `docs/evidence/a5-exceptional-fibers/ledger.tsv` row `A5-782`, `scripts/a5_kernel_limit_tree.py:217-225`).**
   - `README.md:53` states *"The 164 keep the whole kernel"* and `A5-782` states *"nullity 8 along the line"* with status `proved`.
   - In `direction_item` (`scripts/a5_kernel_limit_tree.py:218`), `0 < nullity < columns(kernel)` excludes `nullity == 8`, so `certificate()` is never run on the 164 directions. `validate()` (`line 567`) only checks `nullity_s1 == 8` at one point `s_1 = 1/7`, which is an *upper* bound on generic nullity, not a lower bound (**proved**).
   - Independent check (`SCRATCH/check_164_and_planes.py`, **computed**): of the 164 directions, only **4** satisfy `L_w K = 0` (constant kernel); the other **160** have `L_w K != 0` (moving 8-plane, nullity 8 at `s = 2` as well). Saying *"keep the whole kernel"* without certifying generic nullity 8 (or distinguishing the 4 constant-kernel directions from the 160 moving-kernel directions) overclaims what `validate()` proves.

2. **Broken ledger cross-reference (`docs/evidence/a5-exceptional-fibers/ledger.tsv` row `A5-782`).**
   - `A5-782` cites *"2 of the 6 first-order planes of A5-771"*. `grep -n "^A5-771" docs/evidence/a5-exceptional-fibers/ledger.tsv` exits 1 (no such row; **measured**). Intended target is `A5-781`.

3. **Unbounded quantum-readout claim (`docs/evidence/a5-kernel-limit-tree/README.md:107-113`).**
   - Properly labeled `**Proposed**, with no circuit compiled`, and correctly notes that `A_5`–`A_7` take seconds classically and that sparse operands split into coset blocks.
   - **Three overstatements/omissions**:
     - *Gate omission*: `E6` gives `L_(e_m)` as `X^m` times single-qubit `Z` gates (from `affine[1..n]`, global phase `affine[0]`) plus at most `2(n-1)` prefix multi-controlled `Z` gates; `README.md:108` omits the affine `Z` layer (**computed** from `unrolled`, `scripts/a5_kernel_limit_tree.py:276-297`).
     - *Swap-test scaling*: For maximally mixed subspace states `rho = P/d`, `tr(rho rho') = tr(P P') / d^2 <= 1/d`. When `d = dim ker = Theta(2^n)` (e.g. `2^(n-2)` at `e_1 + e_10`), the swap-test signal is `O(2^-n)`, requiring `Omega(4^n)` shots (**proved**).
     - *Unproved spectral gap*: Fixed `y_0` fixes the gap of `L_(y_0)`, not the nonzero singular-value gap of `P_0 L_w P_0` or the LCU subnormalization `||c||_1` as `n` grows (**hypothesis**).

4. **Minor code / control gaps.**
   - `self_test()` control 6 (`scripts/a5_kernel_limit_tree.py:629-631`) checks `flip["generic_nullity"] != 5` without checking `flip["certificate_degree"] >= 0`. Because `nullity(3/7) = 3` is an upper bound on generic nullity, `g <= 3 < 5` still proves `g != 5` (**proved**), but `README.md:95` states *"has generic nullity 3"*, which is uncertified without checking `certificate_degree >= 0`.
   - `complex_span_rank` (`scripts/a5_kernel_limit_tree.py:410-411`) is dead code.
   - `arc_item` (`line 425`) stores `block_rank` as real rank (`8, 4, 4, 4`) while `README.md:72` and `A5-784` report complex rank (`4, 2, 2, 2`); `validate()` checks the real ranks (`EXPECTED_ARCS`, `lines 545-550`), so the math is consistent, only the JSON field name is ambiguous.

---

## 2. Claim-by-claim verdict (Claims 1–6)

| Claim | Verdict | Justification |
|---|---|---|
| **1. Certificate lemma** | **Proved** (code sound) | Independent `v_i(0)` force `v_i(s)` independent over `Q(s)` (divide by min `s`-power, evaluate at `0`), so `k <= g <= nullity A(s_1)`. Equality forces `k = g` and `lim ker A(s) = span(v_i(0))`. `certificate()` (`scripts/a5_kernel_limit_tree.py:181-197`) builds the exact `(N+1+top) x (N+1)` block-Toeplitz system and extracts `v_0` (`head`). |
| **2. Valuations** | **Proved** (code sound) | Over `C[[r]]`, Smith normal form `diag(r^v_i, 0)` gives `dim_C ker T_N = g(N+1) + sum_{v>0} min(v, N+1)`. `jet_kernel_dimensions` (`lines 369-384`) builds the exact lower-triangular block-Toeplitz map mod `r^(N+1)`; `valuations` (`lines 387-392`) takes first and second differences with no off-by-one and requires `counts[-1] == 0`. |
| **3. E2–E5 at `e_1 + e_10`** | **Computed** (derivation **proved**; defect #1 on the 164) | `C2_w = K^T L_w X_w` is independent of the choice of `X_w` solving `L_0 X_w = -L_w K` when `C1_w = 0`, and `L_0 L_0^T + K K^T` is SPD for *any* full-column-rank basis `K` (orthonormality not needed). `direction_item` checks `L_0 X_w = -L_w K` entrywise (`line 214`). `--check` reproduces `result.json` byte-for-byte. |
| **4. E6 prefix form** | **Proved** for all `n` (exhaustive **computed** `n <= 10`) | Follows directly from `(R)` and Lemma 1 of `docs/notes/cd_phase_degree.md`: at `k = 1`, `m' = 0` gives 0 indicators; at `k = 2..n`, `m' != 0` gives 2 indicators and `m' = 0, alpha = 1` gives 1. Max `2(n-1)` holds for `n >= 2` iff `m mod 2^(k-1) != 0` for all `k >= 2`, i.e., `m` odd. |
| **5. E7 arcs over `Q(i)`** | **Computed** (sound) | `slice_entries()` (`lines 327-340`) validates all 105 upper-triangle entries and skew mirrors; `arc_coefficients()` (`lines 343-366`) reduces `j^2 = -1` via `(-1 if dj % 4 in (2, 3) else 1)` and `dj % 2`, exact over `QQ`. `real_form` (`line 369`) is `[[A, -B], [B, A]]`. All ranks, degrees, valuations, and plane inequalities pass `--check`. |
| **6. `validate` & `self_test`** | **Falsified** in part | Defect #1: `validate()` does not certify generic nullity 8 on the 164 directions (`A5-782` / `README.md:53`). Defect #4: `self_test` control 6 does not check `certificate_degree >= 0` for `b-flip`. Controls 1–5 fail on their mutants for the stated reasons. |

---

## 3. Novelty vs. retained records

- **Reduces to `docs/evidence/a5-nullity-transitions/README.md`**:
  - **E2 & E3** (32 rank-4 directions, 6 planes `+-e_1, +-e_2, +-e_3`, traces `{0, 2, 4}`, 3 antipodal pairs, statement-3 pair): already in **statement 8** (with **statements 5, 7**).
  - **E4 & E5** (380 zero-compression pairs splitting `200 / 160 / 20`, the 20 limiting on the 2 planes `+-e_3` among the 6): already in **statement 15** (and **statement 23** for `C2_w` lying in the pencil). **Genuinely new in E4/E5**: the 4 cancelling pairs of non-zero-compression units (`380 -> 384`, `160 -> 164`), explicit `C2_w` on all 384, and the split of the 20 into 4 constant-plane (degree 0) vs. 16 moving-plane (degree 3) certificates.
- **Reduces to `docs/notes/cd_phase_degree.md`**:
  - **E6** is explicitly acknowledged (`README.md:64`) as `(R)` + Lemma 1 unrolled into prefix indicators; new is the explicit `<= 2(n-1)` multi-controlled-`Z` gate bound and odd-`m` equality set.
- **Genuinely new in E7**: exact invariant-factor valuations `{1,1,1,1}`, `{1,1,3,3}`, `{1,1,3,3}`, `{1,1}` via jet kernels, bilinear vs. sesquilinear block rank (`K^T C_1 K` vs. `K^H C_1 K`), and direct polynomial-kernel limit 5-planes separating arcs `b` and `c` of `A5-741`.

---

## 4. Conjectures (with falsifiers and cheapest tests)

1. **The 4 + 160 split of the 164 (`hypothesis`).** The 4 constant-kernel directions (`L_w K = 0`) are the 4 cancelling pairs of the repeated compression units `{1, 10}, {2, 9}, {17, 26}, {18, 25}` (from `a5-nullity-transitions` statement 5), while the 160 are pairs of zero-compression units whose lines stay in `W8` with moving 8-plane (`certificate_degree > 0`, limit `K`).
   - *Falsifier*: one of the 160 has generic nullity `< 8`, or one of the 4 is not a cancelling pair of `{1,10},{2,9},{17,26},{18,25}`.
   - *Cheapest test*: run `certificate([l0, lw], 8, 8)` on the 160 directions and print the 4 `L_w K = 0` directions (< 5 s in Python).
2. **Why only 2 of the 6 planes appear at second order (`hypothesis`).** By `a5-nullity-transitions` statement 15, the 20 second-order planes are `+-e_3` (the normal of the `(z_1, z_2)` plane in `C^3`, distinguished by `y_0 = e_1 + e_10` lying in the `z_1` coordinate). Under the stabilizer of `y_0`, the 20 zero-compression units' quadratic forms `C2_w` only hit the `e_3`-axis of the `sp(2)` pencil, never `e_1` or `e_2`; and the 4 constant-plane directions among the 20 are the pairs whose `L_w` preserves the `A_4` half-split of `K`.
   - *Falsifier*: a linear combination of two zero-compression units whose `C2_w` has rank 4 and limits on `+-e_1` or `+-e_2`.
   - *Cheapest test*: check whether `C2_w` over all 384 directions spans a strict sub-cone of the 7-D pencil (`rank` of the span of `{C2_w}`, < 1 s).
