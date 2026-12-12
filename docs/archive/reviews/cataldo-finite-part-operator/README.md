# Finite-part operator and spectral count review

The T3 review covers the operator domain, existence argument and exact
coefficient check at `9278b232b1827e38cec34e79f53a40c93a66e14b`.
The [brief](brief.md) applies to the [proof](../../../evidence/cataldo-stability-continuation/finite-part-comparison.md)
and its inputs. The in-session review and Neon high form the standing pair.
Muse Free supplies a separate mathematical reading. Vibe lacked its
required credential and returned no review.
Grok high supplies the additional domain and threshold review.

## Acting review

The review reads 9278b232b before the independent reports. The normalization
uses $dy=dx/(2y)$ and gives twice the areal norm. The cutoff derivative
has leading coefficient $-8/9$. Multiplying its derivative by the leading
singularity and subtracting the opposite product gives the negative divergence
$-8/(9\sqrt x)$. The independent $x^{5/4}$ branch contributes $3B/2$.

The adjoint test on interior-domain vectors forces $k-bh$ into the maximal
domain. Testing the two scalar generators then fixes both remaining coordinates.
The Cayley argument needs a genuine resolvent pair. The two nonreal test
points and the scalar Schur complement supply it. Weak compactness is used on
a ball of representatives with last coordinate one, so the limit cannot vanish.

The exact check passes at CPython 3.14.7 with SymPy 1.14.0. It verifies
the comparison polynomials and trial integrals, and reads the bracket.
It does not replay the Wronskian integration. The analytic proof should make
the finite-part convention, the distinction between analytic derivatives
and real secants, and the limits of a count without multiplicity explicit.

## Dispositions

| Reader and finding | Decision and evidence |
|---|---|
| Neon 1, Muse F1, threshold orientation | Accepted. The check pins the threshold bytes and tests the middle positive control below 105/32. The proof relates the zero-energy determinant to the normalized mismatch by a positive factor. The disk counts zeros in stiffness. |
| Neon 2, interval | Accepted. The index gives the stiffness interval and a real line break. |
| Neon 3, cutoff | Accepted. Support ends by 1/2, within the common series disk. |
| Neon 4, Muse F7, continuity | Accepted. Testing the numerator against a fixed vector explains weak continuity. The graph resolvent and the scalar coefficient give local norm continuity. The unit last coordinate keeps the limiting line nonzero. Continuation gives existence at the specified stiffness without identifying the numerical iterate. |
| Neon 5, primitives | Accepted. The check differentiates explicit rational and arctangent primitives smooth on the positive axis and evaluates both limits. |
| Muse F2, maximal-domain powers | Partial. A cutoff of x to the power 11/10 lies in the maximal domain and violates the suggested 5/4 estimate. The functional uses the graph norm there. Integral evaluation requires convergence and the boundary bracket, both available for the eigenvectors. |
| Muse F3, zero kernel | Accepted. The two endpoint powers kill the boundary products in the energy identity for a hypothetical kernel vector. |
| Muse F4, negative index | Refuted. The proposed span of (0,1) and (p,1) with unit p contains (p,0) of strictly positive norm. Projection to the negative coordinate is injective on every nonpositive subspace. |
| Muse F5, endpoint | Accepted. The power at zero energy describes infinity. |
| Muse F6, ordering | Accepted. The independent polynomial comparison supplies positivity before the spectral argument uses it. |
| Muse F8, coordinates | Accepted. The equation identifies x with r minus one. |
| Grok 1, right edge | Accepted. The positive control strictly between the bracket and 105/32 suffices by continuity and strict monotonicity. |
| Grok 2, simplicity | Accepted. A change of spectral variable needs a nonzero Jacobian. Squaring at zero fails that test. |
| Grok 3, throat | Accepted. Smooth even data exclude the absolute cubic power in the original variable. |
| Grok, cutoff annulus | The integrated bracket includes the full cutoff derivative through v. Its upper endpoint vanishes outside the support. Only the local lower bracket remains. |

## Validation

The exact check runs with CPython 3.14.7 and SymPy 1.14.0.
Run from the repository root with the pinned interpreter.

```sh
s=docs/evidence/cataldo-stability-continuation/finite_part_comparison.py
"$PYTHON" -B -W error "$s"
"$PYTHON" ci/pinned_tool.py ruff format --check "$s"
"$PYTHON" ci/pinned_tool.py ruff check "$s"
"$PYTHON" ci/pinned_tool.py mypy "$s"
"$PYTHON" -B scripts/check_markdown_links.py
```

The initial hosted scripts lane exceeded the throat-response mutation
test budget. The same test exceeded the local budget on clean main at
`d5862d406`. The operator change leaves that test and its budget intact.

## Hosted review and admission

The hosted review found independent symbolic checks running in serial.
The trial, stiffness and primitive workers now use the shared ordered map.
The exact script gives identical output with one and three workers.

Two separate scripts jobs exceeded the per-test budget for the three E6
mutations grouped into one item (24.85 against 24.15 seconds and 29.35
against 28.8 seconds). On clean main the same item took 18.96 against
15 seconds locally. Each mutation computes its own record. Running the
three unchanged controls as separate cases should preserve each failure
signal and fit the per-item limit. A passing mutant, lost case or budget
overrun in the targeted pytest run refutes that prediction.

The split alone fails under local contention. The first case took 22.16
seconds against 15. Each record started a process pool for seven shell
radii, even for the two identities independent of radius. The revised
control uses one worker through the standard worker setting and retains
all seven radii. Each of the three parameterized cases should reject
the same mutation within the unchanged budget.

## Timing stop report

The one-worker hypothesis fails. On the scoped test and review diff over
`5e9703d2e`, the first two cases in
`pytest -q tests/scripts/test_cataldo_throat_response.py::test_e6_mutants_fail_their_checks --durations=3`
took 26.30 and 24.01 seconds. The limit is 15 seconds. Removing pool
startup alone leaves the cost of seven symbolic substitutions. The
production self-test already checks each mutation over all seven radii.
The two symbolic identities in e6_checks are independent of radius.
The third control needs one witness to falsify the shell identity.
Use radius 2 in the PR mutation fixture and retain the full positive
grid. All three targeted cases must still detect their mutants under
the unchanged budget.

All three controls reject the mutations at radius 2 in 11.62, 7.74 and
1.96 seconds respectively under CPython 3.14.7.
