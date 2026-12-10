# Pathion quartic evidence review

The numerical and exact reviews examine commit `91bf7bddd`. Both reviewers independently recover the coefficient identity and its two real equality families. The reviews classify the change as T3 for hard numerics. The source revision and the checked follow-ups below fix the scope of each finding.

| Reader | Finding | Disposition and check |
|---|---|---|
| Codex and Neon | The retained five abnormal line-search exits depend on the numerical stack. A rounded objective value counts neither attraction basins nor frame components. | The successor at `383ddc216` records the solver status, both component distances and rounded objective histogram independently. All 512 endpoints meet the recorded tolerances on the pinned stack. |
| Codex and Neon | Rounding an optimizer direction before exact evaluation tests a different direction. | The successor converts each binary64 coordinate to an exact dyadic rational for threshold adjudication. The perturbed witness falls strictly below 88. The unchanged witness crosses the planted threshold 87. |
| Neon | The original Hessian and four-form mutation controls cover one witness and one sign. | The successor verifies sign conjugacy for the two witness Hessians. Each of seven individual sign reversals leaves 24 nonzero residual coefficients in each polynomial decomposition. |
| Codex and Neon | A four-index type annotation fails the type checker at the reviewed commit. | `868b091ff` types the four-form lookup. The pinned type checker accepts the source. |
| Neon | The evidence has no entry in the documentation map or the replay registry. | `c08a1d95c` binds the exact and numerical claims. `94cfe4f26` registers the endpoint and fourth-moment replays. |

The fourth-moment transfer at `60790773b` postdates the paired review. A separate source check follows the signed doubling rule, the 105 transfer recurrences and the fifth-moment tail bound. A second implementation computes the nine Gaussian numerators through dimension 256 using explicit representatives of the row spaces and direct Cayley-Dickson signs. It reproduces all nine values. Removing transposes changes eight.

The Advisor and hosted rounds remain pending.
