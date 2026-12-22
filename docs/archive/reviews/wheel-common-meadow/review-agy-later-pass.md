## Verdicts

1. **Claim 1**: **confirmed**
2. **Claim 2**: **confirmed**
3. **Claim 3**: **confirmed**
4. **Claim 4**: **confirmed**
5. **Claim 5**: **falsified**

## Claim derivations and checks

- **Claim 1 (confirmed)**: For `0 <= k < n - 1`, steps `c < k` in [wheel_algebra.py](../../../../gororoba_quantum/wheel_algebra.py#L295-L312) match exact elimination over Q, leaving `m[k][k] = 0` and all entries finite. At `c = k`, `pivot = /0 = infinity`, so for every `i > k` and `j >= k`, `factor = m[i][k] * infinity` is non-finite, making `m[i][j]` and `v[i]` non-finite. Subsequent steps `c > k` preserve non-finiteness on `i > k, j >= k` and `v[i]`. In back substitution, `x[n - 1] = v[n - 1] * /m[n - 1][n - 1] = (p, 0) * (0, q) = (0, 0) = bottom`. Every earlier `i < n - 1` includes `j = n - 1` in `total`, so `bottom` absorbs every component by `(8)` and `(11)`.
- **Claim 2 (confirmed)**: For `k = n - 1`, all pivots `c < n - 1` are finite and nonzero, and the `i` loop at `c = n - 1` is empty. Elimination produces an exact upper-triangular `[m | v]` over Q with `n - 1` nonzero pivots and `m[n - 1][n - 1] = 0`, so `rank(A) = n - 1` and consistency holds iff `b'_(n-1) = 0`. In back substitution, `x[n - 1] = b'_(n-1) * /0`: `b'_(n-1) = 0` yields `bottom` everywhere; `b'_(n-1) != 0` yields `infinity` last and non-finite `total * /m[i][i]` (`infinity` or `bottom`) for every `i < n - 1`. Together with Claim 1 and the nonsingular-minors case, `infinity` appears iff `k = n - 1` and the system is inconsistent, certifying inconsistency for every square rational `A`.
- **Claim 3 (confirmed)**: The map `c` preserves `+` and `*`, and fails for `.inv()` only at `infinity` (`/infinity = 0` vs `a^-1 = a`). In `solve`, `m[c][c]` is finite for `c <= k` and non-finite only for `c > k`. For `c > k`, `m[c][c].inv()` multiplies only `m[i][c]` (`i > c > k`) in elimination and `total` (initialized from `v[i]`, `i > k`) in back substitution, both of which are non-finite. Since `non-finite * 0 = bottom` maps under `c` to `a = a * a`, no finite operand meets the reciprocal of a non-finite pivot, and `c(solve(A, b)) = meadow_solve(A, b)` holds for every square rational `A` and `b`.
- **Claim 4 (confirmed)**: `kind_theorem_failures` in [wheel_algebra.py](../../../../gororoba_quantum/wheel_algebra.py#L410-L453) asserts every docstring statement on every `(matrix, rhs)` pair (`52488` systems across `1998` matrices), and its PSD check (`symmetric` and all principal minors `>= 0` implies no zero leading minor when `leading[-1] != 0`) matches Sylvester's criterion.
  - `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 python3 gororoba_quantum/wheel_algebra.py --self-test` exited `0`:
    `kind statements hold on 52488 systems: 1998 matrices, every right side over {-1, 0, 1}`
    `self-test passed`
  - Read-only mutation replay on `kind_theorem_matrices()` confirmed both counts:
    `total=52488, fail_inf=3186, fail_meadow0=33642`

## Findings ranked by consequence

1. **Stale comment in `self_test` contradicts Claim 2** — [wheel_algebra.py](../../../../gororoba_quantum/wheel_algebra.py#L540-L541)
   - Quote: `# Outside positive semidefinite systems with a right side in the column` / `# space the kinds carry no consistency information: both are inconsistent.`
   - Consequence: Directly contradicts the module docstring and [wheels-carlstrom.md](../../../../docs/notes/wheels-carlstrom.md#L84-L86), which establish that `infinity` certifies inconsistency for every square rational `A`.

2. **Off-by-one index mismatch in the pivot formula** — [wheel_algebra.py](../../../../gororoba_quantum/wheel_algebra.py#L43-L44)
   - Quote: `"The natural pivot k is D_k / D_(k-1), the ratio of consecutive leading principal minors, while the earlier pivots are nonzero."`
   - Consequence: The docstring uses 0-indexed `k` (`k < n - 1`, `k = n - 1`, `b'_(n-1)`) alongside 1-indexed leading principal minors `D_1, ..., D_n` (`whose D_1 is 0`, `D_n = det`). Under those conventions, pivot `k` is `D_(k+1) / D_k` (with `D_0 = 1`), not `D_k / D_(k-1)`.

3. **Unqualified column scope in the `k < n - 1` elimination step** — [wheel_algebra.py](../../../../gororoba_quantum/wheel_algebra.py#L54-L55)
   - Quote: `"The first zero pivot leaves every entry and right side below row k non-finite"`
   - Consequence: In `solve`, the inner loop runs `for j in range(c, n)` ([wheel_algebra.py](../../../../gororoba_quantum/wheel_algebra.py#L303)), so entries `m[i][j]` with `i > k` and `j < k` remain finite `0` from earlier steps. The proof only uses columns `j >= k`, so qualifying "every entry in columns >= k and right side below row k" makes the sentence exact.
