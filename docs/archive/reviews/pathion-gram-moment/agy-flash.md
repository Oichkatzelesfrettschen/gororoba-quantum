# Red-Team Review: gororoba-quantum PR 1059 (fb0a44751)

## Verdict: Admissible with Revisions
The mathematical formulation and hardware results are sound: unconditional Gram moments cleanly separate aligned and misaligned coset blocks without visibility division. However, the PR contains block-counting defects in documentation, diverged file digests at HEAD, missing telemetry in `summary`, and premature runtime ledger entries before retention.

---

## Claims Under Review

### Claim 1: Block restriction and nullity count
**Status: Justified (proved / computed).**
- *Mechanism:* For $a = e_i + t e_j$, $L_a$ maps $\{e_x, e_{x\oplus m}\}$ into $\{e_{x\oplus i}, e_{x\oplus j}\}$. Because $x \mapsto x \oplus i$ is a bijection, the 16 pairs partition both input and output spaces. In coordinates $(x, x\oplus m) \to (x\oplus i, x\oplus j)$, $M = D_i + t X D_j$. Each entry is $\pm 1$, so $\det M \in \{0, \pm 2\}$. A block has rank 1 if $\det M = 0$ and rank 2 if $\det M \neq 0$. Thus $\dim \ker(L_a) = \sum_x \dim \ker(M_x) = \#\{\det M = 0\}$.
- *Attack & checks:* Verified against `cd_core.left_mult_matrix_exact` for all 64 blocks across the 4 operands. Nullities are exactly 8, 12, 4, 0. No orientation or basis mismatch found.

### Claim 2: Moment circuit closed forms
**Status: Justified (proved / computed).**
- *Mechanism:* $U_0 = D_i$ and $U_1 = t X D_j$ are real orthogonal ($U_k^T U_k = I$). The selector LCU applies $B = M/2$ and $B^T = M^T / 2$. On $|\Phi^+\rangle$, $P(s_2=0, s_3=0) = \frac{1}{2}\mathrm{tr}((B^T B)^2) = \frac{1}{32}\mathrm{tr}(G^2)$. For aligned blocks, $G = M^T M$ has spectrum $\{4, 0\} \implies p_2 = 1/2$. For misaligned blocks, $G = 2 I \implies p_2 = 1/4$. For moment 1, $P(s_2=0) = \frac{1}{8}\mathrm{tr}(G) = 1/2$ unconditionally.
- *Attack & checks:* Verified Qiskit endianness: qubit 0 is DATA (lsb), qubit 2/3 are SELECTORS. Statevector simulation matches closed form to 12 decimal places.

### Claim 3: Depolarizing fixed-point null and visibility-free count
**Status: Partially Falsified / Qualified (proved / computed).**
- *Mechanism:* Under pure selector white noise $\mathcal{E}(\rho) = (1-p)\rho + p I/4$, $P(00) = 1/4$ is an exact fixed point because misaligned blocks produce a uniform distribution $P(00)=P(01)=P(10)=P(11)=1/4$.
- *Falsifier (Asymmetric Transmon Channels):* Physical transmon noise breaks the fixed point:
  1. *Readout relaxation:* $T_1$ decay during readout ($2.18\,\mu\text{s}$ on Kingston) creates asymmetry $\eta = \epsilon_{1\to 0} - \epsilon_{0\to 1} > 0$. For independent selectors, $P_{\mathrm{meas}}(00) \approx \frac{1}{4} + \frac{1}{4}(\eta_2 + \eta_3) + \frac{1}{4}\eta_2 \eta_3 \approx \frac{1}{4} + \frac{1}{2}\eta$.
  2. *Selector $T_1$ decay:* Decay $|1\rangle \to |0\rangle$ during gates shifts $P(00)$ upward.
  For typical readout asymmetry $\eta \approx 0.03$, the null shifts by $+0.015$. The integer count above $3/8 = 0.375$ is visibility-free *only* while upward relaxation bias remains strictly $< 3/8 - 1/4 = 0.125$.

### Claim 4: Preregistration and repository approval rules
**Status: Falsified on digest and record ordering (documented / measured).**
- *Falsifier 1 (Digest mismatch at HEAD):* Commit `fb0a44751` edited `pathion_gram_moment.py` (mypy annotations), changing its sha256 to `eeb77b1e...`. `PATHION_KERNEL_MAP_FINDINGS.md:472` cites `sha256 4b58d6c3`, which matches commit `882f78998`, but not HEAD.
- *Falsifier 2 (Premature claim citation):* `AGENTS.md` ("Records") requires: *"A retained run enters docs/state/research_state.json with a refreshed ledger or inventory in the change that retains it; the claim that interprets it is a later change"*. PR 1059 interprets `dc5lvouq4uuc73aagfr0` in findings before the run is retained or recorded in `research_state.json`.
- *Falsifier 3 (Premature runtime seed rows):* `docs/evidence/qrng_seeds/allocations.json:2359-2382` adds runtime seed rows whose schema description specifies addition *"in the change that retains the run"*.

### Claim 5: Preregistered rule adherence
**Status: Partially Falsified on reporting precision (measured).**
- *Falsifier 1 (Misaligned block count):* `PATHION_KERNEL_MAP_FINDINGS.md:489` and `CASE.md:47` report `"Misaligned null (36 blocks)"`. There are $64 - 24 = 40$ misaligned blocks (e10: 8, e18: 4, e26: 12, e17: 16). The numerical mean $0.2505$ and interval $[0.2464, 0.2547]$ were computed over all 40 blocks, but the text misstates the count as 36.
- *Falsifier 2 (Conflated spread definition):* FINDINGS.md reports `"block spread 0.029"`. $0.02866$ is the mean of the 14 individual replica spreads ($\mathbb{E}[\max - \min]$). The pooled block spread is $0.01806$ ($0.5024 - 0.4844$).
- *Falsifier 3 (Missing summary keys):* Rule 4 requires no first-moment block leaves $[0.45, 0.55]$. While true pooled ($[0.484, 0.502]$), `pathion_gram_moment.py:190-194` omitted `summary[f"{block.name}_p1"]`, leaving no block-level first-moment record in `collect.json:measured_statistics:summary`.

---

## Answers to Questions

### Integer Count vs. Retained Coset-Block Contrast
The Gram-moment integer count is superior in two operational dimensions:
1. *Circuits & Depth:* Requires only 2 to 3 routed CZ (4 qubits) vs. 1 to 20 routed CZ in `pathion_coset_block.py`.
2. *Visibility Independence:* Coset-block contrast $\hat{N} = (\sum c)/(2V)$ requires estimating visibility $V$ or applying readout correction. Gram moments provide an exact integer decision on every replica ($8, 12, 4, 0$ on 14/14) without postselection division or visibility calibration.
3. *Informative Blocks:* 10 of 32 blocks in the contrast map were algebraic identities ($N=4$ fixed by signs alone). In Gram moments, all 64 blocks are active, noise-exposed physical probes.

### Incomplete Retention Bookkeeping
Beyond the missing acquisition row in `docs/state/research_state.json`:
1. `results/live/qpu-job-inventory.json` lacks job `dc5lvouq4uuc73aagfr0`.
2. `results/live/qpu-job-retention-audit.json` lacks the job's balance and reservation audit.
3. `compare_submitted_circuits.py --append` and `ghost_calibrations.py --add` were not run.
4. `allocations.json` runtime seed entries were committed without the accompanying retention bundle.

### Conjectures for Next Observables
1. **Higher Gram Moments ($k \ge 3$):**
   - *Hypothesis:* For $k$ selector stages ($B, B^T, B, \dots$), $p_k = 1/2$ (aligned) and $(1/2)^k$ (misaligned). At $k=3$, contrast increases to $3/8 = 0.375$ (null at $0.125$).
   - *Falsifier:* Gate noise over 6–8 routed CZ depresses aligned signal below threshold $5/16 = 0.3125$.
   - *Cheapest Test:* Statevector simulation of 3-selector circuit on $e_1 + e_{10}$ compared against FakeKingston noise model.
2. **Cross-Gram Operators on Shared Cosets:**
   - *Hypothesis:* For operands $a_1, a_2$ sharing $m = i\oplus j = k\oplus l$, cross-Gram moment $\mathrm{tr}((B_1^T B_2)^2)$ vanishes on specific blocks if and only if $a_1 a_2 = 0$ (zero-divisor condition).
   - *Falsifier:* An $A_5$ zero-divisor pair whose cross-Gram spectrum is identical to a non-zero-divisor pair.
   - *Cheapest Test:* Python evaluation of $M_1^T M_2$ across the 16 coset pairs of zero-divisor pairs using `cd_core`.
3. **Four-Dimensional Coset Gram Spectra:**
   - *Hypothesis:* 4D cosets $H = \{0, m_1, m_2, m_1\oplus m_2\}$ generate $4\times 4$ blocks whose Gram spectra detect rank-2 kernel intersections.
   - *Falsifier:* All $4\times 4$ Gram matrices decompose into direct sums of $2\times 2$ blocks.
   - *Cheapest Test:* SVD of $4\times 4$ coset matrices for $e_1 + e_{10}$ in Python `cd_core`.

---

## Defects Ranked by Consequence

1. **`PATHION_KERNEL_MAP_FINDINGS.md:489` (`results/live/PATHION_KERNEL_MAP_FINDINGS.md#L489`) & `CASE.md:47` (`results/live/2026-11-28T230656.807321Z/CASE.md#L47`) (measured):** Misaligned block count misstated as 36 instead of 40 ($64 - 24 = 40$).
   - *Verification:* `python3 -c "import pathion_gram_moment as gm; print(sum(not gm.aligned(b) for op in gm.OPERANDS for b in gm.blocks(op)))"` outputs `40`.
2. **`PATHION_KERNEL_MAP_FINDINGS.md:472` (`results/live/PATHION_KERNEL_MAP_FINDINGS.md#L472`) (measured):** Cites `sha256 4b58d6c3` for `pathion_gram_moment.py`, but commit `fb0a44751` modified the file (`eeb77b1e...`).
   - *Verification:* `sha256sum gororoba_quantum/pathion_gram_moment.py` outputs `eeb77b1e3a51a0bc...`.
3. **`PATHION_KERNEL_MAP_FINDINGS.md:470-501` (`results/live/PATHION_KERNEL_MAP_FINDINGS.md#L470-L501`) (documented):** Findings interpret run `dc5lvouq4uuc73aagfr0` before retention in `docs/state/research_state.json`, violating `AGENTS.md` ("Records").
4. **`pathion_gram_moment.py:190-194` (`gororoba_quantum/pathion_gram_moment.py#L190-L194`) (proved):** `summary` records `f"{block.name}_p2"` but omits `f"{block.name}_p1"`, preventing verification of Rule 4 from summary records.
5. **`PATHION_KERNEL_MAP_FINDINGS.md:489` (`results/live/PATHION_KERNEL_MAP_FINDINGS.md#L489`) (measured):** Reports replica-mean spread `0.029` rather than pooled block spread `0.018`.
6. **`test_pathion_gram_moment.py:40` (`tests/gororoba_quantum/test_pathion_gram_moment.py#L40`) (hypothesis):** `test_ideal_laws_match_the_closed_form` only tests `blocks((1, 10, 1))[:4]`, leaving the remaining 3 operands untested against statevector simulation.
