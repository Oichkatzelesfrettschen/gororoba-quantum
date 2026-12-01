# PR 1112 review

The measured Garnet result is sound. The “preregistered replication” provenance is not established by the repository.

## Findings, ranked by consequence

1. **High — proved, record provenance:** The s124 recurrence threshold is not bound before submission.

   - The Δ ≥ 3s rule exists only at `results/iqm/proposals/a5-complex-kernel-garnet-replicate/CASE.md:46-50`.
   - Approval binds the `cases.json` digest at `CASE-approval.md:7-8`.
   - Digest-bound `cases.json:348` retains the original complex-strata question and omits recurrence.
   - Digest-bound `prediction.json:1189-1195` retains only the original tolerance and control rule.
   - Garnet records submission at `2026-11-30T21:20:21Z`.
   - `git log -- .../CASE.md` places the first commit containing `CASE.md` at `2026-11-30T21:24:41Z`.

   Git cannot exclude an uncommitted pre-submission draft, but the retained history proves neither its prior existence nor its approved bytes. The correct description is a post-run application of a stated threshold, not a repository-proved preregistration.

   Settle this historical claim with a question-tool transcript or immutable record that includes the exact `CASE.md` blob hash before 21:20:21Z. Future cases should include the case-document hash or the recurrence rule inside digest-bound `prediction.json`.

2. **High — computed, experimental control:** “The calibration set is the variable” and the broad circuit-equivalence claim are false under the brief’s falsifier.

   `scripts/iqm_complex_kernel_case.py:434-450` ranks logical layouts from each calibration’s simulated visibility. The later calibration therefore changes logical-to-physical assignments even though it selects the same four-qubit star.

   A semantic comparison produced:

   ```text
   circuit_names_equal True count 80 80
   circuit_byte_differences 64
   equal circuits: s124 = 16
   changed circuits: s016 = 16, s412 = 24, s808 = 24

   s016 layout [3,2] -> [1,2]
   s412 layout [2,3,0,1] -> [2,0,3,1]
   s808 layout [2,3,1] -> [2,1,0]
   s124 layout [2,0,3,1] -> [2,0,3,1]
   ```

   This contradicts `CASE.md:5-7,29-31` and the case commit’s “so the calibration set is the variable.” The s124 replication itself retains identical circuit bytes, which strengthens that narrow comparison. The s808 null used for the common correction changes layout, so its cross-run shift cannot be attributed to calibration alone.

   Settle the broad replication with frozen original layouts and circuit digests, or describe the run as a calibration-adaptive rebuild. A 2×2 replay of both s808 layouts under both retained calibrations is the cheapest mechanistic discriminator.

3. **Medium — computed, reproducibility:** The claimed byte-matching build is not reproducible in the available pinned environment.

   The repository-designated `~/venvs/iqm-pin` interpreter is absent on this host. The available CI environment has the repository pins—Qiskit 2.6.2, Aer 0.18.2, NumPy 2.5.4—but reports:

   ```text
   ValueError: .../circuits/s124-real-plus-00.json differs from the build
   ```

   A focused rebuild selected the recorded layout and seed but produced 122 instructions against 116 retained instructions and visibility 0.699348 against 0.697701. `docs/PYTHON.md` restricts IQM case-byte production to `iqm-pin`, so this does not falsify a historical check on that environment. It leaves the claimed check unverified by this PR because the diff carries neither its output nor a complete execution identity.

   Settle it by running `check` under the named `iqm-pin` environment and retaining the interpreter, dependency-lock, platform identity, command, and exit-zero output.

4. **Low — computed, claim precision:** The mutation falsifier misstates the implemented rule.

   `scripts/iqm_complex_kernel_replicate.py:3-4` and `CASE.md:14-15,43` say the mutation falsifies the case when it “reads non-negative at 5 standard errors.” `gororoba_quantum/a5_complex_kernel_decision.py:178-193` fails whenever the negative reading has less than 5σ support, including a negative 1σ reading. The accurate wording is “fails to read below zero by at least five standard errors.” The present 45.7σ result is unaffected.

5. **Low — proved, code/documentation:** The wrapper changes a fourth global beyond its stated three.

   `scripts/iqm_complex_kernel_replicate.py:21-26` changes `CASE`, `OWNER_BOUND_CREDITS`, `CEILING_CREDITS`, and `SHOTS`. `OWNER_BOUND_CREDITS` has only its definition at `scripts/iqm_complex_kernel_case.py:59`; it affects neither build nor admission. The extra assignment is dead state rather than a scientific difference.

## Claim verdicts

1. **Partly falsified and partly unverified — computed.** The wrapper delegates circuit construction, ordering, decision, and audit code to the original module. The frozen rule source hash and audit specification match. Three operands nevertheless compile to different layouts and 64 circuit files differ. The authoritative byte-check environment was unavailable, while the available pinned stack failed.

2. **Confirmed — measured plus computed replay.** Reanalysis directly from retained raw measurements matched `analysis.json` byte for byte:

   ```text
   byte_match True
   sha256 5fe3ec9e5554f81ad83c1b60d8e6171376cb6b588f375cfb73ad380663e72d9a
   verdict complex strata within tolerance
   controls drift=true mutation=true null_resolved_and_bounded=true s016_visibility=true
   ```

   The recomputation reproduced s016 16.3601 ± 0.1537, s412 12.7442 ± 0.1658, and s124 4.7901 ± 0.1659. `iqm_records.read_run` also checked the receipt, circuit digests, raw files, shot counts, QC identity, and calibration identity.

3. **Numerically confirmed; preregistration label rejected — measured plus inference.** The s124 statistic is

   ```text
   (4.7901463859 - 4) / 0.1658522087 = 4.76416
   ```

   It satisfies the written Δ ≥ 3s rule. The common-shift bound at `CASE-approval.md:44-54` is accurate:

   ```text
   raw s124        4.406791 ± 0.138103, z = 2.9456
   null correction +0.383355
   subtracted      4.790146 ± 0.165852, z = 4.7642
   ```

   Split halves retain the positive direction: raw z = 1.92 and 2.24; null-subtracted z = 2.97 and 3.77. The pooled “recurs” result therefore holds under the stated arithmetic, while the null correction materially moves it across the threshold.

4. **Mixed — computed record consistency, unsupported historical exactness.** `CASE-approval.md:7-8` and both `submission.json:2` records carry the same quote and the actual `cases.json` SHA-256 `ceb9d5ff…`. The supplied material lacks the question-tool transcript, so exactness against the owner’s utterance remains unverified. Git timestamps fail to establish that `CASE.md` preceded submission.

## Conjectures suggested by the data

- **Persistent s124-specific raw bias.** The identical s124 circuits read raw excesses +0.8344 ± 0.1106 and +0.4068 ± 0.1381 on the two sets. Falsifier: a fixed-circuit repeat on another patch or set reads raw s124 compatible with 4 while controls hold. Cheapest decisive test: one second-star run with the same circuit bytes and a local null bracket; it requires fresh provider approval.

- **The bias magnitude depends on calibration or device state.** The raw excess falls by 0.4276 ± 0.1769, a 2.42σ change under independent shot errors. Falsifier: further fixed-circuit runs scatter around one common excess within their declared uncertainty. Cheapest test: a third fixed-circuit calibration-set repeat; two runs cannot separate drift from stable bias.

- **The negative s808 null and its changed layout drive part of the apparent recurrence.** The null correction supplies 0.3834 of the 0.7901 subtracted excess, and the s808 circuit mapping differs from A5-669. Falsifier: crossed layout/calibration simulations or fixed-layout hardware brackets leave the null ratio unchanged while s124 remains above 3σ. Cheapest test: the offline 2×2 layout/calibration replay, followed by fixed-layout hardware only if the model separates the cases.

## Verification state

`git diff --check` passed. `scripts/research_state.py --check` passed and correctly lists both new acquisitions as unclaimed pending a later claim change. Secret and private-path scans found zero matches. The worktree remains clean and unchanged.

**Verdict:** The hardware measurement and retained analysis are defensible. PR 1112 overstates circuit equivalence and preregistration. The merge-critical correction is to relabel the s124 threshold as post-specified unless pre-submission, hash-bound evidence exists; the calibration-only claim also needs narrowing to the unchanged s124 circuit.
