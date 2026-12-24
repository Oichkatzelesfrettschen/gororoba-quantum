All five claims are **confirmed** on `gororoba_quantum/wheel_algebra.py` at `3a29d14e3`. Verification runs: `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 python3 gororoba_quantum/wheel_algebra.py --self-test` passed (`35370` systems across `1364` matrices), and `ruff format --check`, `ruff check`, and `mypy` via `ci/pinned_tool.py` all passed cleanly.

### Claim 1 — Confirmed (no finding)
- `Wheel.__add__` ([wheel_algebra.py](../../../../gororoba_quantum/wheel_algebra.py#L144-L147)), `__mul__` ([L149-L150](../../../../gororoba_quantum/wheel_algebra.py#L149-L150)), and `__neg__` ([L152-L153](../../../../gororoba_quantum/wheel_algebra.py#L152-L153)) all preserve `y == 0`, so non-finite elements absorb `+`, `-`, and `*`.
- `Wheel.inv` ([L158-L160](../../../../gororoba_quantum/wheel_algebra.py#L158-L160)) maps `(q, 1)` to `(1/q, 1)` for `q != 0` and `(0, 1)` to `(1, 0) = INFINITY`, so the involution leaves the finite set only at `0`.
- Although `INFINITY.inv()` returns `ZERO` (finite), that does not break absorption in `solve` ([L319-L337](../../../../gororoba_quantum/wheel_algebra.py#L319-L337)): at the first zero pivot `c`, `pivot = INFINITY` makes `factor`, every `m[i][j]` (`i > c, j >= c`), and every `v[i]` (`i > c`) non-finite; every later elimination step multiplies a non-finite `m[i][c']` by `pivot`, keeping them non-finite; and in back substitution `x[n - 1]` is non-finite (either `v[n - 1] * INFINITY` when `c = n - 1`, or `non_finite * m[n-1][n-1].inv()` when `c < n - 1`), which then makes `total` and `x[i]` non-finite for every `i < n - 1`.

### Claim 2 — Confirmed (no finding)
- On symmetric PSD `G`, the leading `k x k` block before the first zero pivot `k` is positive definite, so its Schur complement `S` is symmetric PSD with `s_kk = 0`; `|s_kj|^2 <= s_kk s_jj = 0` forces row `k` and column `k` of `S` to zero.
- For `k < n - 1`, every row `i > k` computes `factor = ZERO * INFINITY = BOTTOM`, turning `v[n - 1]` and `m[i][j]` (`i > k, j >= k`) into `BOTTOM`, which absorbs every subsequent operation by (8) and (11) (Carlstrom Proposition 4.3, p. 24) and forces all components of `x` to `BOTTOM` regardless of `b`.
- For `k = n - 1`, `G = L U` with `L` unit lower triangular and the last row of `U` zero, so `b in col(G)` iff `v[n - 1] == 0`: consistent `b` gives `x[n - 1] = ZERO * INFINITY = BOTTOM` (propagating `BOTTOM` to all components), and inconsistent `b` gives `x[n - 1] = Wheel(q) * INFINITY = INFINITY` with no finite component. Thus on PSD input, `infinity` appears iff `b` is inconsistent and `k = n - 1`.

### Claim 3 — Confirmed (no finding)
- Every counterexample and fixture in the docstring ([L53-L55](../../../../gororoba_quantum/wheel_algebra.py#L53-L55), [L73-L75](../../../../gororoba_quantum/wheel_algebra.py#L73-L75), [L86-L90](../../../../gororoba_quantum/wheel_algebra.py#L86-L90)) is directly asserted in `self_test` ([L498-L519](../../../../gororoba_quantum/wheel_algebra.py#L498-L519)) and passed.
- Minor prose note (not a defect): [L54](../../../../gororoba_quantum/wheel_algebra.py#L54) omits the right-hand side `[1, 1]` for `[[1, 2], [2, 1]] -> [1/3, 1/3]`, whereas [L74](../../../../gororoba_quantum/wheel_algebra.py#L74) includes `[1, 1]` for `[[1, 0], [0, 0]]`. (`[[0, 1], [1, 0]]` returns `[bottom, bottom]` for every right-hand side.)

### Claim 4 — Confirmed (no finding)
- `kind_theorem_failures` ([L384-L420](../../../../gororoba_quantum/wheel_algebra.py#L384-L420)) computes `leading`, `symmetric`, `psd`, `first_zero`, `matrix_rank`, `consistent`, and `fraction_solve` exclusively from exact `Fraction` arithmetic (`determinant` at [L354-L368](../../../../gororoba_quantum/wheel_algebra.py#L354-L368), `rank` at [L371-L383](../../../../gororoba_quantum/wheel_algebra.py#L371-L383), `fraction_solve` at [L340-L351](../../../../gororoba_quantum/wheel_algebra.py#L340-L351)), with no branch reading `solve` to form its expectation.
- `psd` checks symmetry and all `2^n - 1` principal minors `>= 0` (necessary and sufficient for symmetric PSD), and `consistent` checks `rank([G | b]) == rank(G)`.
- Beyond the known boundary in the brief, a mutant `solve` that swaps `BOTTOM` and `INFINITY` on non-PSD matrices with a zero leading minor would also pass `kind_theorem_failures`, which matches the docstring's scope (no `bottom`-vs-`infinity` claim is made outside PSD matrices).

### Claim 5 — Confirmed (no finding)
- Independent matrix checks in `self_test` run through `parallel.ordered_map(kind_theorem_failures, matrices)` ([L502](../../../../gororoba_quantum/wheel_algebra.py#L502)).
- No new random seed literal was introduced (`SELF_TEST_SEED = 20041027` is unchanged from `origin/main`).
- `ruff format --check`, `ruff check`, and `mypy` via `ci/pinned_tool.py` all pass with zero diagnostics.
- Axiom labels and page references match [wheels-carlstrom.md](../../../../docs/notes/wheels-carlstrom.md).
