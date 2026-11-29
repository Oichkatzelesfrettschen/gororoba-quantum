## Findings

1. **SERIOUS — proved:** PR 1059 is not merge-ready because retention requires more than the missing acquisition row. `AGENTS.md:205` (`AGENTS.md:205`) requires the refreshed inventory or ledger in the retaining change and requires the interpreting claim to land later. This PR adds the raw acquisition and interpretation together at `PATHION_KERNEL_MAP_FINDINGS.md:470` (`results/live/PATHION_KERNEL_MAP_FINDINGS.md:470`), while omitting `docs/state/research_state.json`, the instance observation, retention audit, submitted-circuit row, and default-instance calibration index. The dependency is real: `a5-242-orientation-run` contains job `dc56efeq4uuc73a9r0i0`, while `origin/main` does not. This defect blocks landing but does not invalidate the collected bytes or numerical result.

   After that branch lands, the operator should run:

   ```sh
   sh scripts/retain_run.sh \
     results/live/2026-11-28T231158.410069Z \
     ibm-kingston-pathion-gram-moment \
     pathion_gram_moment \
     'Does the unconditional Gram-moment threshold recover two-term pathion nullity?'
   ```

   Expected: `retain_run: retained ... as ibm-kingston-pathion-gram-moment`; every inventory and registry check passes. Land the findings interpretation in a later change.

2. **SERIOUS — proved:** the preregistration and findings miscount the null population. `CASE.md:45` (`results/live/2026-11-28T230656.807321Z/CASE.md:45`) and `PATHION_KERNEL_MAP_FINDINGS.md:489` (`results/live/PATHION_KERNEL_MAP_FINDINGS.md:489`) say 36 misaligned blocks. The four operands contain 64 blocks and nullities \(8+12+4+0=24\), hence 40 misaligned blocks. The reported mean, 0.2505, is consistent with weighting the per-operand means by \(8,4,12,16\), so the numerical result appears to use all 40; the cardinality and preregistered description are wrong.

3. **SERIOUS — proved:** the visibility-free conclusion exceeds its channel model. `pathion_gram_moment.py:22` (`gororoba_quantum/pathion_gram_moment.py:22`) proves that complete depolarization maps the selector pair to \(P(00)=1/4\). It does not prove invariance under realistic non-unital noise. For an ideal misaligned block followed by independent selector \(1\to0\) relaxation or readout error \(r\),

   \[
   P_{\mathrm{obs}}(00)=\frac{(1+r)^2}{4}.
   \]

   The null therefore moves immediately and crosses the fixed \(3/8\) threshold at \(r>\sqrt{3/2}-1\approx0.2247\). Under this one-sided model, the measured upper endpoint 0.2547 bounds \(r\) near 0.0094, but compensating \(0\to1\) errors can hide a larger channel. Replace “needs no visibility” at `PATHION_KERNEL_MAP_FINDINGS.md:497` (`results/live/PATHION_KERNEL_MAP_FINDINGS.md:497`) with the narrower result: the estimator needs no visibility division and retained its threshold margin on these 14 Kingston placements.

4. **SLOPPY — computed:** the direct circuit-versus-closed-form test covers only the first four blocks of one operand at `test_pathion_gram_moment.py:39` (`tests/gororoba_quantum/test_pathion_gram_moment.py:39`); those four are all misaligned. The group-summary test exercises every circuit indirectly but can miss a per-block ordering error that preserves aggregate counts. Extend the direct oracle across all 64 blocks and both moments.

## Claim dispositions

1. **Proved:** the block orientation in `pathion_gram_moment.py:76` (`gororoba_quantum/pathion_gram_moment.py:76`) is correct. With rows \((x\mathbin{\mathrm{XOR}}i,x\mathbin{\mathrm{XOR}}j)\) and columns \((x,x\mathbin{\mathrm{XOR}}m)\), the four coefficients give exactly \(D_i+tXD_j\). Each singular signed \(2\times2\) block has rank one, so its kernel contributes one dimension.

2. **Proved, with exhaustive computation pending:** Qiskit’s little-endian ordering makes `diag(U0,U1)` correct on `[DATA, selector]`. Postselecting the first selector applies \(B\); postselecting the second applies \(B^T\). The Bell-state identity gives \(\operatorname{tr}((B^TB)^2)/2\). The source contains no adjoint error because every matrix is real.

3. **Refuted as a general claim; proved for complete depolarization:** the fixed point is exact for a fully depolarized selector pair. The visibility-independent threshold is channel- and margin-dependent.

4. **Documented, except retention:** the case precedes submission; the binding record reports zero approval mismatches; all QPY hashes equal `e8908d...`; QRNG indices 200 and 201 have runtime-ledger rows; the submitted job used 23 seconds. The first commit’s module SHA-256 is exactly `4b58d6c345558557...`. The experiment digest must still be reproduced from commit `882f78998` to close the source-byte claim:

   ```sh
   git switch --detach 882f789986a099f4fb965a594934dd49ea37eb2a
   GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 \
     PYTHONPATH=gororoba_quantum "$PYTHON" -c \
     'import live_run; print(live_run.experiment_digest())'
   ```

   Expected: `13d08b6d4177a9141a6b8ff9ade451223d6fc07af7f0935dde2e83dca5dfec6e`.

5. **Measured:** `collect.json` records pooled counts \(8,12,4,0\), the same counts on all 14 replicas, \(N_{\hat{}}\) values and intervals matching the findings, first moment 0.491956 with interval [0.482650, 0.501263], and minimum replica first-moment mean 0.443100, above the 0.4 void boundary. Correct “36” to “40” before accepting the global null result.

## Comparison with the retained contrast method

**Measured:** the integer count is stronger for these equal-weight two-term operands on this Kingston run. It uses 2–3 routed CZ, separated every block on every replica, and avoids the contrast estimator’s visibility division and sign-dependent contraction bias.

It does not supersede the retained coset-block method. The count assumes the binary aligned/misaligned spectrum and a stable threshold. The contrast method covers more operands, cocycle-free controls, individual output signs, multiple devices, and continuous diagnostics. This run adds a shallow unconditional Gram observable, a blind first-moment control, and evidence that the \(1/4\) null retained a 0.11 threshold margin across 14 placements.

## Next observables

- **Hypothesis — third moment:** alternating \(B,B^T,B\) gives \(\operatorname{tr}(G^3)/2\), with aligned value \(1/2\) and misaligned value \(1/8\). Its larger ideal separation may outweigh the extra selector and gates. Falsifier: calibrated simulation or statevector disagrees, or modeled classification margin falls below the second moment. Cheapest test: exhaustive statevector evaluation of all 64 blocks.

- **Hypothesis — mixed polarization:** for \(M=\alpha D_i+\beta XD_j\), normalized by \(|\alpha|+|\beta|\), the aligned-minus-misaligned second-moment gap is \(4\alpha^2\beta^2/(|\alpha|+|\beta|)^4\). It should measure approach to singularity while vanishing under strong imbalance. Falsifier: any exact block violates this law. Cheapest test: ratios \(1,1/2,1/4\) against `left_mult_matrix_exact`.

- **Hypothesis — larger cosets:** a vector of power sums can recover rank only when the admissible block spectrum is sufficiently constrained. Falsifier: two exact \(4\times4\) blocks with different nullities and identical tested moments. Cheapest test: enumerate retained four-term operands and search collisions through moments \(k=1,\ldots,4\) before designing hardware.

## Required compute-host gates

```sh
sh ci/pr_checks.sh tests tests/gororoba_quantum/test_pathion_gram_moment.py
sh ci/pr_checks.sh gates
```

Expected: five focused tests pass, the added exhaustive oracle passes, and both repository checks exit zero. This review ran neither command under the owner’s host rule. `git diff --check origin/main...HEAD` passed, and the worktree remained unchanged at `fb0a44751`.

**Verdict:** the algebra, circuit mechanism, and Kingston separation survive. Correct the 40-block population, narrow the channel claim, complete retention in the required sequence, and run the compute-host gates before merge.

