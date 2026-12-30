# TESS Huber breakpoint review

The [GLS-bin replay](../../../evidence/tess-tglc-star-model/gls-bins/README.md)
opts into the fixed-scale Huber breakpoint path. The retained data audit
covers every score row and both accepted and deliberately invalid
inputs.

Nemotron 3.5 Super VL reviewed `bec48c6db` from the public patch.
The acting review read the source and reconciled its three findings.

| Finding | Disposition |
|---|---|
| `Literal` is absent in Python 3.7 | Refuted. The repository targets Python 3.14 and qualifies its pinned Python 3.14.7 environment. |
| Invalid variances can produce a nonfinite breakpoint calculation | The estimator masks nonpositive and nonfinite variances before constructing the breakpoints. Fixed in `4a396fca1` for the remaining extreme finite case. The helper rejects a nonfinite integrated score before searching and delegates to the existing solver. |
| The write flag of a cached NumPy array could be re-enabled | Fixed in `4a396fca1`. Cached maps use immutable byte-backed storage. A focused mutation check rejects re-enabling writes. |

An OpenCode Go free run ended without a verdict. The final focused
gate gives 25 passes and two subtests. The retained replay checks all
20 published tables and rejects all 12 mutants. The direct estimator
remains opt-in. Real-image ingestion has a separate throughput gate.

The integration with the main-branch GLS replay cost pass keeps its
typed bounded Walsh cache and precomputed residual scales. The direct
path and stellar-fit import deferral are the added mechanisms.
The combined head reproduces 25 tests, two subtests, all 20 tables,
and all 12 mutants. Against the newer baseline, three fresh-process
alternating runs have medians of 0.711 and 0.613 seconds. The rank
import and immutable Walsh cache are also present in the baseline.

The hosted Codex round on `67ed94707` ends without a verdict after
the base changes. Gemini Neon high reads the focused `9d95ae594`
delta and finds no merge or numerical regression. The acting review
checks the immutable cache storage and finds no callers of the deferred
star-fit aliases. The direct solver stays qualified on the retained
input. Extreme-scale floating-point warnings remain outside that
qualification. The subsequent merge of main preserves the score and
test bytes and keeps both entries in the review index.
