## Verdicts

| Claim | Verdict | Summary |
| --- | --- | --- |
| 1. `c` preserves `+`, `*`; fails for `/` only at `infinity` | **confirmed** | Direct case check on `(q, 1)`, `(1, 0)`, `(0, 0)` holds; `self_test` checks the 7-element sample. |
| 2. `c(solve(A, b)) = meadow_solve(A, b)` for all square rational `A`, `b` | **confirmed** | Proof holds across both elimination and back substitution, including `k = 0` and `k = n - 1`; checked on 35370 systems. |
| 3. `self_test` can fail (`0^-1 = 0` disagrees on 21870/35370) | **confirmed** | Reproduced `disagree=21870 total=35370`; one minor untested mutation in `meadow_solve` noted below. |
| 4. Note's three kind statements match docstring and are true | **confirmed** | All three statements match [wheel_algebra.py](../../../../gororoba_quantum/wheel_algebra.py#L48-L76) and hold mathematically. |
| 5. Note describes the four external sources accurately | **undecided** | None of the four sources is present in the worktree (`docs/local_source_cache` is absent) and no network access is used. |
| 6. TESS paragraph matches the tree (`matched_patch`, `gelsy`) | **confirmed** | Verified directly in [path_photometry.py](../../../../gororoba_quantum/tess/path_photometry.py#L12-L31) and [effective_psf.py](../../../../gororoba_quantum/tess/effective_psf.py#L35-L61). |

---

## Findings (ranked by consequence)

### 1. External source citations cannot be verified offline (Claim 5 — undecided)
- **Location:** [wheels-carlstrom.md](../../../../docs/notes/wheels-carlstrom.md#L98-L120)
- **Check:** `ls docs/local_source_cache` reports no cache directory; `git grep` finds the four citations only in `docs/notes/wheels-carlstrom.md`.
- **Consequence:** Darve `arXiv:2601.07791v1` Prop. 1.5, Dias et al. `arXiv:2612.06058v1` Remark 4.3 / Example 4.4, Bergstra & Ponse `arXiv:1406.6878v4`, and Bergstra & Tucker (2021) Theorem 1 remain **undecided** until opened.

### 2. `meadow_solve` does not expose a bug in `inv(None)` to `self_test` (Claim 3 — minor boundary)
- **Location:** [wheel_algebra.py](../../../../gororoba_quantum/wheel_algebra.py#L354-L355) and [wheel_algebra.py](../../../../gororoba_quantum/wheel_algebra.py#L576)
- **Mechanism:** For the same reason Claim 2 holds, every call to `inv(None)` inside `meadow_solve` multiplies a `None` operand (`m[i][c]` for `i > c > k`, or `total` for `i > k`). Consequently, mutating `inv(None)` to return `ZERO_Q` instead of `None` would still pass both `kind_theorem_failures` (35370 systems) and the `0^-1 = 0` control at line 576.
- **Reproduced measurement:**
  ```
  PYTHONPATH=gororoba_quantum python3 -c '... meadow_solve(m, rhs, wa.ZERO_Q) ...'
  disagree=21870 total=35370
  ```
  `python3 -W error gororoba_quantum/wheel_algebra.py --self-test` exits `0` (`self-test passed`).

### 3. Minor wording gaps for a cold reader
- [wheels-carlstrom.md](../../../../docs/notes/wheels-carlstrom.md#L76): says "positive semidefinite matrix" without "symmetric", whereas [wheel_algebra.py](../../../../gororoba_quantum/wheel_algebra.py#L60) explicitly states "symmetric positive semidefinite matrix G".
- [wheels-carlstrom.md](../../../../docs/notes/wheels-carlstrom.md#L103): "gives a partial one" refers back to "a structural connection" on line 100; repeating the noun avoids a distant pronoun.

---

## Derivations and checks

- **Claim 1:** On canonical pairs, finite elements `(q, 1)` map to `q` and non-finite elements `(x, 0)` map to `a`. Because `[x, y] + [x', y']` and `[x, y][x', y']` both have second coordinate `y y'`, any non-finite operand yields a non-finite result, so `c` preserves `+` and `*`. For `/`: `c(/(q, 1)) = 1/q = c(q, 1)^-1` for `q != 0`; `c(/0) = c(infinity) = a = 0^-1`; `c(/bottom) = c(bottom) = a = a^-1`; `c(/infinity) = c(0) = 0 != a = c(infinity)^-1`.
- **Claim 2:** Let `k` be the first zero pivot (`0 <= k <= n - 1`).
  - *Elimination `c < k`:* all entries and pivots are finite and nonzero; `c` preserves every step.
  - *Elimination `c = k`:* `m[k][k] = 0` (finite), so `pivot = /0 = infinity` maps to `a = 0^-1`. For every `i > k` and `j >= k`, `factor = m[i][k] * infinity` is non-finite, making `m[i][j]` and `v[i]` non-finite.
  - *Elimination `c > k` (when `k < n - 1`, including `k = 0`):* `m[c][c]` is non-finite, so `pivot = m[c][c].inv()` can be `0` (when `m[c][c] = infinity`), but it only enters `factor = m[i][c] * pivot` for `i > c > k`, where `m[i][c]` is already non-finite. Thus `factor`, `m[i][j]`, and `v[i]` stay non-finite.
  - *Back substitution:*
    - `k = n - 1`: `m[n-1][n-1] = 0` (finite), `x[n-1] = v[n-1] * /0` is non-finite, and every `i < n - 1` multiplies `m[i][n-1] * x[n-1]` into `total` before multiplying by the finite `m[i][i].inv()`.
    - `k < n - 1`: for `i > k`, `v[i]` is already non-finite, so `total` is non-finite when multiplied by `m[i][i].inv()`; for `i <= k`, `x[n-1]` (non-finite) enters `total`, and `m[i][i]` is finite (`0` at `i = k`, nonzero for `i < k`).
- **Claim 4:** Matches [wheel_algebra.py](../../../../gororoba_quantum/wheel_algebra.py#L48-L76). For symmetric PSD `G`, the Schur complement at `k` is PSD, so `s_kk = 0` forces `s_ik = 0` for all `i > k`, giving `factor = 0 * infinity = bottom` when `k < n - 1` and `x[n-1] = b'_(n-1) * infinity` when `k = n - 1`.
- **Claim 6:** [path_photometry.py](../../../../gororoba_quantum/tess/path_photometry.py#L12-L31) (`matched_patch`) only subtracts `np.nanmedian`; [effective_psf.py](../../../../gororoba_quantum/tess/effective_psf.py#L57) calls `lstsq(..., lapack_driver="gelsy", ...)`.

## Prior-work novelty check

[wheels-carlstrom.md](../../../../docs/notes/wheels-carlstrom.md#L115-L124) does not overstate novelty: it attributes the LU criterion, common-meadow elimination failure, and equational specification to their respective sources, names the exact reading scope, and explicitly notes that a wider search could still find the map `c` or the `k` split.
