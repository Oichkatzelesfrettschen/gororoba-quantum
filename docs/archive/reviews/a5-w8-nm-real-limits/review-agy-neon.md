# Review: gororoba-quantum draft PR 1133 (`W8 -> N-` two-sided real limits, A5-741)

Reviewed commit: `66342a975` (`a5-w8-nm-real-limits`, clean).
Checks run on `laptop-wsl` (`~/venvs/iqm-pin/bin/python`, Singular 4.4.1):
- `--self-test` (normal and `-O`): `PASS` (**computed**).
- `--check`: `w8_nm_real_limits: record reproduced ; predictions held` (**computed**).
- `pytest tests/test_a5_w8_nm_real_limits.py`: `2 passed in 0.21s` (**computed**).
- Scratch verification `~/scratch/review-1133/check_conjectures.py`: frame/Schur premises, `C_20 n C_30` decomposition, and 7 tangent-in-`span(s1,s2,s6)` arcs (**computed**).

---

## 1. Findings ranked by consequence

### High: Gaps and misstatements in Claim 6 (identification `Gamma_0 = Proj F(I) = V_+(K) = C_20 u C_30`)
Claim 6's core mathematical route is valid in characteristic 0 (**proved** modulo the fixes below), but [README.md](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/README.md#L75-L90) has three defects that block promoting A5-741 to `proved`:

1. **Wrong kernel and missing frame map in Step 1** ([README.md:76](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/README.md#L76)): states `"The bordered kernel of C_z is the image of ker W(z) under the regular injective map y -> (-B^-1 X y, y)"`.
   - `y -> (-B^-1 X y, y)` maps `ker W(z)` (dimension 5) onto `ker T_z`, and `F` maps `ker T_z` onto `ker C_z` (the 5-dimensional holomorphic kernel), not the 4-dimensional bordered kernel `ker L_a = ker C_z meet z^perp`.
   - The Schur-form sign `W = det(B) D + X^T adj(B) X` is correct for skew `T = [[B, X], [-X^T, D]]` (**proved**), and Singular confirms `det(F) = 64 != 0`, `X(z_0) = 0`, `D(z_0) = 0`, `det(B(z_0)) = 1024 != 0` (**computed**).
2. **Missing bridge from `W8` to the rank-10 locus between Claim 4/5 and Step 2/3** ([README.md:48-49](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/README.md#L48-L49), [README.md:83-84](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/README.md#L83-L84)): `Gamma` is defined over `W = W8` (`s8 != 0`), then switched to the full rank-10 locus `V(J_W8) \ V(I)` (which includes `Iso`) without stating why both graphs share the same closure.
   - Missing 1-sentence premise: `J_W8` is prime (so `V(J_W8)` is irreducible), `s8` does not lie in `J_W8`, and `z -> ker W(z)` is regular on the entire rank-10 locus `U \ V(I)` (`U = {det(B) != 0}`); hence `W8 cap U` is dense open in `U \ V(I)` and both graphs have the same Zariski closure (**proved**).
3. **Missing local-Nakayama premise in Step 3** ([README.md:88-89](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/README.md#L88-L89)): `"The fiber does not depend on the generating set. The 24 selected Pfaffians and the 126 give the same fiber, embedded by a linear map."`
   - Eisenbud-Harris Prop. IV-22 / Thm. IV-23 applies to generators of the same ideal. The 24 selected Pfaffians generate the same ideal `I` as the 126 **in the local ring `O_{X, 0}`** (not globally on `V(J_W8)`), via Nakayama's lemma from [map-wm-qi.log:9-14](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-induced-slice-map/map-wm-qi.log#L9-L14) (`pfaffian_inhomogeneous` empty, `pfaffian_max_weight = 10`, `TR` weight `> 10`, and `u0(0) = -64 != 0` a unit in `O_{X, 0}`), and blowup commutes with localization at `z_0`. Because each of the 126 Pfaffians is a `Q(i)`-linear combination of the 24 modulo `m I`, the projection `P^125 - -> P^23` restricts to a linear isomorphism `Gamma_0 -> V_+(K)` (**proved**).
   - Note also: unlike `Iso -> N-` (A5-731, A5-733), `W8 -> N-` relies on Singular's reduction in `map-wm-qi.sing` with no independent exported cofactor certificate.

### Medium: Code and test gaps
1. **Unchecked `limits` completeness and dead tuple slot in `verdicts()`** ([w8_nm_real_limits.py:340-361](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/w8_nm_real_limits.py#L340-L361)): `for limit in record["limits"]` never checks that all four expected `(arc, perturbed)` entries are present (an empty `limits: []` passes `verdicts()`); the middle element of `expected` (`0`/`None`) is unused.
2. **Incomplete `slice_binding()` check** ([w8_nm_real_limits.py:74](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/w8_nm_real_limits.py#L74), [w8_nm_real_limits.py:157-164](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/w8_nm_real_limits.py#L157-L164)): `C_ENTRY` checks only `C[a,b]` and counts lines; it does not check that `(a, b)` are 105 distinct upper-triangular pairs or that the right-hand assignment is `C[b,a]=-C[a,b];`.
3. **Missing `b-tangent` in unit test** ([test_a5_w8_nm_real_limits.py:36](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/tests/test_a5_w8_nm_real_limits.py#L36)): tests `("a", "b", "iso")` against `J_W8` and `s8`, omitting `"b-tangent"`.
4. **Redundant `minAssGTZ(K)` work** ([w8_nm_real_limits.py:227](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/w8_nm_real_limits.py#L227)): `limit_script()` runs `minAssGTZ(K)` (~32 s) four separate times instead of once.

### Low: Documentation and citation precision
1. **Claim 2 dimension citation** ([README.md:30-31](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/README.md#L30-L31)): cites `germ_before` and `component` of [map-wm-qi.log:6-7](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-induced-slice-map/map-wm-qi.log#L6-L7) for `"a prime of dimension 6"`, where the log prints `7 2 3` and `7 2 1` because `map-wm-qi.sing` includes the 10th variable `v`. Cite [relations-wm-qi.log:1-2](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-induced-slice-map/relations-wm-qi.log#L1-L2) (`6 2 3`, `6 2 1`) and A5-421 (`weight_slice_fiber_relations.py`) for the derivation from the global `W8` closure ideal (hardcoded at [map-wm-qi.sing:226](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-induced-slice-map/map-wm-qi.sing#L226)).
2. **Claim 5 notation slip** ([README.md:62](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/README.md#L62)): `"with ker L along it tending to P"` should read `P meet z_0^perp` (`P` is the 5-plane limit of `ker C_z` from line 49).
3. **Docstring drift** ([w8_nm_real_limits.py:1](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/w8_nm_real_limits.py#L1) says `"two rejecting arcs"` for 3; [w8_nm_real_limits.py:372](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/w8_nm_real_limits.py#L372) says `"four mutated records"` for 6).
4. **Prediction timing wording** ([README.md:107](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/README.md#L107)): says `predictions.md` was committed before the first recorded run; [predictions.md:18-43](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/predictions.md#L18-L43) candidly discloses that all four sections came from exploratory scratch runs and three sections were added after the first recorded run.

---

## 2. Claim-by-claim verdict (Claims 1–9)

| # | Verdict | Evidence class & basis |
|---|---|---|
| 1 | **Confirmed** | **Computed**: `--check` reproduces `c_entries=105, c_entries_differ=0, tangent_rank=6, joint_rank=15` ([result.json:286-291](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/result.json#L286-L291)). Minor hardening gap in `slice_binding()` noted above. |
| 2 | **Confirmed** | **Computed**: [relations-wm-qi.log:1-3](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-induced-slice-map/relations-wm-qi.log#L1-L3), [map-wm-qi.sing:226](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-induced-slice-map/map-wm-qi.sing#L226), A5-475, A5-731, A5-733. Citation nit on `dim=7` in `map-wm-qi.log` noted above. |
| 3 | **Confirmed** | **Proved** (via A5-366): [a5-strata-regularity/result.json:43-180](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-strata-regularity/result.json#L43-L180) lists 5 nullity-8 representatives; only `W8` (`["W8"]`) and `Iso` (`["W8","Iso"]`) contain `W8`. |
| 4 | **Confirmed** | **Proved**: A5-415 (`G_2(C) x C^*` equivariance + holomorphic IFT at transverse slice, rank `6+9=15`), A5-366 (`G_2(C) x C^*`-invariance of `W8`), A5-411 (`ker C_z = ker L_a + C z`). No gap. |
| 5 | **Confirmed** | **Proved**: complex constructibility of the graph on the rank-10 `W8` locus, Mumford Red Book I.10 Cor. 1 (Euclidean = Zariski closure), real semialgebraicity in `(Re z, Im z)` (A5-411), Basu-Roy Thm. 1 (curve selection). Minor `P` vs `P meet z_0^perp` slip at line 62. |
| 6 | **Conditional** | **Proved** mathematically once the 3 defects in Section 1 (Step 1 kernel/frame, `W8` -> rank-10 density bridge, Step 3 local Nakayama premise) are fixed; Step 2's `omega ^ omega` Pluecker identity is exact in char `!= 2`. |
| 7 | **Confirmed** | **Computed**: `--check` reproduces [result.json:2-185](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/result.json#L2-L185) byte-for-byte; `pytest` passes. |
| 8 | **Confirmed** | **Computed**: `--check` reproduces [result.json:198-283](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/result.json#L198-L283) byte-for-byte. |
| 9 | **Confirmed** | Status `survives` is appropriate now; after fixing the three Claim 6 sentences in `README.md` (and tightening `verdicts()`), the row has no remaining mathematical blocker for `proved` (given A5-366, A5-411, A5-415, A5-421, A5-447, A5-475). |

---

## 3. Scope honesty and `ci/gates.json`

- **Scope sentence** ([README.md:147-155](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/README.md#L147-L155)): **honest**. One basepoint (`N-`, transported along the orbit by A5-415), `N+` deferred to a retained `chi_8` check (A5-734 covers the basepoint only), and two arcs exhibiting two points of `Gamma_0` (`C_20 \ C_30` and `C_20 n C_30`; neither exhibits `C_30 \ C_20`, which is worth adding as a control).
- **`ci/gates.json`** ([ci/gates.json:6737-6751](file:///home/eirikr/worktrees/gororoba-quantum/a5-w8-nm-real-limits/ci/gates.json#L6737-L6751)): clean. `core-a5-w8-nm-real-limits` exits `77` when `GOROROBA_SINGULAR_REQUIRED != 1`, and `core-a5-w8-nm-real-limits-self-test` runs `--self-test` under both normal and `-O` modes with `-B -W error`.

---

## 4. Conjectures tested and proposed

1. **Does every W8 arc with tangent in `span(s1, s2, s6)` reach `C_20 n C_30`?**
   - **Falsified (computed)**: on `laptop-wsl`, the W8 arc `s(r) = (r, (3/2)r - 11r^2, r^2, 0, 3r^2, -5r - (51/4)r^2 + 77r^3, 0, 7r^3, 5r^2)` (from A5-475's weight `(1,2,0,0,1,2)` family) has tangent `(1, 3/2, 0, 0, 0, -5, 0, 0, 0) in span(s1, s2, s6)`, satisfies `J_W8 = 0` with `s8 = 7r^3`, has Pfaffian order `4`, and lands on **`C_30 \ C_20`** (`K=0`, `P_20=26` nonzero, `P_30=0`).
2. **Dimension and structure of `C_20 n C_30`**:
   - **Computed**: in `Q(i)[y(1..24)]`, `std(P_20 + P_30)` has affine dimension 5 (**projective dimension 4**, codimension 1 in both fivefolds), degree **10**, and a **unique minimal prime** (`INT_PRIMES=1`, `dim=6` in `(t,y)`, `mult=10`), so `C_20 n C_30` is an irreducible fourfold of degree 10.
3. **Does the first nonzero ten-Pfaffian order stratify `Gamma_0`?**
   - **Falsified (computed)**: reparametrization `r -> r^m` scales order without moving the limit, and even among smooth arcs (`ord_r(s) = 1`) tangent to `span(s1, s2, s6)`:
     - `ord = 3`: `c_r2_s3_s8`, `c_r2_s5`, `c_r2_s8_only` all reach `C_20 n C_30`;
     - `ord = 4`: `b` reaches `C_20 n C_30`, while `c_a5_475_p30` reaches `C_30 \ C_20`;
     - `ord = 5`: `c_r4_s8` reaches `C_20 n C_30`.
   - **Refined hypothesis**: the **minimum** Pfaffian order over smooth W8 arcs reaching a point `p in Gamma_0` is `2` on a dense open of `C_20`, `3` on a dense open of `C_20 n C_30`, and `4` on `C_30 \ C_20`.
   - **Falsifier & cheapest test**: evaluate a generic `O(r^2)`-perturbed arc in `V(J_W8)` with tangent in `span(s1, s2, s6)` (nonvanishing `s3, s5, s8, s9` at `r^2`) in Singular (< 5 s); if any `ord = 3` arc gives `P_20 != 0`, `C_30 \ C_20` is already reached at order 3.
