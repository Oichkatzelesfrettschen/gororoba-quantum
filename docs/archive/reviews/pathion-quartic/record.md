# Pathion quartic evidence review

The numerical and exact reviews examine commit `91bf7bddd`. Both reviewers independently recover the coefficient identity and its two real equality families. The reviews classify the change as T3 for hard numerics. The source revision and the checked follow-ups below fix the scope of each finding.

| Reader | Finding | Disposition and check |
|---|---|---|
| Codex and Neon | The retained five abnormal line-search exits depend on the numerical stack. A rounded objective value counts neither attraction basins nor frame components. | The successor at `383ddc216` records the solver status, both component distances and rounded objective histogram independently. All 512 endpoints meet the recorded tolerances on the pinned stack. |
| Codex and Neon | Rounding an optimizer direction before exact evaluation tests a different direction. | The successor converts each binary64 coordinate to an exact dyadic rational for threshold adjudication. The perturbed witness falls strictly below 88. The unchanged witness crosses the planted threshold 87. |
| Neon | The original Hessian and four-form mutation controls cover one witness and one sign. | The successor verifies sign conjugacy for the two witness Hessians. Each of seven individual sign reversals leaves 24 nonzero residual coefficients in each polynomial decomposition. |
| Codex and Neon | A four-index type annotation fails the type checker at the reviewed commit. | `868b091ff` types the four-form lookup. The pinned type checker accepts the source. |
| Neon | The evidence has no entry in the documentation map or the replay registry. | `c08a1d95c` binds the exact and numerical claims. `94cfe4f26` registers the endpoint and fourth-moment replays. |

The fourth-moment transfer at `60790773b` postdates the paired review. A separate source check follows the signed doubling rule, the 105 transfer recurrences and the fifth-moment tail bound. An exploratory second implementation outside this tree, receipted with its producer digest as run `24d7120192687e36` of the workspace run ledger, computes the nine Gaussian numerators through dimension 256 using explicit representatives of the row spaces and direct Cayley-Dickson signs. It reproduces all nine values. Removing transposes changes eight. The retained cross-check is the gate `core-cd-gram-wick-transfer`, which compares all 105 word totals at d = 4 with the direct index enumerator.

## Round at `9af300f1d`

The T3 round reads the head `9af300f1d`, after the merge of `origin/main` and the section relating the certificate to the four-block proof. Codex (`gpt-6.2-sol`, high) and Neon (`gemini-4-neon-high`) read one brief. The Neon run script exits 5 on a changed tree: other sessions' worktree additions wrote branch-tracking entries to the shared git config and new `config.worktree` files, and the work tree under review stayed unchanged, so the report stands. Both pass the coefficient identity, the equality families, the placement of both witnesses on them, the Wick transfer and the merge as sound; Neon re-derives the identity by Lagrange's identity and the fourth-moment limit 2216/155 by hand.

| Finding | Reader | Disposition |
|---|---|---|
| `search.json` and `endpoints.json` hold floats, and the runner-image ledger neither binds nor exempts them; `tests (core)` fails on it. | Neon; CI | Fixed: an exemption for each names the check its gate performs and the BLAS bits it tolerates. |
| `docs/evidence/a5-quartic-maximum` has no row in the A_5 findings ledger; `tests (core)` fails on it. | CI | Fixed: A5-756 states the bound, the equality families and the falsifier. |
| The endpoint audit adjudicates the normalized, rounded vector, not the optimizer's own. | Codex | Fixed: the audit reads `result.x`, the quotient being scale invariant; `tests/test_a5_quartic_endpoints.py` requires the audited vector to equal the optimizer's unnormalized one, which the earlier normalization violates by construction, and plants an exact crossing that the caller must stop; CI on the fixed head runs it. |
| `ci/check_quartic_search.py` ignores the retained exact fields. | both | Fixed: the tangent-Hessian spectrum, the frame tangent dimension and the two exact controls must equal the fresh run, and the gradient control must stay below 1e-6 in both. |
| The endpoint receipt check bounds no gradient and leaves an overshoot's objective untied to its dyadic direction. | Neon | Fixed: the largest tangent gradient must stay below 1e-5, the search's own tolerance, and each overshoot's objective must match the binary64 quotient of its direction within 1e-9. |
| The four producers sit outside the lint and type lists of `ci/pr_checks.sh`. | Neon | Fixed: all four join both lists. |
| The fourth-moment README infers Marchenko-Pastur convergence from a vanishing fraction above 4. | Codex | Fixed: a correction in `cd-left-gram-spectrum/README.md` cites the Wick limit and the five-point counterexample with moments 1, 2, 5 and 2216/155. |
| The record has no index row, and the second implementation has no replay locator. | both | Fixed: the index row, and the paragraph above names the run receipt of that implementation and the gate that replays the in-tree comparison. |
| `a5-sharp-quartic-gram-bound` and `cd-left-gram-fourth-moment` assert statements over every real x or every d under the class of a finite certificate, and the first lacks related claims. | Neon | Fixed: both are mathematical claims with a repository-written proof whose exact fact the gate re-derives, and the first relates to the three alternativity claims. |
| `quartic_identity.py` writes the count 84 as a literal. | Neon | Boundary: line 90 requires degree 2 on each of the 21 pairs in both calls, so the literal equals the count; `identity.json` keeps its bytes. |

`endpoints.json` stays the retained output of the earlier audit: its overshoot list is empty, so the change of audited vector alters no retained field, and the receipt check accepts it under the tightened rules. Both readers propose an XOR-blocked sum-of-squares certificate for the bound 344 at d = 64, refuted by any nonzero integer vector above 344 or by exact infeasibility of the blocked coefficient system. Neon adds, and an exact determinant confirms, that the Hankel condition of (4 - λ) dν caps m_5 at 5520797/120125 for every law on [0, 4] with the known four moments, so a limit m_5 above that cap forces mass past 4.

## Hosted round at `515ccf334`

| Finding | Disposition |
|---|---|
| `quartic_identity.py` squares the 528 Gram entries of tr((LᵀL)²) in a serial loop, against the root `AGENTS.md` rule that independent CPU-bound items run through `parallel.py`. | Fixed: `gram_square` computes one doubled squared entry per worker and returns its term dictionary, since python-flint 0.9.0 polynomials do not pickle; `quartic` sums the dictionaries back in the ring. A spawned two-worker check matched the serial polynomial exactly on the pairs (0, 0), (1, 7) and (5, 30). The smaller sums in `deficits` (21 to 84 terms) stay serial. The `types` check then caught the one external caller, `quartic_endpoints.py`, whose sign-mutation control computed the target inside each of seven workers; it now computes the target once in the parent, and `mutated_deficits` returns each mutated pair as term dictionaries (a spawned worker matched the direct computation for minor 1247, 969 terms in each form). |
