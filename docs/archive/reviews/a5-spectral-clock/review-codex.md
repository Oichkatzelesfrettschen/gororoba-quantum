# PR 1159 review — changes requested

The exact algebra is sound. Three claim defects block an unqualified “all predictions held” verdict.

## Findings, ranked by consequence

1. **SERIOUS — proved: the second compile still programs \(t\).**  
   `docs/evidence/a5-spectral-clock/README.md:104` programs the durations \((1+t)\theta/2\) and \((1-t)\theta/2\). Their sum and difference produce the rates \(1\) and \(t\). The statement that those rates “are then not programmed” at `docs/evidence/a5-spectral-clock/README.md:107` conflicts with the accurate limit at lines 113–115. The factorization removes the 16-entry multiplexed table and tests the commute/anticommute pattern; it does not measure an unknown \(t\). The direct-form rejection criterion therefore rejects this form too whenever “\(t\) must not enter programmed controls” is the criterion. Narrow the surviving claim to structural decomposition and calibration economy. The zero-divisor candidate at lines 130–152 also remains proposed until its compile proves that every \(t\)-dependent quantity belongs to an independently supplied multiplication oracle.

2. **SERIOUS — proved from measured evidence: the derivation index falsely says that the repository retains no hardware Ramsey rate.**  
   `docs/notes/topics/flagship-derivations.md:25` conflicts with the retained Tuna-17 conditional-Ramsey analysis at `docs/state/research_state.json:9664` and `docs/state/research_state.json:9703`. `jq` reports 17 targets and 24 edges; target 0 retains \(\omega=18478.1\pm1452.0\) Hz and two conditional \(J\) estimates. The correct boundary appears at `docs/state/research_state.json:7332`: conditional-arm rates exist, while Bell odd/even rates and their four-rate falsifier remain unmeasured. Gate `core-333` replays that record at `ci/gates.json:2880`, but the index omits it.

3. **SERIOUS — proved: K6’s preregistered mutation prediction fails at \(t=1\).**  
   `docs/evidence/a5-spectral-clock/predictions.md:39` includes \(t=1\) among the checked values, then lines 40–41 require a reversed right rate to change the product. At \(t=1\), the right-factor duration is zero, so any right-rate mutation is invisible. The retained result confirms this:
   `jq '{t1:.k6_left_right["1"],t_half:.k6_left_right["1/2"]}' result.json`
   returns `mutated_right_differs: false` at \(t=1\) and `true` at \(t=1/2\). The producer correctly encodes `t != 1` at `scripts/a5_spectral_clock.py:552`, and the README adds that qualification at line 109. Consequently, “Every prediction held on the first complete run” at `docs/evidence/a5-spectral-clock/README.md:7` and “none occurred” at line 156 are false as written. Preserve the historical prediction bytes and record the \(t=1\) degeneracy as a correction.

4. **SLOPPY — proved: the derivation-pointer tests establish consistency, not coverage.**  
   `tests/ci/test_gate_derivations.py:22` reads only gates that already carry `derivation`. Lines 52–60 compare that selected set with the index. A relevant gate can omit the field and escape both checks; `core-333` demonstrates the failure class. Add a completeness authority—an explicit flagship-to-gates registry or a required derivation field on the chosen gate cohort.

5. **SLOPPY — proved: the gain law is correct, but its evidence and voice are not durable.**  
   The quotient of the ordinary and reference rates expands to
   \[
   t_{\rm eff}=t+\frac{1-t^2}{2}(\epsilon_L-\epsilon_R)+O(\epsilon^2),
   \]
   matching `docs/evidence/a5-spectral-clock/README.md:116`. At \(t=0\), the ordinary rate is \((\epsilon_L-\epsilon_R)/2\). “A symbolic series in review confirmed it” at lines 119–120 names workflow history instead of evidence and leaves the derivation outside the record. Put the two-rate quotient and expansion in the document or producer. The added Python comments and docstrings carry mechanisms cleanly; the Markdown also contains avoidable self-reference such as “here,” “this record,” and “every law above.”

## Claim disposition

- **Claims 1–3 — proved.** The two-by-two block form gives skewness, the exponential law, the stated \(\pi/4\) pairs, phase period \(\pi/\theta\), and all three alias sets. The exact exponential is structurally derived rather than invalidly established by the plane-built matrix alone; the independent SciPy test supplies float corroboration.
- **Claim 4 — mixed.** The operator identity, commutation, plane signs, spectra, and exponential factorization are proved. The claim that the resulting rates are unprogrammed is refuted.
- **Claim 5 — proved.** The first-order gain formula and \(t=0\) null arm are correct.
- **Claim 6 — computed and structurally supported.** The q1 and qind blocks have squares \(-7/25\) and \(+1\); each non-skew \(J\) makes \(iJ\) non-Hermitian in the stated Euclidean encoding. The prior exact record states that qind is isotropic and passes every Gram-pair test at `docs/evidence/a5-scalar-mutation-identifiability/README.md:92`.
- **Claim 7 — computed, not rerun.** The retained exact polynomial and projector records support the spectra, 16/16 weight split, survival laws, and coefficients \(4/3\) and \(5/3\). The unordered \(+\)/\(-\) vectors are the kernel and rate-2 eigenvectors; their assignment depends on the cross-term sign.
- **Claim 8 — mixed.** The row-plus-column count is \(32+32-1=63\). XOR by 11 preserves the bit-of-value-4 class. Git proves that prediction commit `d8aa14174` precedes unchanged producer `79980d9eb` and record `a77589b4c`; the “every prediction held” conclusion fails on K6’s \(t=1\) control.
- **Claim 9 — one refutation.** Kingston’s counts belong to the bit-4 idle-phase record. The Belenos numbers match its outcome, and its analysis lacks a replay gate. The Cataldo scripts likewise lack replay gates. The eight Lean theorem names exist, and `sha256sum` reproduces both stated digests from the working files and named commits. The Rust section matches its source. The hardware-Ramsey absence claim is false.
- **Claim 10 — source-proved, tests not rerun.** The two tests reject missing anchors and declared pointer/index disagreement. `manifest.gates()` forwards optional keys; `run_gates`, `runner_image_records`, and `research_state` read only their known fields, so `derivation` breaks no reader. Coverage remains unchecked as finding 4 states.

## Hardware, physics, and novelty boundary

**SOUND — proved.** `docs/evidence/a5-spectral-clock/README.md:15` and lines 161–163 classify the matrices as exact, the Hamiltonian and compiles as proposed, and any future device result as execution of a programmed encoding rather than physical multiplication or a law of nature. The record makes no novelty-priority claim.

## Conjectures for an unprogrammed readout

- **Hypothesis — oracle-isolated spectral clock.** Supply a block encoding of \(L^{(t)}_{e_1+e_{10}}\) as an opaque multiplication oracle; keep every phase-estimation delay, normalization, and surrounding gate independent of \(t\). The bands \(0,\sqrt2|t|,2|t|\) then constitute an oracle readout. **Falsifier:** any non-oracle angle, normalization, selector, or analysis input depends on \(t\). **Cheapest test:** compile symbolic \(t=1/2,1,2\) cases with the oracle replaced by one opaque call and require identical surrounding parameter lists and circuit hashes.
- **Hypothesis — fixed-angle fourth-moment witness.** A common normalized implementation and fixed short-time ladder can compare \(e_1+e_9\) with \(e_1+e_{10}\); second moments cancel, while sixteen basis inputs differ by \(1/3\) in the \(\theta^4\) survival coefficient. **Falsifier:** block-encoding normalization erases the coefficient difference or operand-dependent programmed rotations create it. **Cheapest test:** derive the normalized circuit’s survival series through \(\theta^4\), then mutation-test one multiplication sign while holding every programmed angle fixed.

## Verification boundary

`git diff --check origin/main...origin/a5-spectral-clock` produced empty output; HEAD and the remote branch both equal `44d002e7f29af66aa7c2cd28894d949c52f9f0e6`; the worktree remains clean. Local Python, tests, and builds were not run. The authorized SSH replay did not start: the configured client refused a system ssh configuration file, and the config-free retry could not resolve the compute host. Every computed claim above is therefore marked **not rerun**.