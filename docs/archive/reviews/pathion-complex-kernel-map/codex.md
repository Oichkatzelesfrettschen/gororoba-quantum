**Ranked Findings**
1. **High — [measured, proved] The shared compiled-skeleton premise fails, so the twin estimator lacks its claimed unconditional cancellation.** `CASE.md` states that each complex operand and real twin share one compiled CZ skeleton and visibility at `results/live/2026-11-29T183039.871579Z/CASE.md:22`. Fez pair A instead compiles to 136 CZ for `e1+i e3` at `results/live/2026-11-29T184307.452373Z/record.json:3825` and 117 CZ for `e1+e3` at `results/live/2026-11-29T184307.452373Z/record.json:11325`. Pair B has matching counts of 149 at `results/live/2026-11-29T184307.452373Z/record.json:6325` and `results/live/2026-11-29T184307.452373Z/record.json:13825`, but equal counts alone do not establish an equal ordered CZ skeleton or equal visibility.
   - The estimator is unbiased only under the extra model \(c_C=V N_C/16,\ c_R=V N_R/16\), with negligible offsets.
   - With unequal visibilities and zero offsets,
     \[
     \widehat N_C-N_C=\frac{N_CN_R(V_C-V_R)}{V_CN_C+V_RN_R}.
     \]
     A weaker complex visibility therefore biases pair B downward.
   - A positive common additive offset also biases \(N_C=12>8\) downward. Pair A remains near 16 because its real twin has ideal contrast zero; multiplicative visibility mismatch drops out and only the comparatively small real-twin offset acts.
   - Pair B’s measured \(c_C/c_R\) is approximately 1.31 on Fez, 1.65 on Kingston and 2.48 after Marrakesh’s void removal, versus the ideal ratio 3. Readout correction scales both contrasts almost equally and leaves these ratios essentially unchanged. The records therefore identify an operand- or layout-dependent affine distortion, while the present data cannot uniquely separate differential visibility from a pair-specific or layout-varying offset.
   - **Cheapest discriminating check:** regress the per-replica complex contrast on the real-twin contrast on the shared placements. A fixed common offset with shared visibility predicts slope 3. The read-only OLS screen gives +i slopes `1.237 ± 0.794`, `1.269 ± 0.469`, and `1.733 ± 0.392` for Fez, Kingston, and Marrakesh. A binomial errors-in-variables version is the decisive retained-data check; slope 3 inside its interval preserves the fixed-offset model, while exclusion of 3 establishes differential visibility or varying offsets.

2. **Medium — [measured, computed] The interpretation overstates both the nullity failure and the absence of sign-dependent error.** `CASE-approval.md` says the S and S-dagger forms “carry no sign-dependent error” and that the reading holds “not as the integer nullities” at `results/live/2026-11-29T183039.871579Z/CASE-approval.md:37`.
   - Agreement within a replica interval establishes **no resolved sign-dependent difference at this precision**. It does not establish absence of such an error.
   - The mathematical integer nullities remain proved ideal invariants. The measurements establish that the twin-ratio estimator fails at least one preregistered integer band on every device and that the \(N=0\) real-twin rule fails on every device.
   - A stronger, post-hoc statement about the ordering does survive: paired-replica 95% Student intervals for \(N_A-N_{B,+i}\) are Fez `[4.84, 8.75]`, Kingston `[0.51, 7.42]`, and Marrakesh `[3.91, 8.58]`; the -i intervals also stay positive. The strongest defensible reading is therefore: **the paired hardware readings resolve A above B on all three devices, while the shared-visibility estimator does not recover all preregistered integer values.**

3. **Low — [computed] The reported “Student t at 95 percent” intervals use a fixed multiplier near 2.4 rather than the degree-of-freedom Student quantile.** The stated method appears at `results/live/2026-11-29T183039.871579Z/CASE-approval.md:18`, and the intervals appear at `results/live/2026-11-29T183039.871579Z/CASE-approval.md:26`.
   - Exact two-sided 95% Student intervals are Fez `[14.49, 16.22]` with 6 degrees of freedom, Kingston `[8.31, 18.82]` with 9 degrees of freedom, and Marrakesh `[15.66, 18.32]` with 6 degrees of freedom.
   - The written `[14.51, 16.21]`, `[7.99, 19.14]`, and `[15.69, 18.30]` correspond to an approximately fixed `2.4 × SE`.
   - Every pass/fail verdict remains unchanged. The document should either name the fixed conservative multiplier or use the proper degree-specific quantiles.

**Claims Confirmed**
- **Claim 1 — [proved, computed].** `complex_template` starts from the pinned real template, inserts S or S-dagger after the data diagonal and after the selector’s first H at `gororoba_quantum/pathion_complex_kernel_map.py:40`. The selected operands satisfy the \(N/16\) ideal law at `tests/gororoba_quantum/test_pathion_complex_kernel_map.py:21`. The independent certificate checks both phase placements, both arms and all 465 pairs at `docs/evidence/a5-complex-kernel-map/README.md:26`. The production test’s mutation covers the selector phase; the retained certificate supplies the data-qubit-\(h\) mutation.
- **Claim 3 — [measured, computed], except for the interval-method defect above.** Removing Marrakesh replica 4 exactly reproduces every pooled decision: pair A `15.21`, `15.39`, `16.76`; pair B `9.08/8.91`, `9.96/9.83`, `11.40/11.37`; real-twin contrasts `+0.0196`, `+0.0205`, `-0.0196`. The underlying summaries begin at `results/live/2026-11-29T184307.452373Z/collect.json:11129`, `results/live/2026-11-29T184443.771480Z/collect.json:15629`, and `results/live/2026-11-29T184621.210235Z/collect.json:12629`. The range, void, null-control and sign-agreement verdicts follow `CASE.md` as written.
- **Claim 5 — [proved, measured].** Seed rows 258–263 bind each case dry run and binding dry run as a resubmission at `docs/evidence/qrng_seeds/allocations.json:2590`. The submitted records inherit the binding dry-run seed provenance. The three acquisitions enter the research register at `docs/state/research_state.json:4653` and the service inventory at `results/live/qpu-job-inventory.json:830`. All 54 source-file digests for the three acquisitions match `results/live/qpu-job-retention-audit.json:2678`; its inventory digest also matches. All 80 files in the nine run directories are additions relative to `origin/main`, and `CASE.md` has remained byte-identical since its creating commit.

Builds, Python checks, and test suites were not run under the host rule. The retained certificate commands that would confirm Claim 1 are:

```sh
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error \
  scripts/a5_complex_kernel_map_statevector.py --check docs/evidence/a5-complex-kernel-map/result.json
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error \
  scripts/a5_complex_kernel_map_statevector.py --self-test
```

Confirming output is `record matches its recomputation` and `self-test: 5 paired controls pass`. The worktree remains at `1616de7d4`; the pre-existing untracked `docs/archive/reviews/pathion-complex-kernel-map/` directory remains untouched.