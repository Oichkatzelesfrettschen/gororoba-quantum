# Coefficient-recovery falsification controls

The [audit.json](audit.json) record is deterministic CPU evidence for the
bounded coefficient problem developed in the [identifiability note](../../notes/topics/coefficient-identifiability.md)
and built on the [quotient observation analysis](../../notes/topics/quotient-recovery.md).
The producer imports the canonical unpaired `phi_row` from
`scripts/a5_twist_moments.py`. It does not import the coefficient decoder.
Every observation in the census is actually evaluated through that map;
the code does not replace equality of observations with the proposed theorem.

## Reproduce

Use the repository's pinned Python environment, with `$PYTHON` exported:

```sh
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
export GOROROBA_WORKERS=2
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MALLOC_ARENA_MAX=2
PYTHONPATH=gororoba_quantum:scripts "$PYTHON" -m coefficient_recovery_audit > docs/evidence/coefficient-recovery/audit.json
"$PYTHON" ci/pinned_tool.py ruff format --target-version py313 gororoba_quantum/coefficient_recovery_audit.py
"$PYTHON" ci/pinned_tool.py ruff check gororoba_quantum/coefficient_recovery_audit.py
"$PYTHON" ci/pinned_tool.py mypy gororoba_quantum/coefficient_recovery_audit.py
```

Measured environment: CPython 3.14.7, python-flint 0.9.0, SymPy 1.14.0,
Ruff 0.17.4, mypy 2.4.1. Format, lint and type checks passed. The retained
producer run took 3.62 seconds with two process workers. A local watchdog
sampled the process tree every 0.1 seconds, with a 1 GiB RSS abort threshold
and a 120-second wall limit; sampled peak RSS was 67,780 KiB. This is sampled
usage, not an allocator-enforced hard limit. No address-space cap, solver
approximation, random seed, external execution service or quantum job was used.
The bounded jobs complete independently through `parallel.ordered_map`; the
fiber tables within each job are shared accumulators. Output is written once
at completion; no long-run checkpoint or cloud cleanup is needed.

## Populations and controls

- All residue vectors in dimension 4 at precisions 1 through 6 and dimension
  8 at precisions 1 and 2: 316,104 vectors in eight populations. No two
  rank-one inputs with equal observations have different Gram residues.
  Every observed dyadically primitive Gram fiber satisfies the predicted
  scalar square-one-unit orbit condition.
- All nonzero signed triples with coordinate bounds 1 through 6, precisions
  1 through 6, and three admissible classes: unrestricted, at least one odd
  coordinate, and integer gcd one. The 108 populations contain 76,356 vector
  visits, with repeated members across bounds and classes. Exact observation
  fibers test magnitudes, normalized coordinate energies, signed direction,
  full coefficient vectors modulo a global sign, and known-norm fibers.
  All uniform magnitude and signed-direction thresholds agree with the
  stated predictions on these populations.
- The first nonnegative collision of the square map is independently found
  by increasing search for each precision 1 through 16. The largest
  injective magnitude bounds are 1, 1, 2, 3, 5, 7, 11, 15, 23, 31, 47, 63,
  95, 127, 191 and 255.
- Explicit boundary collisions preserve the exact norm. For every tested
  modulus M, `(1,M,8M)` and `(1,4M,7M)` also preserve positivity, integer
  primitivity, full support and exact norm, but change even the unordered
  magnitude multiset. Knowing the norm does not guarantee recovery at arbitrary precision; its
  implied height bound can instead determine a sufficient larger precision.
- In the canonical sedenions, `e1+e2+e9+e10` and `e1+e2+e9-e10` have identical
  absolute coefficients and norm squared 4, but exact FLINT multiplication
  ranks 16 and 12. Multiplication by `-e7+e12` gives `-2e6-2e13` and zero,
  respectively. Magnitude recovery does not itself recover zero-divisor status.
- Positive definite diagonal twists `Q=diag(2,4,6)` and `Q'=diag(4,2,8)`
  have the same observation of `Q^2` modulo 8 but different relative
  coefficient magnitudes. The original full-rank twist model is not
  automatically covered by a rank-one coefficient prior.

The finite censuses falsify incorrect thresholds and test the specified
witnesses. Universal precision and rank statements require the separate
mathematical proofs. This record is not a machine-checked refinement proof
of the Python reconstruction implementation.


## Decoder and formal verification

The decoder and existing observation tests passed together: 60 tests,
4.94 seconds. Pinned Ruff format/check and mypy passed for the new decoder,
audit producer and tests. The acting adversarial review checked square
lifting, rank priors, sign-component consistency, rational reconstruction
and original Q² scope. It corrected a scale-invariance wording error,
added a controlled malformed-triangle rejection and clarified how known
norm determines a sufficient height bound. The selected Gemini Neon high
review has not run because its launcher is absent from the active workspace.

```sh
"$PYTHON" -m pytest -q tests/test_coefficient_recovery.py tests/test_quotient_recovery.py tests/test_gram_recovery.py
```

Formal source: [LowRankObservation.lean](https://github.com/Oichkatzelesfrettschen/gororoba-math/blob/1a2e7036eab3820b3c7699509ce0fa52ec3b5ced/lean/GororobaMath/Algebra/LowRankObservation.lean),
math PR #308. Targeted Lean 4.35.0 / Mathlib v4.35.0 build with warnings as
failures passed (1,890 jobs). Axiom audit: 13 declarations, no axioms outside
the allowed propext / Classical.choice / Quot.sound set. Independent kernel
replay passed. This formalizes the determinant/rank separation with the
observation-fiber description explicit as a hypothesis, not the full Phi
or Python decoding pipeline.

SHA-256 identities:

```text
ab474661a1845d3601f33513459cb94b9fda027bd1a0ffc244439dccebf9d8ba  gororoba_quantum/coefficient_recovery.py
a47fb3848c28860197e2da669f5728ae71fada3182ffe14261bc85b20b73a328  gororoba_quantum/coefficient_recovery_audit.py
0a66e5548610829bf2f73b7cbd745cae2564c6f38db0b628736bfb2b22a2c4d3  tests/test_coefficient_recovery.py
5f78e1e69b26699e19ae9f32ba85c5f4bbbbb6d3076358c12f9926bf82753d7f  docs/evidence/coefficient-recovery/audit.json
813002e2a3be0f6b7b2697f90483fbcb4e2f962747ef4697334b0f33df939cb6  docs/notes/topics/coefficient-identifiability.md
146f7f3b51b5dd34c888a99d1e42a5351b3075b9f143c4ebfa2973163bb3d6ea  gororoba-math:lean/GororobaMath/Algebra/LowRankObservation.lean
```
