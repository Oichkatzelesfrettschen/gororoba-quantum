**Findings**
1. **BLOCKER — measured:** The digest-bound predecessor does not keep its bytes. `pathion_gram_moment_tower.py:33` states that `pathion_gram_moment` keeps its bytes, but `gororoba_quantum/pathion_gram_moment.py:176` and `gororoba_quantum/pathion_gram_moment.py:195` change executable summary behavior after `882f78998`. Its SHA-256 moves from `4b58d6c34555...` to `8e3841e08e22...`. The retained run binds experiment identity at `results/live/2026-11-28T231158.410069Z/record.json:121`. Restore the predecessor to its `882f78998` bytes and move the improved summary into an explicitly versioned successor. Reachability of the original commit preserves evidence, but it does not satisfy the repository rule that the historical producer itself keeps its bytes.

2. **SERIOUS — measured:** The Marrakesh phase comparison uses intervals containing the void replica. Rule 6 voids replica 11 for every rule at `results/live/2026-11-29T063605.864320Z/CASE.md:62`. The retained `summary_interval` in `results/live/2026-11-29T164915.521637Z/collect.json:1` explicitly uses `student_t_over_16_replicas`, including replica 11 with first-moment mean `0.2213`. Nevertheless, `results/live/2026-11-29T063605.864320Z/CASE-approval.md:34` cites those intervals to pass rule 2. Recompute and retain the intervals over the 15 non-void replicas before claiming that every rule passes.

3. **MODERATE — proved:** The readout omits preregistered Marrakesh outputs. Rule 2 requires both complex aligned and misaligned means beside their real counterparts at `results/live/2026-11-29T063605.864320Z/CASE.md:55`; `CASE-approval.md:29` omits the Marrakesh misaligned comparison. Rule 3 requires the implied relaxation and its bound at `CASE.md:58`; `CASE-approval.md:30` supplies neither for Marrakesh or Kingston and supplies the bound for no device. Rule 4 requires visibility at `CASE.md:60`; `CASE-approval.md:31` omits Marrakesh visibility. These omissions leave the blanket pass statement at `CASE-approval.md:34` incomplete even if recomputation confirms the conclusion.

4. **MODERATE — proved:** The successor duplicates exact reusable analysis code that should import from the frozen predecessor. `pathion_gram_moment_tower.py:51`, `pathion_gram_moment_tower.py:170`, and `pathion_gram_moment_tower.py:174` duplicate the qubit constants, `law`, and `selectors_zero` from `pathion_gram_moment.py:43`, `pathion_gram_moment.py:137`, and `pathion_gram_moment.py:142`. Import those unchanged symbols. The generalized `Block`, complex block matrix, `select_unitary`, `moment_circuit`, and summaries legitimately remain in the successor because the predecessor supports only real \(D=32\) operands.

5. **LOW — proved:** The basis test does not guard the “8 complex circuits” subclaim. `tests/gororoba_quantum/test_pathion_gram_moment_tower.py:99` asserts that eight representatives are aligned, which is unrelated to whether eight representatives have \(t=\pm i\). Add an assertion counting complex-phase representatives. The retained member names currently contain eight real and eight complex representatives, so this is a regression gap rather than evidence that the current census is wrong.

**Claim Verdicts**
- **Claim 1 — proved/computed, subject to finding 5:** `blocks` yields \(D/2\) blocks per operand, giving \(128+224+64=416\). `pattern_key` normalizes the exact `select_unitary` matrix by global phase at `pathion_gram_moment_tower.py:239`; `moment_circuit` depends on the block only through that matrix at `pathion_gram_moment_tower.py:155`. The retained basis member names give eight real and eight complex representatives.
- **Claim 2 — proved:** `moment_circuit` applies `w.conj().T` at `pathion_gram_moment_tower.py:164`, producing \(B^*B\). Since \(\det M=\alpha-t^2\beta\) with \(\alpha,\beta\in\{\pm1\}\), \(t^2=-1\) complements the \(t^2=1\) alignment condition. Each singular block has rank one, so \(N_{\mathbb C}=D/2-N_{\mathbb R}\).
- **Claim 3 — proved for `nullity_count`:** `pathion_gram_moment_tower.py:286` maps each operand’s census through measured pattern values, and `pathion_gram_moment_tower.py:290` weights threshold classifications. `nullity_hat` at line 291 is instead a continuous moment estimate. CASE.md and the PR body restrict their integer claims to derived counts and expressly deny independent per-block readings.
- **Claim 4 — falsified:** Findings 2 and 3 show that the retained readout does not fully apply or report the preregistered rules.
- **Claim 5 — measured:** QRNG allocation rows `docs/evidence/qrng_seeds/allocations.json:2517` through `docs/evidence/qrng_seeds/allocations.json:2587` use indices 252–257 once each and declare only the binding dry runs as resubmissions under the approved envelope. All 146 scoped case/run files enter as additions, and zero raw paths are modified. The separate digest-bound producer violation remains finding 1.

**Compute-Host Checks**
```sh
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 \
  sh ci/pr_checks.sh tests tests/gororoba_quantum/test_pathion_gram_moment_tower.py
```
Confirmation: `9 passed`. Refutation: any failure.

```sh
PYTHON=${PYTHON:-python3}
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" - <<'PY'
import sys
sys.path.insert(0, "gororoba_quantum")
import pathion_gram_moment_tower as gt
reps = gt.basis_blocks()
print(len(reps), sum(not b.operand[3].imag for b in reps), sum(bool(b.operand[3].imag) for b in reps))
PY
```
Confirmation: `16 8 8`. Any other output refutes claim 1.

Recompute Marrakesh’s Student-t intervals after removing replica 11 with the same interval routine used by `live_run.py`; confirmation requires 15 replicas, rounded means `0.459` complex aligned versus `0.460` real aligned, both real/complex difference intervals containing zero, null `0.247` inside `[0.235, 0.265]`, signal at least `0.45`, and every pooled first-moment pattern inside `[0.45, 0.55]`.

The worktree remains at `3fd06eeec`; only the three pre-existing untracked review files remain. `gh pr view 1059` confirmed that the PR body belongs to this head. The later checks query failed to connect, so this review makes no current CI-status claim.