# Conditional arithmetic and Gram boundaries: validation record

Date: 2026-12-14. Tier: T3, because the change concerns exact numerical
claims, parallel computation and more than 300 lines. Status: local
validation complete; draft review remains open.

The base is the existing [Gram-recovery PR 1294](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/pull/1294)
at `8075e68c108ddc5f7b542d8302cef95702c1c36d`.
The locally reviewed code head is `2faa76374fbb508200a27179ae9d425f43efe3c3`.
The published code head is `4cc31dd6cbb22c949590526c55fc85b30bf6713e`,
with Git tree `ec2173207366e4990acbe5b291bccc52cc912030`. Publication through
the GitHub API changes commit metadata and updates the topic note's two
immutable links to the published math commit. All executable source and
test bytes equal the locally checked code.
The production `gram_recovery.py` belongs to that existing change and is
unchanged here. This change adds exact conditional-arithmetic computations,
independent boundary tests and documentation. A later evidence commit adds
this record and the saved census without changing executable code.

## Results and reproduction

CPython 3.14.7 on x86-64 Linux, exact integer and rational arithmetic:

| Check | Result |
|---|---|
| Four-file focused pytest command below | 46 passed in 6.85 s |
| Pinned Ruff 0.17.4 check and format | Pass on all three new Python files |
| Pinned mypy 2.4.1 | Pass on all three new Python files |
| Scoped Markdown targets and anchors | Pass on the changed topic documents |
| Exact CD census | 1,360 basis products bound; 37,440 triples checked |
| Companion Lean comparison | 126 exact equalities pass; four reference mutants refuted |

The test count comprises 13 conditional-arithmetic cases, 10 additional
Gram-boundary cases, and 23 existing tensor-arithmetic and recovery cases.

```sh
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 GOROROBA_WORKERS=1 \
  "$PYTHON" -B -W error -m pytest -q \
  tests/test_tensor_arithmetic.py tests/test_gram_recovery.py \
  tests/test_gram_recovery_boundaries.py tests/test_conditional_arithmetic.py

GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 GOROROBA_WORKERS=2 \
  "$PYTHON" -B -W error gororoba_quantum/conditional_arithmetic.py \
  --dimensions 4 8 16 32

"$PYTHON" -B ci/pinned_tool.py ruff check \
  gororoba_quantum/conditional_arithmetic.py tests/test_conditional_arithmetic.py \
  tests/test_gram_recovery_boundaries.py
"$PYTHON" -B ci/pinned_tool.py mypy \
  gororoba_quantum/conditional_arithmetic.py tests/test_conditional_arithmetic.py \
  tests/test_gram_recovery_boundaries.py
```

[runtime.json](runtime.json) retains the exact witnesses and full census.
The [topic note](../../../notes/topics/conditional-arithmetic.md) explains
their mathematical interpretation and links the formal module at its
fixed commit. The runtime source SHA256 is
`6b646b8a8e53dfe40306c917f8a284e13d1d80de540d070259a782310684c27f`.

## Review reconciliation

The acting review identifies two important calibration requirements:
a lawful semiring table need not represent the intended natural-number
quotient, and a generic associator identity need not identify the intended
CD multiplication. The checks therefore bind the quotient's representatives
and compare every sparse basis product against `cd_core` before the census.
The tests reject table corruption, sign corruption and removal of the
interaction term, while retaining the maximum-addition semiring as a
lawful alternative with different canonical numerals.

Independent static review at the code head identifies no actionable
mathematical defect. It checks the direct left-action contraction,
aggregate trace-bit ambiguity, odd-denominator example, requested-precision
residual rule, signed zero-product slice and associator transport.
The 336 zero-product rows retain 168 positive and 168 negative oriented
associators; modulo four erases their sign and modulo eight distinguishes
it. These are a separate slice from the overlapping kite census.

The [review brief](brief.md) retains the claims and falsifiers. The required
external review stack is **not run**: the `agy`, `vibe`, `opencode` and
`grok` executables are unavailable. Supplemental in-session review does
not replace that stack. Hosted review and merge are not requested, and the
full repository test/premerge suite is not run locally. The draft targets
the existing Gram-recovery branch until that work reaches main.

## Limits

The typed count equality identifies two with all larger counts. The
separate interaction operation leaves ordinary addition unchanged.
The norm witness is unnormalized; its normalized probabilities sum to one.
The Lean associator theorem uses coupling one, while the runtime covers
the listed integer couplings and finite dimensions.

Recovery returns a unique residue at the specified precision after the
aggregate extra trace bit is supplied. This does not establish a unique
rational or integer input, positive semidefiniteness, physical
realizability, or a general kernel-checked inverse theorem. The direct
independent contraction covers all 154 symmetric coordinates at dimensions
4, 8 and 16; dimension 32 is covered by signed dense recovery cases using
the existing Gram-row generator.
