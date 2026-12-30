I could not run `git diff` or the self-test itself: this session denies shell execution, so I reviewed the working-tree `gororoba_quantum/wheel_algebra.py` by hand (and the retained Carlstrom note for the axiom numbering). That limit matters for the "ruff/mypy clean" and "new in the diff" parts below.

## Claim 1 - confirmed, no finding

The mechanism holds in the code. `Wheel.__add__` (wheel_algebra.py:151-154) and `__mul__` (156-157) always produce second coordinate `y y'`, so any non-finite operand keeps `y = 0`; `__neg__` (159-160) preserves `y`; `inv` (165-167) is the only escape to finite, and only for infinity -> 0. In `solve` (286-304) that 0 is always multiplied by a non-finite total (after the first zero pivot every row below and every right-side entry is non-finite, and back substitution cannot cancel non-finite to finite), so it yields bottom, never a finite component. For `[[0]]` with rhs 0 the result is bottom; for `[[1,2],[2,1]]` it is the exact field solution. I found no matrix/right side with a mixed finite/non-finite result and no zero-leading-minor case with a finite component. The `inv(infinity) = 0` exception does not open a gap.

## Claim 2 - confirmed, no finding

For PSD G the Schur complement at the first zero pivot is PSD with `s_kk = 0`, so `|s_kj|^2 <= s_kk s_jj` gives a zero row and column; every row below gets factor `0 * infinity = bottom`, and bottom propagates through every later operation and every back-substituted component (I traced `diag(1,0,1)` and `diag(1,1,0)` with consistent and inconsistent right sides). For k = n-1, the last component is `b' * infinity`: 0 gives bottom, nonzero gives infinity, and earlier components are infinity or bottom. The sentence "infinity appears only from an inconsistent right side whose last pivot is the only zero one" is true on PSD input: with k < n-1 everything is bottom even for inconsistent b. `docs/evidence/wheel_zero_divisors/result.json` (first zero pivots 9-20, all before the last index) is consistent.

## Claim 3 - confirmed for the exact fixtures, plausible for the rounded c3 fixture

- `[[1,2],[2,1]]`, rhs `[1,1]` -> `[1/3, 1/3]`: verified by hand.
- `[[0,1],[1,0]]`, rhs `[1,1]` -> bottom in both: verified.
- `[[1,0],[0,0]]`, rhs `[1,1]` -> `[bottom, infinity]`: verified.
- Exact copy and zero column -> bottom: follows from claim 2 (singular consistent Gram, last pivot), verified for the given rhs.
- Perturbed copy -> finite: the 2-column Gram is singular iff `1e-12` is parallel to `c1 = (0.1, 0.7, 1.3)`; the increments are all ~`1e-12` while `c1`'s components differ by orders of magnitude, so it is non-singular. Confirmed by reasoning.
- `c3 = c1 + c2` -> finite: I verified rounding occurred (the first component's exact error is `1/2^55`), but the Gram is singular iff the rounding error lies in `span(c1, c2)`, which I cannot exclude exactly by hand. The assertion rests on the specific float values; plausible, not independently recomputed.

## Claim 4 - confirmed, with the stated boundary

The expectation is wheel-free: exact leading minors, all principal minors for PSD (correct: symmetric plus all principal minors nonnegative), augmented rank for consistency, and `fraction_solve` for values. It enforces exactly the documented statements: exact solution when all leading minors are nonzero, no finite component whenever one vanishes, all-bottom for PSD when consistent or k < n-1, and last-infinity when inconsistent at the last pivot. The stated boundary is real: the check asserts only "no finite, last infinity" there, so `infinity + infinity = infinity` passes it; I verified axiom (3) at `(infinity, infinity, infinity)` and the `x - x` check both reject that wheel.

## Claim 5 - plausible overall; two findings

**Finding (confirmed), wheel_algebra.py:54-56 - prose is backwards.** "Nonzero leading minors are weaker than invertibility" is false: all leading minors nonzero implies `det = D_n != 0`, hence invertibility. The converse fails, as the docstring's own second example shows: `[[0,1],[1,0]]` is invertible but has `D_1 = 0`. Reproducing input: `[[0,1],[1,0]]`. "Stronger than" (or "not equivalent to") is the accurate wording.

**Finding (plausible), wheel_algebra.py:469-479 - serial seeded loop.** The Gram loop draws `gram, rhs` from the shared `rng` and immediately solves, serially. The repository rule requires items that share a seeded generator to draw every input first and then map, and CPU-bound independent items to go through `parallel.ordered_map`. If these lines are part of this change, this is that pattern; the 40 tiny trials make the cost small. Fix: draw all `(gram, rhs)` pairs first, then map.

**No finding on the seed:** the only seed literal is `SELF_TEST_SEED` (wheel_algebra.py:117), registered at `ci/reproduction_seeds.json:557-562`; the ledger is shrink-only against main, so it is not a new literal here.

**ruff/mypy:** plausible, not verifiable in this session. A manual pass finds ordered imports, no asserts, no unused names, line lengths under 120, and consistent annotations, but I could not run the tools.
