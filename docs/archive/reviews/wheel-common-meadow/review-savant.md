# Review report

Read-only review of the two files at the `wheel-algebra/common-meadow-collapse` head. `AGENTS.md` was read first; no file was changed, no job was started, no subagent was spawned.

## Execution limits

The session denies shell execution, so neither the diff nor the self-test could be run:

- `git diff origin/main...HEAD` → `Permission denied: shell`
- `python3 -W error gororoba_quantum/wheel_algebra.py --self-test` → `Permission denied: shell`

I therefore reviewed the files by reading and derived the mathematics by hand. The one measured number used below (21870) is taken from the retained record `docs/archive/reviews/wheel-elimination-kinds/README.md:46`, not from a fresh run.

## Verdicts on the six claims

| # | Claim | Verdict | Basis |
|---|---|---|---|
| 1 | `c` preserves `+` and `*`; reciprocal fails exactly at infinity | **confirmed** | Derivation below; `wheel_algebra.py:165-184`, `225-227`, `376-378`, `567-575` |
| 2 | `c(solve(A,b)) = meadow_solve(A,b)` for every square rational `A`, `b` | **confirmed** | Proof below, including `k = 0` and `k = n-1`; exhaustive check on n ≤ 3 is in `kind_theorem_failures` (`wheel_algebra.py:419-458`, `442`) |
| 3 | With `0^-1 = 0`, `meadow_solve` disagrees on 21870 of 35370 systems | **confirmed from the retained record; not re-executed** | `docs/archive/reviews/wheel-elimination-kinds/README.md:46`; the current self-test itself only asserts the `[[0]], [1]` control (`wheel_algebra.py:576`) |
| 4 | The note's three kind statements match the docstring and are true | **confirmed** | `wheels-carlstrom.md:72-80` vs `wheel_algebra.py:48-52`, `67-76`; derivation below |
| 5 | The note describes its sources correctly | **undecided** | The four sources are not in the tree and no web tool is available in this session |
| 6 | The TESS paragraph is true of the tree | **confirmed** | `path_photometry.py:12-31`; `effective_psf.py:35-60`, `57`, `244` |

## Derivations

### Claim 1

`Wheel` canonical pairs are `(q,1)`, `(1,0) = infinity`, `(0,0) = bottom`. Addition and multiplication both take the second coordinate `y y'`, so if either operand is non-finite the result is non-finite; the meadow's `a` absorbs both operations. If both operands are finite, the operations are ordinary `Q` operations. Hence `c` preserves `+` and `*`.

For the reciprocal, `c(x)^-1` is `1/x` for finite non-zero `x`, `a` for `x = 0`, `a` for `x = bottom`, and `a` for `x = infinity` (since `a^-1 = a`). On the wheel side, `c(/x)` is `1/x` for finite non-zero `x`, `c(infinity) = a` for `x = 0`, `c(bottom) = a` for `x = bottom`, and `c(0) = 0` for `x = infinity`. The only mismatch is `x = infinity`. Confirmed.

### Claim 2

`c` is a homomorphism for `+`, `*` and negation, and commutes with the meadow inverse except at `infinity`, where the wheel gives `0` and the meadow gives `a`.

- **Before the first zero pivot:** every pivot is finite non-zero, so wheel elimination and meadow elimination are the same field elimination step by step.
- **At the first zero pivot `k`:** the wheel pivot is `/0 = infinity`, the meadow pivot is `a`, and `c(infinity) = a`. For every row `i > k`, `m[i][k]` is still finite, so `factor = m[i][k] * infinity` is `infinity` (non-zero entry) or `bottom` (zero entry); in the meadow the factor is `a`. Thus `c(factor) = a`, and every `m[i][j]` (`j ≥ k`) and `v[i]` (`i > k`) becomes non-finite.
- **Later pivots `c > k`:** `m[c][c]` and every `m[i][c]` below it are non-finite. The only inverse mismatch is `/(infinity) = 0` versus `a^-1 = a`, and it multiplies a non-finite operand, giving `bottom` on the wheel and `a` in the meadow.
- **Back substitution:** for `i > k`, `v[i]` and hence `total` are non-finite, and `x[i]` is non-finite. At `i = k`, `x[k] = total * infinity` is non-finite (`infinity` if `total` is non-zero finite, `bottom` if zero or non-finite). For `i < k`, the sum over `j > i` contains the non-finite `x[k]`, so `total` is non-finite and `x[i]` is non-finite.

Thus after any zero pivot every wheel component maps to `a`, which is exactly what the meadow returns once a zero pivot appears. With no zero pivot both return the field solution. Both extreme cases were traced: a zero pivot at `k = 0` (`solve([[0]], [1])`) and at `k = n-1` (`solve([[1,0],[0,0]], [1,1]) = [bottom, infinity]`). Confirmed.

### Claim 4

The note's three bullets are the docstring's three statements:

- Finiteness iff all leading principal minors are non-zero, then the unique solution: `wheels-carlstrom.md:72-74` = `wheel_algebra.py:48-52`. True: the pivot at step `k` is `D_k / D_(k-1)` while previous pivots are non-zero.
- PSD, `k < n-1`: `75-77` = `wheel_algebra.py:67-70`. The Schur complement at the first zero pivot is PSD with `s_kk = 0`, so its row and column are zero; `0 * infinity = bottom` absorbs everything. True.
- PSD, `k = n-1`: `78-80` = `wheel_algebra.py:71-76`. The last component is `b'_(n-1) * infinity`, hence `bottom` when `b` is in the column space and `infinity` otherwise; earlier components are then `infinity` or `bottom`. True.

No sentence of the note adds a kind claim beyond the docstring.

### Claim 6

`matched_patch` (`path_photometry.py:12-31`) only computes a masked `np.nanmedian` and subtracts it; it solves nothing. The vendored TGLC fit `_fit_linear_model` (`effective_psf.py:35-60`) calls `lstsq(..., lapack_driver="gelsy", ...)` at line 57, and `fit_psf` reaches it at line 244. `docs/evidence/tess-tglc-star-model/rank_cutoff_measure.py:1` describes itself as measuring "the gelsy rank estimate of the vendored tglc fit". Confirmed.

## Findings ranked by consequence

### 1. "Bottom and infinity ... carry no information" is false for infinity, and false for the kernel (substantive wording)

- `docs/notes/wheels-carlstrom.md:82-83` and `gororoba_quantum/wheel_algebra.py:81-85`.

The sentence says a bottom or infinite component carries no consistency or kernel information. But:

- If the first zero pivot is at `k = n-1`, all earlier pivots are non-zero, so elimination up to the last column is an equivalence over `Q`. The last transformed equation is `0 = b'_(n-1)`, and the system is consistent exactly when `b'_(n-1) = 0`. The wheel returns `infinity` exactly when `b'_(n-1) != 0`. Hence **infinity implies the system is inconsistent** (though an inconsistent system can also return bottom, as the note's first example shows). The docstring itself says "infinity appears only from an inconsistent right side" at line 80-81, which tensions with "carries no consistency information".
- Any non-finite component implies some leading principal minor vanishes, hence `D_n = det = 0`. So it does certify a non-zero kernel, i.e. singularity. The docstring's own "all bottom means singular" (line 79) says as much.

What survives is the intended weaker statement: bottom is not a consistency test, and the kind does not determine the kernel. Suggested wording: "Bottom carries no consistency information; infinity appears only for inconsistent systems; neither determines the kernel." Verdict: **falsified as written**, with the underlying mathematical facts confirmed.

### 2. "gives a partial one" is ambiguous (minor)

- `docs/notes/wheels-carlstrom.md:104`.

`c` is a total function. What is partial is the homomorphism property: it preserves `+` and `*` but not `/` at infinity. A cold reader can read "partial one" as a partial map. Suggested: "is a partial homomorphism: it preserves `+` and `*` but not `/` at infinity".

### 3. The one-line proof of claim 2 is a sketch, not literally the step it describes (minor)

- `gororoba_quantum/wheel_algebra.py:92-94`; `docs/notes/wheels-carlstrom.md:108-110`.

At the **first** zero pivot the reciprocal is `/0 = infinity`, i.e. the inverse of a finite element, not "the reciprocal of a non-finite element". The failure at infinity occurs at later pivots and in back substitution, where the non-finite reciprocal multiplies `total`; the sketch does not say why `total` is non-finite there. The conclusion is correct (the trace in Claim 2 above closes both gaps), but the sentence should say "at every later pivot, and for the back-substituted total".

### 4. The Bergstra-Ponse year is stated two ways (minor, undecided)

- `gororoba_quantum/wheel_algebra.py:89` says "(Bergstra and Ponse 2015)", while `docs/notes/wheels-carlstrom.md:99` cites `arXiv:1406.6878v4` (submitted 2014). I cannot open the source to decide whether 2015 is a publication year; the two files should agree or the note should give the version's year.

### 5. The 21870 figure is a calibration, not something the self-test recomputes (clarity)

- `gororoba_quantum/wheel_algebra.py:576` checks only `meadow_solve([[0]], [1]) == [None]` and the `0^-1 = 0` control. The 21870 count is recorded in the archive, not asserted by the current self-test. The brief's "the self-test can fail" is true in the falsifiability sense, but the number cannot be regenerated from the self-test as written. I derived the structure of the count: with `0^-1 = 0` the meadow stays finite throughout, so it differs exactly on systems whose matrix has a zero leading principal minor; the 2×2 contribution is `(81 - 36) * 9 = 405` (36 of the 81 matrices have `a != 0` and `ad - bc != 0`), and 35370 - 21870 = 13500 agree.

## Prior-work paragraph

Does it overstate novelty? **No.** `wheels-carlstrom.md:121-124` scopes the negative claim to what was read ("In that scope no source states...") and explicitly allows that a wider search could find the map `c` or the pivot-index split. The table already credits Darve with the leading-minor criterion, Dias et al. with meadow elimination, and Bergstra-Tucker with the wheel-of-Q specification. If anything the paragraph is conservative: the map `c` is an elementary collapse of the two non-finite classes, and the note presents it as a repository inference. I could not open the four cited sources, so the source descriptions in the table remain undecided (Claim 5), not falsified.
