# PR 1126 review

Verdict: changes requested. The numerical verdict is supported, but the self-test is absent from the gate path and the fitter violates the repository’s parallel-loop rule.

## Findings, ranked by consequence

1. **SERIOUS — proved:** The acceptance path never runs `--self-test`.

   ci/gates.json:7651 (`~/worktrees/gororoba-quantum/bit4-idle-phase-producer/ci/gates.json:7651`) runs only `--check`. Repository-wide search found zero CI or test registrations for `bit4_idle_phase.py --self-test`, contrary to the self-test gate mechanism documented at ci/AGENTS.md:432 (`~/worktrees/gororoba-quantum/bit4-idle-phase-producer/ci/AGENTS.md:432`). A change can therefore break the known-good, known-bad, bit-order, or simulator controls while the replay gate remains green if record production stays unchanged.

   Remedy: give `--self-test` its own on-demand gate, since its runtime exceeds the grouped 25-second budget.

2. **SERIOUS — proved:** Independent nonlinear starts run serially.

   bit4_idle_phase.py:1125 (`~/worktrees/gororoba-quantum/bit4-idle-phase-producer/docs/evidence/pathion-kernel-map/bit4-idle-phase/bit4_idle_phase.py:1125`) loops over independent starting points and calls `least_squares` serially through line 1139. This falsifies both the repository rule and README.md:22 (`~/worktrees/gororoba-quantum/bit4-idle-phase-producer/docs/evidence/pathion-kernel-map/bit4-idle-phase/README.md:22`), which says every independent loop uses `ordered_map`. The outer region map provides partial concurrency but does not make the starts dependent.

   Remedy: map complete region/model/start jobs through `parallel.py`, then reduce results by region and model.

3. **SERIOUS, current effect unproved — proved code gap:** Fit convergence is never checked.

   bit4_idle_phase.py:1127 (`~/worktrees/gororoba-quantum/bit4-idle-phase-producer/docs/evidence/pathion-kernel-map/bit4-idle-phase/bit4_idle_phase.py:1127`) accepts every `least_squares` result after at most 200 evaluations. It neither checks `success` nor retains `status`, `nfev`, `optimality`, or the termination message. A max-evaluation result can silently become the “best fit.” The record therefore proves the lowest returned RSS among fixed starts, not optimizer convergence or a global minimum.

   Remedy: fail on unsuccessful termination and retain convergence diagnostics for every selected fit. Expand M2’s deterministic start basis before treating fit-parity failure as optimizer-robust.

4. **SLOPPY — proved:** The reproduction denominator is wrong and the broad claim exceeds the implemented denominator.

   README.md:104 (`~/worktrees/gororoba-quantum/bit4-idle-phase-producer/docs/evidence/pathion-kernel-map/bit4-idle-phase/README.md:104`) says “all 150 table rows.” Both old and new wire records contain 152 rows. More broadly, README.md:111 (`~/worktrees/gororoba-quantum/bit4-idle-phase-producer/docs/evidence/pathion-kernel-map/bit4-idle-phase/README.md:111`) explicitly lists historical fields that are not reproduced. “Reproduces the retained sweep records” is therefore true only for mapped fields, not whole `out_*/result.json` records.

5. **SLOPPY — proved:** The M3 fitted-parameter count omits visibility.

   README.md:281 (`~/worktrees/gororoba-quantum/bit4-idle-phase-producer/docs/evidence/pathion-kernel-map/bit4-idle-phase/README.md:281`) calls M3 a 16-free-parameter fit. Model:1108 (`~/worktrees/gororoba-quantum/bit4-idle-phase-producer/docs/evidence/pathion-kernel-map/bit4-idle-phase/bit4_idle_phase.py:1108`) supplies 16 mechanism parameters, and fit_model:1123 (`~/worktrees/gororoba-quantum/bit4-idle-phase-producer/docs/evidence/pathion-kernel-map/bit4-idle-phase/bit4_idle_phase.py:1123`) fits visibility as parameter 17. M1 and M2 similarly fit 12 and 6 total parameters, respectively.

## Claim disposition

1. **Producer claim — falsified as a composite claim.**

   - **Computed:** All 152 wire rows and 178 extension rows match their historical values within \(5.0\times10^{-7}\). The 1,072 scan values, 18 roots, and 88 compared M1/M0 out-of-sample values meet the same rounding bound.
   - **Computed:** All five retained input-file digests match.
   - **Proved:** AST inspection found neither random/seed imports nor calls.
   - **Computed:** All three JSON records reject JSON floating-point tokens.
   - **Proved:** `--out`, `--check`, and `--self-test` exist.
   - **Falsified:** the serial independent-start loop violates the producer rules.
   - **Qualified:** historical reproduction covers selected fields; it does not reconstruct every old record field.

2. **M1/M2 competitor claim — confirmed for the recorded procedure and verdict.**

   run_models:1196 (`~/worktrees/gororoba-quantum/bit4-idle-phase-producer/docs/evidence/pathion-kernel-map/bit4-idle-phase/bit4_idle_phase.py:1196`) sends M1 and M2 through the same objective, optimizer settings, fitted visibility, fit unit, frozen-parameter prediction, RSS, and R² scoring. Their model-specific dimensions, bounds, scales, and start lists differ: M1 uses 11 mechanism parameters and 11 starts; M2 uses 5 and 10.

   oos.json:3972 (`~/worktrees/gororoba-quantum/bit4-idle-phase-producer/docs/evidence/pathion-kernel-map/bit4-idle-phase/oos.json:3972`) records fit parity on 4/8 regions. oos.json:4154 (`~/worktrees/gororoba-quantum/bit4-idle-phase-producer/docs/evidence/pathion-kernel-map/bit4-idle-phase/oos.json:4154`) records twin loss on 7/8. oos.json:4331 (`~/worktrees/gororoba-quantum/bit4-idle-phase-producer/docs/evidence/pathion-kernel-map/bit4-idle-phase/oos.json:4331`) records hardware XX \(+0.0038\), and oos.json:4335 (`~/worktrees/gororoba-quantum/bit4-idle-phase-producer/docs/evidence/pathion-kernel-map/bit4-idle-phase/oos.json:4335`) records M2 \(-0.1674\).

3. **Control and replay claim — confirmed, with an acceptance gap.**

   - **Computed:** The full self-test passed in 478 seconds under the write-free single-process fallback.
   - **Computed:** Known-bad transfer produced M1 wins 0/32 and M2 wins 1/32.
   - **Computed:** A bit-order mutant failed with `confusion map: bit 4 order`.
   - **Computed:** A mutant reporting 40 known-bad wins failed with `the known-bad data pass the held-out test`.
   - **Proved:** ci/gates.json:7655 (`~/worktrees/gororoba-quantum/bit4-idle-phase-producer/ci/gates.json:7655`) binds all three records, while main:1668 (`~/worktrees/gororoba-quantum/bit4-idle-phase-producer/docs/evidence/pathion-kernel-map/bit4-idle-phase/bit4_idle_phase.py:1668`) byte-compares fresh output.
   - **Not run:** the full byte replay. The sandbox denied the authorized `/tmp/review-bit4-idle-phase-producer/` directory, and the installed numerical libraries differ from the record’s declared platform.

## Assertions beyond the evidence

- **Hypothesis:** “M2 contradicts the measured XX arm; M1 reproduces it” at README.md:276 (`~/worktrees/gororoba-quantum/bit4-idle-phase-producer/docs/evidence/pathion-kernel-map/bit4-idle-phase/README.md:276`) overstates a post hoc cross-compile comparison. The measured XX mean is \(0.0038\pm0.0214\) standard error; M1 predicts \(-0.0026\pm0.0017\), and M2 predicts \(-0.1674\pm0.0595\). The numerical separation is real, but compilation differences remain a confounder. A paired same-ISA hardware acquisition would settle the causal claim and requires separate provider approval.

- **Hypothesis:** Fit-parity failure characterizes the implemented five-edge M2 with ten starts. It does not exclude richer CZ-phase structure or a missed local minimum. Deterministic per-edge basis starts plus retained convergence diagnostics provide the cheapest offline check.

- **Hypothesis:** Unweighted RSS and R² establish the preregistered descriptive verdict, not statistical model selection under finite-shot multinomial noise. A deterministic likelihood or covariance-weighted score from the retained counts would settle whether the 4/8 and 7/8 classifications survive measurement variance.

## Data-suggested conjectures

- **Idle-window structure drives the difficult regions.** Regions 0, 1, 2, and 5 carry poor M0 fits and the large M1–M2 fit gaps. Falsifier: covariance-weighted scoring or expanded M2 starts closes those four gaps. Cheapest test: rescore the retained counts without simulation or random draws.

- **CZ conditional phase is a secondary component rather than the dominant gap mechanism.** M2 beats M0 on most twins, while M3 improves the fit unit but transfers inconsistently. Falsifier: leave-one-unit-out fits show stable M2 parameters and consistent M3 held-out gains. Cheapest test: rotate each retained unit through the fit role.

- **XX location, rather than phase magnitude alone, discriminates the mechanisms.** Falsifier: a paired same-compile XX acquisition retains the negative M2-scale G16. The decisive test is hardware-facing and remains unexecuted pending case-specific approval.

`git diff --check` and AST parsing passed. The worktree remains clean relative to `HEAD`; the review changed no file and left no process running.
