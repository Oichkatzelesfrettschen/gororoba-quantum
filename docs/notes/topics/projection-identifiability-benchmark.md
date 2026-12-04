# Held-Out Projection Identifiability Benchmark and A_5 Transverse Perturbations

This note documents the exact rational benchmark in
[scripts/projection_identifiability_benchmark.py](../../../scripts/projection_identifiability_benchmark.py)
(tested by [tests/scripts/test_projection_identifiability_benchmark.py](../../../tests/scripts/test_projection_identifiability_benchmark.py)),
the exact first-order transverse perturbation ranks on the retained 32D zero-divisor path in `A_5`, and the short
collider-physics motivation that frames observational distinguishability.

**Scope boundary**: The benchmark tests inference from incomplete observations; it does not fit or validate any 5D
collider model, and `A_5` provides a method to reason about what an observation can distinguish, not a map from its
basis vectors to physical spacetime coordinates.

Tags: [E] verified in exact rational arithmetic (`Fraction` / `python-flint`); [P] primary-source citation; [I] structural boundary.

## 1. Short physics motivation and collider dataset separation [P][I]

A point is zero-dimensional even when it sits inside a line or a five-dimensional space. Left and right are two
senses along one axis, not two axes. Establishing a new axis requires an observable change that moving along existing
directions, shifting existing parameters, changing geometry, or introducing ordinary particle states cannot reproduce.

Collider claims about a fifth spacetime dimension illustrate why dataset labeling and observational identifiability
must stay strictly separate:

| Record | Dataset & energy | Role | Status |
|---|---|---|---|
| CMS-EXO-21-010 (`arXiv:2206.09997`, *JHEP* 07 (2023) 161) | Run 2 (2016-2018), `138 fb^-1`, `13 TeV` | Original narrow-mediator 4-jet search | Observed 2 events near `8 TeV` (`3.9` local / `1.6` global s.d.) and a `3.6 TeV` feature |
| CMS-EXO-24-038 ([arXiv:2507.17884v2](../papers/2507.17884.md)) | **Same** Run 2 `138 fb^-1`, `13 TeV` | Broad-mediator reinterpretation (`1.5%-10%` width) of the Run 2 sample | **Reuses Run 2 (not replication)**: `8.6 TeV` `3.9 (1.6)` to `3.6 (1.4)` s.d.; `3.6 TeV` up to `3.9 (2.2)` s.d. |
| Le Yaouanc & Richard ([arXiv:2610.31458v4](../papers/2610.31458.md)) | **Same** Run 2 excesses | Theoretical 5D RS multi-brane KK hypothesis | **Interpretation, not replication or observation** |
| CMS-PAS-EXO-25-004 (external ref via `2610.31458v4`; CERN CDS [2947130](https://cds.cern.ch/record/2947130)) | **Separate** partial Run 3 sample (`~90 fb^-1`, `13.6 TeV`) | Independent search for paired dijet resonances (not filed locally) | Reported no additional events near the original `8 TeV` feature |

Even the fifth spacetime direction remains unestablished by current collider data; any argument for a sixth or seventh
coordinate would require effects irreducible to a five-dimensional model's existing parameters and ordinary particle
states.

## 2. Exact A_5 transverse kernel-to-cokernel perturbation map [E]

On the retained 32D zero-divisor path of [RANK_STRATUM_TOPOLOGY.md](../../../gororoba_quantum/RANK_STRATUM_TOPOLOGY.md),

```text
a(t) = e_1 + (t - 1)^2 e_10 + (t (3 - t) / 2) e_18 - (t (t - 1) / 2) e_25,
```

each perturbation `v` induces a linear map from `ker L_{a(t)}` into `coker L_{a(t)}` given in bases `K` (for `ker L_x`)
and `C` (for `ker L_x^T = (coker L_x)^*`) by `v |-> C^T L_v K`. Evaluating this map across all pure-coordinate
perturbations `e_1..e_31` in exact rational arithmetic gives basis-independent ranks (verified invariant under
explicit `GL_k(Z)` changes of basis on `ker` and `coker`):

| Point on `a(t)` | `nullity = dim ker L_x` | Pure-coordinate rank (`e_1..e_31`) | Doubly-pure rank (`i != 0, 16`) | Full 32D rank (`e_0..e_31`) | Path tangent `a'(t)` response |
|---|---:|---:|---:|---:|---|
| `t = 5/2` (generic) | 4 | **3** | 2 | 4 | **Zero** (moves within fixed-rank-28 family) |
| `t = 0` | 8 | **7** | 6 | 8 | Nonzero |
| `t = 1` | 12 | **9** | 8 | 10 | Nonzero |
| `t = 2` | 16 | **19** | 18 | 20 | Nonzero |

Key structural facts [E][I]:

1. **What the counts measure and why `e_0` and `e_16` each add `+1`**: The ranks `3`, `7`, `9`, and `19` count
   **distinguishable first-order algebraic perturbations** in `Hom(ker L_x, coker L_x)` under pure coordinates
   `e_1..e_31`, not spatial axes and not the dimensions of the rank strata. Because every zero divisor `x` is doubly
   pure (`x_0 = x_16 = 0`), `L_x` is skew (`K = C`), so every pure compression `K^T L_{e_i} K` (`i >= 1`) is skew while
   `K^T L_{e_0} K = K^T K` is symmetric positive-definite (invertible Gram matrix), adding `+1`. Moreover,
   `J_K = (K^T K)^{-1} K^T L_{e_16} K` is a complex structure (`J_K^2 = -I_k`) splitting
   `so(k) = u(k/2) (+) m` into commuting and anticommuting parts: all 30 doubly pure perturbations anticommute with
   `L_{e_16}` and land in `m`, while `L_{e_16}` lies in the center `R J_K <= u(k/2)`, adding exact `+1` universally
   (at `t = 5/2`, `k = 4`, `dim m = 2` saturates the ceiling `rk_dp <= 2`, `rk_pure <= 3 < 6 = dim so(4)`).
2. **Basis independence**: Replacing `K -> K M_K` and `C -> C M_C` with unimodular `M_K, M_C in SL_k(Z) <= GL_k(Z)`
   (`det = +1`) conjugates every projected matrix by invertible factors (`M_C^T P_i M_K`), leaving the rank strictly
   invariant.
3. **First-order blindness vs. range rank drop and second-order Schur splitting**: Along `a(t)`, the 4D kernel
   `W = ker L_{a(5/2)}` is annihilated identically by `L_{a'(5/2)}` and `L_{a''(5/2)}` (zero Schur response on `W` to
   all orders), while the jumps to nullity `8, 12, 16` at `t = 0, 1, 2` occur via rank drops on the complementary 28D
   range `W^perp`. Genuine second-order Schur activation appears off `a(t)`: at `t = 5/2`, `v = e_3` has zero
   first-order compression `S_1(e_3) = 0` yet collapses nullity `4 -> 0` at `s = 1/10`; at `t = 0` (`e_1 + e_10`,
   nullity 8), `v in {e_3, e_3 + e_27, e_3 + e_12}` all satisfy `S_1(v) = 0` while splitting second-order perturbed
   nullities cleanly into `0`, `4`, and `8` (`rank S_2 = 8, 4, 0`).

## 3. Benchmark specification and grading contract [E]

[scripts/projection_identifiability_benchmark.py](../../../scripts/projection_identifiability_benchmark.py) verifies
five exact-rational benchmark families under one strict dual-axis grading rule:

1. **Row-span identifiability criterion and its exact scope (never grade hidden-object recovery when only the held-out
   prediction is identifiable)**: Given stacked observed projection matrices `P_obs` and a held-out view `P_test`
   over labeled points, `P_test` is uniquely determined if and only if every row of `P_test` lies in `rowspan(P_obs)`
   (`rank([P_obs; P_test]) == rank(P_obs)` over `Q`). Even when `rank(P_obs) < d` (so the hidden object `X` is not
   recoverable), a held-out view in `rowspan(P_obs)` is graded strictly on exact prediction `P_test X`. **Scope**:
   this row-span criterion is exact for **unconstrained coordinates with known, labeled linear projections**; extra
   constraints (such as positivity, fixed norm, integrality, sparsity, or known algebraic structure) can make a
   held-out prediction unique even when the unconstrained linear row-span test fails.
2. **Unidentifiable views require two exact witnesses that disagree on the actual held-out view**: When any row of
   `P_test` lies outside `rowspan(P_obs)`, the grader requires `"identifiable": false` and two distinct witnesses
   `X^(1) != X^(2)` producing identical observed views (`P_obs X^(1) == P_obs X^(2)`) that **disagree on `P_test`
   itself** (`P_test X^(1) != P_test X^(2)`), not merely on some other unrelated view.
3. **4D skew-segment crossing control**: Segment `A` at `w = 1` and Segment `B` at `w = 0` cross in `(x, y, z)` at
   `(0, 0, 0)`, matching a coplanar intersecting witness in `(x, y, z)`, while the `(x, y, w)` view exposes the
   `Delta w = 1` gap.
4. **Genuine 5D affine-rank-5 gate**: Both 5D polytope witnesses are verified to have exact affine rank `5` over `Q`;
   zero-padded 4D fixtures (affine rank `4`) fail the gate explicitly.
5. **32D/64D Cayley-Dickson fixtures**:
   - **Scalar twists `B_t`** (`t = 1, 2, -1` on `e_1 + e_26`, `e_1 + e_10`, `e_1 + e_18`): exact left and right
     kernels are identical across `t` (`A5-684`), so the shared kernel graph does not distinguish them. Grading
     separates recovery into **two distinct checks**: (a) the calibrated Gram ratio
     `||e_1 *_t e_2||^2 / ||e_1 *_t e_0||^2 = t^2` (`A5-729`) distinguishes `|t|` (`t = 1` vs `t = 2`) while staying
     identical for `t = +1` and `t = -1`; and (b) the signed product `e_1 *_t e_2 = t e_3` distinguishes `t` from `-t`.
   - **Retained 32D transverse perturbation ranks**: exact verification of ranks `3, 7, 9, 19`, basis independence,
     and tangent vanishing at `t = 5/2`.
   - **64D chingon held-out product & rank**: exact held-out product `e_33 * e_19 = -e_50` (cross-checked by an
     independent recursive Cayley-Dickson doubling oracle), exact 64D nullity `16` for `e_1 + e_10`, and witnessed
     external-frame `Z_2` upper-half sign non-identifiability (`w_+ = e_1 + e_33` vs `w_- = e_1 - e_33` sharing `P_lower`
     while separated by `<e_33, x>`; `sigma` is verified as an exact algebra automorphism on all 4,096 basis pairs).
   - **Scope-boundary and second-order controls (Family 6)**: exact positivity-constrained uniqueness where
     unconstrained row-span fails (`P_obs = [[1,1,0],[0,1,1]]`, `X >= 0`), unlabeled-point correspondence ambiguity
     where full-rank labeled row-span succeeds, and the second-order `A_5` Schur/Kuranishi trichotomy at `e_1 + e_10`.
6. **Correctness separated from Originality**: `grade_submission` outputs `correctness_axis` (`score in {0, 1}`) and
   `originality_axis` (`affects_correctness: false`) independently; a high originality score never rescues a wrong
   identifiability classification or prediction.

### Solver-facing export and separately held key [E]

`--export-prompts PATH` writes the benchmark items a solver may see, and `--export-key PATH` writes the grading key for
the same items. `--grade SUBMISSION --key KEYPATH` grades a submission with `grade_submission` and
`grade_bt_twist_submission`. The key is held outside this repository (owner decision of 2026-12-03); the code takes it as a path argument and
no export enters the repository.

- A prompt item holds a neutral item id, the family label, the observed projection and views, the held-out projection and
  the question. The key holds the verdict, the reference prediction or witnesses and the matrices the graders read.
- The two files carry a schema string and the sha256 of each other's sorted item-id list, and the key carries the sha256
  of the canonical prompt items; `check_pair` refuses a pair whose ids or prompt content differ, and a submission carries
  the digest of the item list it answers.
- Exported: the 4D and 5D projection items, the 64D external-frame item and the 32D scalar-twist item (six items).
  Left out: the transverse perturbation ranks (family 4), the 64D held-out product and nullity (family 5 apart from its
  frame item) and the scope-boundary controls (family 6), because no existing grading rule scores them.
- The prompt file hides the answers; the script source holds every fixture, so a solver that reads this repository
  is not blinded.
- `find_prompt_leaks` is the rejecting control: tests plant a predicted view, a verdict boolean and twist values in a prompt
  and require a report for each.

## Cross-references

- Burgundy-team review record: [projection-identifiability-benchmark/README.md](../../archive/reviews/projection-identifiability-benchmark/README.md)
