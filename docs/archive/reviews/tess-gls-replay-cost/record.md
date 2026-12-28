# TESS GLS replay cost review

Tier T1. The GLS table replay reuses invariant Huber and Walsh inputs.
The rank statistic imports SciPy rankdata in the command that needs it.
The [retained GLS archive](../../../evidence/tess-tglc-star-model/gls-bins/README.md)
binds the input arrays and tables.

Gemini 4 Neon high reads d5baba8ce. Its findings drive bfe0520c4.

| Finding | Disposition |
|---|---|
| A private caller can toggle an owning NumPy array's write flag | The cached view uses immutable bytes. Every admitted cache length rejects enabling writes. The uncached producer still returns a fresh array. |
| Unusual types can alias a cache key | The cache is typed and the production key comes from the Python integer dyadic length. |
| A size bound on entries can hold large arrays | Only dyadic lengths 16 through 4096 use the cache. Their retained array data total 65,408 bytes. Larger tracks compute their sequencies without retaining them. |
| Hoisting can change the failure before a zero-iteration loop | The runner constructs the original range before evaluating the invariant scale. The extreme zero-iteration witness preserves the original exception and message. |

The OpenCode Zen seats refused the free limit. The two OpenCode Go seats
reached the configured time limit without a verdict. Qwen 4 35B through
the NVIDIA public-source seat reads bfe0520c4 and finds no reachable
regression. The source binds the review's import conclusion to rankdata
and preserves the other SciPy uses. The cache byte count concerns array
data. The NumPy array and cache bookkeeping add small fixed overhead.

The final replay recomputes all five score and fifteen track tables from
23 digest-checked arrays. The self-test rejects all twelve mutations.
The nulltrend command reproduces the eager-import output on the retained
ED138 table. The cache and Huber controls exercise the boundaries above.
The final source head passes hosted lint, types and spelling.

Three paired fresh replays on a Ryzen 5 5600X3D measure median CPU time
at 2.42 s for the base and 2.02 s for the scorer-only change. Two paired
startup replays measure 1.97 s median CPU and 101,912 KiB peak RSS with
the eager rank import and 1.52 s and 64,606 KiB with the deferred import.
All measurements use one worker and one native BLAS thread. Shared host
load limits comparisons of elapsed time. The focused workstation suite
is unrun while the workstation lease is held.
