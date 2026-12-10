# Review record: the A_5 maximum proof (gororoba-quantum PR 1221)

- **Tier.** T3 under `workspace/review_tier.py`: a proof, and over 300 lines.
- **Readers.** `codex` (gpt-6.2-sol, high, read-only, MCP servers off) and `agy` (gemini-4-neon-high) read c112f7f33
  on one brief with six claims and their falsifiers. The owner declined further readers on 2026-12-10.

## Verdicts on the proof

Both readers confirm claims 1 to 4:
- the reduction to the complement of C_5;
- the block form, recomputed by independent routes, with all 735 coefficients matching;
- the pair bound;
- the four-block bound, including 5,000 (x, z) pairs outside the reduction and explicit automorphisms mapping
  (e_1, e_2) to random orthonormal pairs.

Neither found a point with R > 88. codex gives an off-axis equality point, a = (x, z, z, -x) with x = e_1 + 2e_2 + 2e_3
and z = 2e_1 + e_2 - 2e_3, at which G = 24 and R = 88.

## Findings

| # | Reader | Finding | Outcome |
|---|---|---|---|
| 1 | codex | `--replay-full` failed on a second platform: the pair search reached its bound from 23,368 starts against 23,373 stored | The replay skips the reach counts and requires the fresh verdicts to equal the stored ones; the README states the platform dependence |
| 2 | both | The replay never rechecked the stored certificates, and the verdicts read a cached flag | `recheck_certificates` re-evaluates each certificate in integers in `--check` and `--replay-full`; the verdicts read the exact value, the bound field, the start count and a finite excess; tests mutate each |
| 3 | both | The searches took 25,088 one-per-block four-blades, not every four-blade as predicted | The README and the certificate claim state the narrowing |
| 4 | codex, agy | The SVD grid and the start preparation ran as serial loops | Both are vectorized |
| 5 | both | The README omitted the trace condition of the 2 x 2 argument | Stated: both squared singular values are at most 36 exactly when p(36) >= 0 and 36 >= trace/2 |
| 6 | both | The uv count read 14 for 7 monomials | Inclusion-exclusion gives 7, and a test pins it |
| 7 | codex | The alternativity README still listed 88 as open | A results row pins that README by digest, so it keeps its bytes. The four-block README carries the correction, with the Hessian wording, in "Corrections to the alternativity record" |
| 8 | agy | Pool ids in tracked files | Removed. PREDICTIONS.md carries a dated note, and its first commit 9f48ecee9 keeps the original |
| 9 | agy | The angle t was overloaded, the cited Proposition 3.17 and Theorem 8.2 were missing, and degenerate cases were implicit | theta names the angle, q = sin^2 theta, the citations and the x = 0, z = 0 and z parallel to x cases are stated |
| 10 | agy | The self-test lacked a direct table and gradient check | It checks table_for(32) against cd_core.cd_sign at every entry and the gradient against central differences |
| 11 | agy | A dead counter of repeated four-block monomials | Removed |

## Advisor

The Advisor read the reconciled findings last. It re-derived the {1, 2} block, its Frobenius square, determinant and
factorization, and the pair-bound chain from the printed form. It asked for six things:

- a confirmation pass by agy on a second platform, since the replay failure had been measured on one;
- the runner-image exemption to name the skipped reach counts;
- the residual of the associator match computed from integer sums instead of a serial loop over Fractions;
- the alternativity claim's boundary to point to the A_5 proof;
- the reduction to rest on Q1 alone: F(a) = F(pi a) <= 56 |pi a|^4 <= 56 |a|^4. BCDI becomes a cross-check, and the
  claim's only cited assumption is G2 transitivity;
- validation at the final head.

Each is done.

## Confirmation

One `agy` pass (gemini-4-neon-medium) at 2355dc309 ran on the build host, a second platform with numpy 2.5.5 and
OpenBLAS 0.3.34:
- `--self-test`, `--check` and `--replay-full` passed;
- two mutated certificates failed `--check`;
- five outcome cells matched the code;
- the reduction through Q1 is valid.

Its one finding, that the recheck left the certificate's float unread, is fixed with a test that no longer masks it.

## Hosted round

The one hosted Codex round read feef71f76 and left one thread. It found that the octonion associator tensor came from a
serial loop over 512 index triples. The fix builds the tensor by two contractions of the basis left matrices, and the
contracted tensor equals the looped one at every entry.

## Advisor, second round

The Advisor read the head after the hosted round and the ledger pair. It withdrew two of its own asks: the results row
for the spectral bound stays current, and the pinned alternativity README keeps its bytes. It asked for a source for
G2 transitivity, the proof's one cited assumption. The README now cites the Moreno result through the note on arXiv
2411.18881 and Fulton and Harris, Exercise 22.27* (b), and the claim lists both notes. The largest search excess in
the record is 8.5e-14, which the README rounds to 9e-14.
