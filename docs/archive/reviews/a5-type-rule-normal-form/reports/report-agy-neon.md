# Red-Team Report: gororoba-quantum PR 1056 (`a5-type-rule-normal-form`, `ba57ec7a6`)

All computations ran read-only on `the compute workstation` in `WORKTREE` (`ba57ec7a6`, clean) with `$HOME/venvs/iqm-pin/bin/python` (Python 3.14.9) and Singular 4.4.1; scratch scripts live under `SCRATCH/pr1056-redteam/`.

---

## 1. Findings Ranked by Consequence

### High — False "whole plane" claim: falsified at $\alpha = \pm k \in \langle 1, k \rangle$ (Claim 3)
- **Locations**: `docs/evidence/a5-nullity-transitions/README.md:260-263` ("so it holds on the whole plane"), `docs/evidence/a5-exceptional-fibers/ledger.tsv:656` (A5-682: "on alpha in <1, k> the commutant has dimension at least 4"), `docs/notes/topics/a5-exceptional-fiber-status.md:208`, PR body ("dimension at least 4 holds on the whole plane").
- **Falsifier (`computed`)**: $\alpha = \pm k$ lie on $\langle 1, k \rangle$ and satisfy $\alpha^2 = -1$ (Theorem 14.6, Case 2 Subcase 1, $b = \pm i_4 a$, stratum $N^\pm$). Running `point_item` at `k = (0,0,0,1)` and `-k = (0,0,0,-1)` on `the compute workstation` gives:
  ```text
  k  : kernel=16 dim_a=4 comm=1 j_pres=False j_comm=False
  -k : kernel=16 dim_a=4 comm=1 j_pres=False j_comm=False
  ```
  The commutant is dimension **1** (scalars, matching A5-666), not $\ge 4$.
- **Fix**: Restrict the plane commutant statement to the Case-1 plane $\langle 1, k \rangle \setminus \{\pm k\}$ in README, A5-682, the status note, and the PR body.

### High — Both "open" upper bounds are actually proved for every Case-1 $\alpha$ (Claim 3 & route requested)
- **Locations**: `README.md:269-270`, `docs/design/a5-nullity-transitions-program.md:50`, PR body ("Residual risk").
- **Result (`proved` + `computed` over $\mathbb{Q}[a_0, a_1, a_2, a_3]$)**: No Case-1 exception exists either on or off $\langle 1, k \rangle$. Let $F(\alpha)$ be Singular's linear $32 \times 8$ syzygy frame (`generic`) and $D(\alpha) = |\alpha - k|^2 |\alpha + k|^2 = (a_0^2 + a_1^2 + a_2^2 + (a_3 - 1)^2)(a_0^2 + a_1^2 + a_2^2 + (a_3 + 1)^2)$.
  1. **Global basis on Case 1 (`proved`)**: Singular `factorize(det(F^T F))` gives $\det G(\alpha) = 256 \, D(\alpha)^2$, which vanishes over $\mathbb{R}^4$ **only at $\alpha = \pm k$** (outside Case 1). Thus $F(\alpha)$ spans $\ker L_{y(\alpha)}$ at every Case-1 $\alpha$ without invoking continuity or Zariski density.
  2. **Plane $\langle 1, k \rangle \setminus \{\pm k\}$ (`proved`)**: The plane syzygy frame `F_plane` is **constant** (independent of $a_0, a_3$) with $G = 2 I_8$ ($\det G = 256$). Since $\dim \ker L_{y(\alpha)} = 8$ on $\langle 1, k \rangle \setminus \{\pm k\}$, the kernel and the entire compression pencil are identical at every $\alpha \in \langle 1, k \rangle \setminus \{\pm k\}$ to $\alpha = 0$ (and $\alpha = 1$), where $\dim \operatorname{Comm} = 4$ (exact $\mathbb{H}$).
  3. **Off-plane $a_1^2 + a_2^2 > 0$, $\alpha^2 \neq -1$ (`proved`)**: Four compressions $C_w = G^{-1} F^T L_w F$ ($w \in \{5, 6, 8, 16\}$) force $\dim \operatorname{Comm}(\alpha) \le 2$ at every off-plane Case-1 $\alpha$. On the split $K = K_1 \oplus K_2$ (first 4 vs last 4 columns of $F$):
     - $C_{16} = \operatorname{diag}(J_0, J_0)$ and $C_8 = \operatorname{diag}(A_8, B_8(\alpha))$ are block-diagonal with $J_0^2 = A_8^2 = -I_4$ and $J_0 A_8 = -A_8 J_0$.
     - Exact identity over $\mathbb{Q}(a_0..a_3)$ (`verify_upper_bound.py`):
       $$C_8^2 + I_8 = \operatorname{diag}\!\left(0,\; \frac{4(a_1^2 + a_2^2)}{D(\alpha)} I_4\right).$$
       For $a_1^2 + a_2^2 > 0$, any $X$ commuting with $C_8$ commutes with $C_8^2 + I_8$, hence is block-diagonal $X = \operatorname{diag}(P, S)$ with $P \in \operatorname{Comm}_{\operatorname{End}(K_1)}(J_0, A_8) \cong \mathbb{H}_{\text{opp}}$ (dim 4).
     - $C_5 = \begin{pmatrix} 0 & U_5 \\ V_5 & 0 \end{pmatrix}$ and $C_6 = \begin{pmatrix} 0 & U_6 \\ V_6 & 0 \end{pmatrix}$ are block-off-diagonal with $\det(U_5) = (a_1^2 + a_2^2)^2 > 0$. Hence $[C_5, X] = 0$ uniquely determines $S = U_5^{-1} P U_5$, and $[C_6, X] = 0$ forces $[U_6 U_5^{-1}, P] = 0$.
     - Exact identity: $U_6 = (J_k|_{K_1}) U_5$, where $J_k|_{K_1} \in \mathbb{H}_{\text{opp}}$ satisfies $(J_k|_{K_1})^2 = -I_4$. The centralizer of a non-real element in $\mathbb{H}_{\text{opp}}$ is $\operatorname{span}\{I_4, J_k|_{K_1}\} \cong \mathbb{C}$ (dim 2).
     - Combined with Claim 1 ($I_8, J_k|_K \in \operatorname{Comm}$), $\operatorname{Comm}(\alpha) = \mathbb{C}$ at **every** Case-1 $\alpha \notin \langle 1, k \rangle$.
- **Cheapest decisive test (`computed`)**: `SCRATCH/pr1056-redteam/verify_upper_bound.py` checks all identities symbolically in SymPy over $\mathbb{Q}[a_0, a_1, a_2, a_3]$ in ~4 s (`ALL UPPER-BOUND PROOF IDENTITIES VERIFIED EXACTLY OVER Q[a0, a1, a2, a3]!`).

### Medium — Wrong citation for evenness of $\dim A$ (Claim 4)
- **Locations**: `README.md:267`, `ledger.tsv:657` (A5-683), `ledger.tsv:649` (A5-671), `docs/notes/topics/a5-exceptional-fiber-status.md:210`, PR body.
- **Defect (`proved` from arXiv `math/0511691`)**: All five locations cite **Lemma 9.9** for `dim A` being even. In Biss, Dugger, and Isaksen, **Lemma 9.9** states $\dim \operatorname{Ann}(a, b) \le 2^{n-1} - 2 + \dim(\operatorname{Ann}(a) \cap \operatorname{Ann}(b))$ and says nothing about parity. Evenness follows from **Lemma 9.6** ($\operatorname{Ann}(x)$ is a $\mathbb{C}_n$-vector space, so $\operatorname{Ann}(a) \cap \operatorname{Ann}(b)$ is a $\mathbb{C}_4$-vector space).
- **Fix**: Replace `Lemma 9.9` with `Lemma 9.6` for the evenness step (keep Lemma 9.9 only where the dimension bound is cited).

### Medium — Stale contradiction in `ledger.tsv` row A5-667 (Claim 2 / Claim 5)
- **Location**: `docs/evidence/a5-exceptional-fibers/ledger.tsv:646` (A5-667).
- **Defect**: A5-667 states "the points with a zero half and dim A = 0 remain open", contradicting A5-682 (`ledger.tsv:656`) and `README.md:256-260`, which close the zero-half points (`(a, 0)` and `(0, a)`).
- **Fix**: Remove "the points with a zero half" from A5-667's open clause.

### Medium — Unchecked `require` gaps in `scripts/a5_type_rule_normal_form.py` (Claims 1 & 5)
- **`scripts/a5_type_rule_normal_form.py:388-393`**: The `ZERO_FIRST_HALF` (`(0, a)`) branch checks `kernel`, `dim_a`, and `commutant`, then `continue`s without checking `row["j_preserves_kernel"]` or `row["j_commutes_with_all_31"]`. This leaves `README.md:260` ("J_k commuting" at `(0, a)`) without a `require`.
- **`scripts/a5_type_rule_normal_form.py:355-356`**: `validate()` checks `j @ j == -I` but omits `j.T == -j`. The equivalence between $F^T L_w J_k F + (J_k F)^T L_w F = 0$ and $[G^{-1} F^T L_w F, M] = 0$ (where $J_k F = F M$) requires $M^T G = -G M$, which needs $J_k^T = -J_k$, not $J_k^2 = -I$ alone. (`computed`: `(j.T == -j).all()` is `True`, so the math holds, but the script check is incomplete.)
- **`README.md:265` (Claim 4 boundary)**: The text states "the annihilators of a and b meet for alpha != 0 (Lemma 14.2)" and concludes "dim A = 4 on the plane", without noting the trivial $\alpha = 0$ case ($b = 0 \implies A = \ker L_a$, dim 4).

### Low — Workspace commit and PR-body rule violations
- **Commit-body wrap (`WORKSPACE/AGENTS.md:119`)**: Body lines exceed 72 columns in `ba57ec7a6` (88 chars) and `d17456cff` (138 chars).
- **PR body (`workspace/reference.md:262-269`)**:
  - Validation omits tool versions for Python, `python-flint`, and `sympy` (only `Singular 4.4.1` is versioned).
  - `Hosted pr.yml checks: read on the final head.` records neither a result nor `not run` with a reason.
  - Missing punctuation in the A5-671 bullet (`...is green) the parity theorem...`).
- **Tests and gates**: `ci/gates.json:4957-4980` properly sets `"requires": ["singular"]` and `"replays"`; `--check` and `--self-test` pass on `the compute workstation`. All 4 self-test controls genuinely fail on mutants, but neither `self_test()` nor `tests/gororoba_quantum/test_a5_type_rule_normal_form.py` exercises `commutant_item`, `common_kernel_item`, or `family_item` (P36).

---

## 2. Verdict on Each Claim

1. **Claim 1 ($J_k$ in commutant on Case 1, A5-682)**: **Proved** (and strengthened: $\det G = 256 |\alpha - k|^4 |\alpha + k|^4 > 0$ on all of Case 1, so $F$ is a global basis and no continuity step is needed; add `j.T == -j` and `(0, a)` `J_k` checks to `validate()`).
2. **Claim 2 (Normal-form moves & zero-half orbits)**: **Proved**. Common scaling and slotwise $\phi \in G_2$ are orthogonal automorphisms of $A_5$ conjugating the pencil; Proposition 12.1 + $G_2$ transitivity on orthonormal pairs in $\operatorname{Im}(\mathbb{O})$ + Theorem 14.6 (pp. 23–24) cover every $W_8$ point with $\dim A > 0$. Fix stale A5-667 text.
3. **Claim 3 (Commutant $\ge 4$ on $\langle 1, k \rangle$, $= 2$ generically off it)**: **Falsified as stated at $\alpha = \pm k$** (`comm = 1`, `kernel = 16`); **proved in stronger exact form** on Case 1: $\operatorname{Comm}(\alpha) = \mathbb{H}$ (dim 4) for every $\alpha \in \langle 1, k \rangle \setminus \{\pm k\}$, and $\operatorname{Comm}(\alpha) = \mathbb{C}$ (dim 2) for every Case-1 $\alpha \notin \langle 1, k \rangle$. Adjugate $P$ has no spurious $\det G = 0$ roots in Case 1.
4. **Claim 4 ($\dim A = 4$ on $\langle 1, k \rangle$, $2$ off it, A5-683)**: **Proved** (and holds for all $\alpha \in \mathbb{H}$, including $\alpha = 0$ and $\alpha^2 = -1$); fix the misattributed citation (`Lemma 9.6`, not `Lemma 9.9`).
5. **Claim 5 (README / ledger / `validate` alignment)**: **Partially failed** due to the unexcluded $\alpha = \pm k$ points, the Lemma 9.9 misattribution, the stale A5-667 clause, and the missing `require` for `J_k` at `(0, a)` and `j.T == -j`.

---

## 3. Proof Route for $\dim A = 0$ (Type R) (`hypothesis`)

When $\dim A = \dim(\ker L_p \cap \ker L_q) = 0$ at a $W_8$ point $y = (p, q)$, $\ker L_y$ meets neither $A_4 \times \{0\}$ nor $\{0\} \times A_4$, so it is the graph $\{(u, T u) : u \in V_1\}$ of a linear isomorphism $T : V_1 \to V_2$ between 8-dimensional subspaces of $A_4$. Two complementary routes separate the two regimes of Gap 8 (`docs/design/a5-nullity-transitions-program.md:86-88`):
1. **Both halves sedenion zero divisors with $p_1 p_2 / \|p_1 p_2\| \neq q_1 q_2 / \|q_1 q_2\|$**: By $G_2$ and scaling, fix $p = (t, kt)$ ($p_1 p_2 = k$) and rotate $q_1 q_2 / \|q_1 q_2\|$ into $\cos\theta\, k + \sin\theta\, i$ ($\theta \in (0, \pi]$); solve the $W_8$ nullity-8 condition on that reduced family and apply the same block-spectral / minimal-3-unit minor test (`C_w` commutant rank = 63) over the family's parameter ring.
2. **General $W_8 \cap \{\dim A = 0\}$ (including invertible halves)**: Decompose the real locus of $W_8 \cap \{\dim A = 0\}$ into connected/irreducible components; one exact type-R witness per component proves generic type R on each component by lower semicontinuity of the commutator-system rank (63), leaving only the codimension-$\ge 1$ rank-drop subvariety to test for real points.
