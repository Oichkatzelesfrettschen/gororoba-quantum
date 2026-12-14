# Signed XOR arithmetic review

The T3 review covers the tower proof and exact tensor arithmetic. The initial public
snapshot pairs gororoba-math 173a46558 with gororoba-quantum 787864a34. The independent
mathematical reader also checks 6237e5e55 and 251023de6 respectively.

## Brief

Compare the zero-extended sum with phi_row and the sign convention with cd_core.
Try to break the XOR reindexing, primitive support and orientation tests, numerator
descent, coordinate packing, local restrictions, averaging and the rank argument for
sums. Distinguish the finite comparisons from universal theorems. Give each failure
a source location and falsifier. Use static inspection and public files alone.

## Findings and disposition

| Reader | Finding | Verdict |
|---|---|---|
| Acting | A single polynomial test matrix can mask coefficient errors. | Accepted. Base-eight digits separate bounded coefficients at the first differing digit through dimension 16. |
| Acting | A sign cocycle forces associativity. | Accepted. The matrix floor note uses cochain and leaves finite attainment open. |
| Mathematical | A common shift can miss errors. | Accepted. Independent shifts give multiplicity m on the selected syndromes and zero elsewhere. |
| Mathematical | The phase identity alone allows equal row labels. | Bounded. The paired interpretation requires distinct labels. The Python function rejects equality and the proof handles the diagonal separately. |
| Mathematical | A stale compiled file can mask a source change. | Accepted. The comparison rebuilds the three sources in a fresh directory. |
| Mathematical | A frozen leg must precede selection of a summand. | Accepted. Matrix rank selects one term across all separating cuts. The disk proof applies to a single product. |

The owner accepts the independent mathematical review and kernel checks for these
two changes. The other routes supply no verdict for this record. Neon, Savant and
Muse time out, the GLM sandbox lacks a keyring backend, and the Sonnet route reports
quota exhaustion. Additional fallback attempts have no completed report at filing.

## Behavioral checks

The twelve cases in tests/test_tensor_arithmetic.py pass with python-flint 0.9.0
and pytest 9.2.0. Gram and census checks stop at dimension 32. Restrictions stop at
dimension 16. The paper's full spectral result remains outside these checks.
