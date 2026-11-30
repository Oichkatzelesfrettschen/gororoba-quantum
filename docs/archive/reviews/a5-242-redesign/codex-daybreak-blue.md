# Red-team report: A5-242 pool row QPU-80

## Decision

**Recommend a different design: a single-job, schedule-conditioned Ramsey probe of data bit 4.**

- `[measured]` Close-at-unresolved is defensible but discards a device-identifiable lead. The Kingston run rejects none of 16 tests; its smallest nominal p-value is 0.037 against the first Holm threshold 0.003125 (`docs/design/pathion-kernel-map-orientation-merged.md:141-159`).
- `[computed]` Two same-design jobs do not resolve the retained family. Under the optimistic independent-job bound, power reaches 0.817 only for the e1+e26 G16 effect. It remains 0.535 for e1+e18, 0.536 for C at e1+e26, and 0.238 for C at e1+e18 (command C1 below).
- `[hypothesis]` A direct probe can decide the retained cross-operand effect because it replaces the 16-test family with one preregistered contrast and observes bit-4 coherence directly.
- `[computed]` That single contrast has 0.843 power at α=0.05, 11 regions, retained effect 0.258945, and measured paired Kingston scatter 0.260543. This power transfers only if the direct estimator’s scatter is no larger than that retained scatter (command C1).
- `[proved]` Any submission still requires a new written case, binding dry run, and owner approval (`AGENTS.md:146-155`, `AGENTS.md:176-186`).

## Claims under review

1. **Kingston leaves A5-242 unresolved: confirmed.**

   - `[measured]` G16 control reads −0.0487 ± 0.0443 for e1+e26 and −0.0146 ± 0.0378 for e1+e18 (`docs/design/pathion-kernel-map-orientation-merged.md:167-184`).
   - `[measured]` Neither preregistered falsifier fires (`docs/design/pathion-kernel-map-orientation-merged.md:186-196`).
   - `[computed]` The run has power 0.424 and 0.217 for the two retained G16 effects at α=0.003125. It therefore cannot resolve either effect reliably, especially e1+e18 (C1).
   - `[measured]` Ledger row A5-242 correctly remains open (`docs/evidence/a5-exceptional-fibers/ledger.tsv:241`).

2. **Two rerun jobs resolve the retained effect: falsified as an unconditional claim.**

   - `[computed]` Optimistic independent-job power is 0.817, 0.535, 0.536, and 0.238 for the four relevant G16/C tests. Perfectly correlated repeats add zero power (C1).
   - `[computed]` Independent-region requirements are 18, 26, 26, and 45. Kingston supplied 11 regions (C1; `docs/design/pathion-kernel-map-orientation-merged.md:143-150`).
   - `[measured]` The power table transported scatter 0.083/0.082 into a run that measured G16 scatter 0.147/0.125 and C scatter 0.123/0.129 (`docs/design/pathion-kernel-map-orientation-merged.md:223-225`).
   - `[computed]` Two identical 17-PUB jobs cost about 22.3 planned seconds or 28 seconds at the measured billing ratio. Cost is acceptable; power is the blocker (`docs/design/pathion-kernel-map-orientation-merged.md:31-38,143-150`).

3. **A5-242 is a device question admissible to IBM: confirmed, without submission authority.**

   - `[proved]` A5-606 identifies each twin as the primary multiplied by e16, equivalent to exchanging bit-4 states; the twin-primary difference carries no algebraic information (`docs/evidence/a5-exceptional-fibers/ledger.tsv:592`).
   - `[proved]` The orientation design asks whether the character gap follows the orientation qubit, compiled SELECT, or physical qubit (`docs/design/pathion-kernel-map-orientation-bit.md:21-24`; `gororoba_quantum/pathion_kernel_map_orientation.py:15-39`).
   - `[proved]` IBM accepts a smaller circuit when the question concerns the device itself (`AGENTS.md:146-153`).
   - `[proved]` Admissibility supplies a route. It does not supply approval to submit (`AGENTS.md:154-164`).

4. **The mechanism is identifiable at 92–102 routed CZ: partly falsified.**

   - `[measured]` Depth does not erase all signal: ten Kingston regions retain visibility 0.32–0.47 and one retains 0.059 (`docs/design/pathion-kernel-map-orientation-merged.md:154-159`).
   - `[measured]` The merged estimator nevertheless fails to identify the mechanism because placement scatter expands to 0.125–0.147 (`docs/design/pathion-kernel-map-orientation-merged.md:223-225`).
   - `[measured]` DD and twirling can move the estimator, but their retained A/B arms also changed transpiler seed, CZ depth, and DD density (`results/live/2026-11-30T012150.797374Z/CASE-approval.md:66-91`).
   - `[hypothesis]` Routed depth preserves observability but does not make the merged Walsh estimator mechanism-identifying. A common-carrier direct coherence probe is required.

## Recommended design

### Question and primary statistic

- `[hypothesis]` Ask whether direct bit-4 coherence is greater under the e1+e18 SELECT carrier than under the e1+e26 carrier.
- `[computed]` Define the primary region-level contrast as
  `Δ = R(e1+e18, full) − R(e1+e26, full)`.
- `[computed]` The retained target is `Δret = +0.1034526 − (−0.1554926) = +0.2589452` (`docs/evidence/a5-exceptional-fibers/ledger.tsv:241`; C1).

### Circuits and schedule

- `[proved]` Use six logical qubits: five data qubits and one selector. Data bit 4 is the Ramsey probe (`gororoba_quantum/pathion_kernel_map.py:181-215`; `gororoba_quantum/pathion_kernel_map_orientation.py:34-58`).
- `[hypothesis]` Initialize bit 4 in `|+X⟩`; initialize the other five qubits in fixed computational states. Apply the operand’s SELECT diagonal, remove its known ideal phase with a virtual Z, and read bit 4 in the Ramsey quadrature.
- `[proved]` Each full SELECT diagonal has 62 logical entangling gates. Existing independent routes use 94 CZ for e1+e26 and 77 CZ for e1+e18 (`docs/design/pathion-kernel-map-orientation-architecture.md:82-96`).
- `[hypothesis]` Synthesize both operands from one parameterized diagonal carrier. Permit operand-dependent RZ angles only. Require the same ordered native non-RZ sequence and the same scheduled times between operands and among all full-depth arms.
- `[measured]` Existing full merged controls route to 99 and 93 CZ; the retained maximum among merged roles is 102 CZ (`docs/design/pathion-kernel-map-orientation-architecture.md:145-159`; `docs/design/pathion-kernel-map-orientation-merged.md:42-50`).
- `[hypothesis]` Admit a common full carrier only when the offline dry run proves an exact routed count `T ≤ 102` and byte-equivalent ordered non-RZ schedules. Current records do not establish a common `T`; 102 is a ceiling, not a claimed carrier count.
- `[hypothesis]` Construct a half-depth control from the first 31 logical carrier entanglers, with its known ideal phase removed. Require its routed sequence to be an exact prefix of the full carrier.

### Arms and controls

- `[hypothesis]` Run each operand’s full-depth block in the order `+, −, null, −, +`. The four Ramsey arms therefore retain the required `+, −, −, +` order.
- `[hypothesis]` The `+` and `−` arms differ only in the final virtual analysis phase. Estimate the balanced signal from the two positive and two negative arms.
- `[hypothesis]` Prepare bit 4 in a Z eigenstate for the centered null while running the same full carrier. Its ideal Ramsey quadrature is zero.
- `[proved]` A centered null and `+, −, −, +` balance address position effects and incoherent offsets required by the hardware-probe rule (`docs/notes/algebra_circuit_rules.md:231-243`).
- `[hypothesis]` Run one joint-sign mutation per operand through the same carrier. The retained noiseless mutation test must show a changed bit-4 observable before hardware (`docs/notes/algebra_circuit_rules.md:213-218`; `gororoba_quantum/pathion_kernel_map.py:150-166`).
- `[hypothesis]` Run the half-depth block in `+, −, −, +` order for both operands. A smaller full-versus-half coherence loss tests depth scaling directly.
- `[hypothesis]` Include one `|0⟩`/`|1⟩` readout pair for bit 4 on every packed region. Use it to estimate the in-circuit assignment channel and to reject low-contrast regions.
- `[measured]` Readout correction has changed small positive raw nulls into −0.028 to −0.031 on Kingston, so a same-job pair is necessary (`results/live/PATHION_KERNEL_MAP_FINDINGS.md:344-372`).
- `[hypothesis]` Exclude DD from the primary design because DD changes the physical intervention.
- `[hypothesis]` Exclude twirling because it changes randomized gates, layering, and DD density. The retained A/B does not isolate twirling (`results/live/2026-11-30T012150.797374Z/CASE-approval.md:72-91`).
- `[hypothesis]` Reserve DD or twirling for a later mechanistic case after the direct contrast resolves.

### Size, shots, and cost

- `[computed]` Circuit count is 22 PUBs: ten full blocks including centered nulls, eight half-depth arms, two mutations, and two readout circuits.
- `[hypothesis]` Use 16,384 shots per PUB and the same 11 packed Kingston regions. Reducing shots would invalidate the measured-scatter power transfer.
- `[computed]` Linear scaling from 17 PUBs at 11.17 planned seconds gives 13.87 seconds. Scaling by the observed 14/11.17 billing ratio gives 17.38 seconds, or 4.70% of the brief’s 370 seconds (C1).
- `[proved]` A binding dry run must replace this cost estimate and prove the exact carrier schedule before any approval case (`AGENTS.md:154-164`).

### Preregistered rule

- `[hypothesis]` Use one primary two-sided one-sample t-test across regions at α=0.05. Do not place the null, mutation, half-depth, or readout admission checks in a post-hoc multiplicity family.
- `[hypothesis]` Support operand-dependent bit-4 decay when the 95% interval for `Δ` lies above zero and the full-depth loss exceeds the half-depth loss.
- `[hypothesis]` Falsify the retained sign when the 95% interval lies below zero.
- `[hypothesis]` Refute replication at the retained size when the interval contains zero but excludes `Δret=0.2589452`.
- `[hypothesis]` Report a smaller positive effect when the interval excludes both zero and `Δret`.
- `[hypothesis]` Report unresolved when the interval contains both zero and `Δret`.

### Admission and falsifiers

- `[hypothesis]` Refuse submission when either operand differs in ordered native non-RZ sequence, timing, layout, or routed CZ count.
- `[hypothesis]` Void the reading when fewer than 11 regions retain Ramsey visibility above 0.05.
- `[hypothesis]` Void the reading when the readout pair’s assignment contrast falls below 0.5 or correction changes the primary sign.
- `[hypothesis]` Void the reading when the null’s 95% interval leaves `±Δret/4 = ±0.06474`.
- `[hypothesis]` Void the reading when the mutation fails to move the observable in its noiselessly predicted direction.
- `[hypothesis]` Falsify the compiled-depth mechanism when the admitted full-depth loss does not exceed the half-depth loss.
- `[hypothesis]` Withdraw the 0.843 power claim when the observed paired region scatter exceeds 0.260543.
- `[computed]` This design can distinguish the retained effect from zero with 0.843 power under its scatter assumption. The merged design’s corresponding power is 0.217 for e1+e18 after Holm correction (C1).

## Ranked defects

1. **Power transports variance from the wrong circuit contrast.**

   - `[proved]` `diff_cm` uses primary-minus-twin scatter as a stand-in for control-minus-move scatter (`docs/evidence/pathion-kernel-map/orientation-bit/orientation_bit_analysis.py:619-630`).
   - `[measured]` Kingston measures materially larger C and G16 scatter (`docs/design/pathion-kernel-map-orientation-merged.md:223-225`).
   - `[computed]` Consequence: nominal 0.926/0.644 power becomes approximately 0.424/0.217 for G16 at measured scatter (C1).

2. **The architecture replay reproduces stale power inputs instead of validating them.**

   - `[proved]` `power_cells` reads the committed `power.json` and exposes no measured-scatter input (`docs/evidence/pathion-kernel-map/orientation-architecture/orientation_architecture.py:301-325`).
   - `[proved]` CI checks reproducibility of that file, not transport validity (`ci/gates.json:7064-7072`).

3. **The parent case violates the binding balance-and-null rule.**

   - `[proved]` The parent alternates adjacent arms instead of `+, −, −, +` (`docs/design/pathion-kernel-map-orientation-bit.md:351-366`).
   - `[proved]` It substitutes an in-circuit zero character for a separate null (`docs/design/pathion-kernel-map-orientation-bit.md:397-398`).
   - `[proved]` The repository rule requires both balance and a null arm (`docs/notes/algebra_circuit_rules.md:238-243`).

4. **Merged floor bands were selected after the data.**

   - `[proved]` The approved case omitted merged floors, and the analyst selected them from the executed circuits (`docs/design/pathion-kernel-map-orientation-merged.md:198-206`).
   - `[measured]` The alternative floors changed no verdict and shifted p-values by at most 0.04 (`docs/design/pathion-kernel-map-orientation-merged.md:208-214`).
   - `[proved]` The procedure still violates the rule that binds a decision prediction into the approved case (`docs/notes/algebra_circuit_rules.md:251-253`).

5. **Admission demanded more regions than sampled calibrations could pack.**

   - `[proved]` The exact sampled maxima are 11, 13, and 13 while the check requires 14 (`docs/design/pathion-kernel-map-orientation-architecture.md:69-78`; `scripts/pathion_kernel_map_orientation_check.py:21-24`).
   - `[proved]` The check fails closed, but the feasibility bound arrived after design rather than before submission planning.

6. **The evidence table overstates its coverage.**

   - `[proved]` The document claims one row per measured Pathion reading (`docs/evidence/pathion-kernel-map/evidence_pivots.md:1-3`).
   - `[proved]` It excludes collected orientation, Gram, and complex-map families because their table families are absent (`docs/evidence/pathion-kernel-map/evidence_pivots.md:53-91`).
   - `[proved]` CI reproduces this incomplete table without testing the stated coverage invariant (`ci/gates.json:7074-7083`).

7. **Equal CZ counts remain an accepted proxy outside specialized checks.**

   - `[measured]` Marrakesh pair A has equal counts and different ordered schedules (`docs/evidence/a5-mutation-label-swap/README.md:42-53`).
   - `[proved]` The merged case checks schedule identity only for its xtwin/control pair (`docs/design/pathion-kernel-map-orientation-merged.md:42-50`).
   - `[hypothesis]` A generic ordered-skeleton gate would retire this failure class.

8. **The IQM estimator omits shared-null covariance from cross-reading comparisons.**

   - `[proved]` Each estimate adds operand and null variances independently (`gororoba_quantum/a5_complex_kernel_decision.py:135-140`).
   - `[measured]` All three estimates share one null, and s124 misses the case prediction by 5.64 standard errors (`docs/evidence/a5-exceptional-fibers/hardware-reinterpretation-audit.md:42-43,55-56`).

## Retained design antipatterns

| Rank | Antipattern and record | Mechanism and dimension | Pre-submit check | Existing carrier |
|---:|---|---|---|---|
| 1 | `[measured]` Power used retained per-replica scatter 0.083/0.082; Kingston measured 0.125–0.147 (`orientation-merged.md:223-225`). | Estimator/covariance/power: variance is circuit- and contrast-specific. | Recompute power from the exact estimator and bound repeat correlation. | `[proved]` Arithmetic replay exists; measured-scatter transport does not (`orientation_architecture.py:301-325`). |
| 2 | `[measured]` Full IBM maps at 136–173 CZ retain visibility 0.09–0.24; 18–27 CZ blocks recover the signs (`PATHION_KERNEL_MAP_FINDINGS.md:50-66`). | Device/depth/placement: compounded noise destroys the carrier before algebra is read. | Reject any design whose calibrated model or predecessor visibility misses its fixed floor. | `[proved]` Post-run 0.05 dead-region rule exists; a pre-submit visibility gate is absent from the cited orientation check. |
| 3 | `[measured]` Equal Marrakesh CZ counts hide different order (`a5-mutation-label-swap/README.md:42-53`). | Compile/schedule: coherent response depends on order and timing, not count. | Compare ordered native skeletons and scheduled start times. | `[proved]` Specialized xtwin check exists; no cited generic gate covers all A/B arms. |
| 4 | `[measured]` DD arms recompiled 8 CZ deeper, and twirling changed DD pulse density 4.16-fold (`CASE-approval.md:72-81`). | Coherent-control/schedule: the intervention and carrier change together. | Reuse one fixed ISA; vary only the intended transformation. | `[proved]` The retained record now prescribes this at `CASE-approval.md:89-91`; it does not show an enforcement gate. |
| 5 | `[measured]` Kingston readout correction moves raw nulls +0.007 to +0.009 into −0.028 to −0.031 (`PATHION_KERNEL_MAP_FINDINGS.md:344-352`). | Estimator/readout: an external confusion matrix can overcorrect the in-circuit channel. | Run a same-job, same-placement readout pair. | `[hypothesis]` The cited records propose this control; the current design lacks it. |
| 6 | `[proved]` Merged floors were bound after collection (`orientation-merged.md:198-206`). | Preregistration/analysis: an analyst can select the decision surface after seeing the data. | Hash floors and predictions into the approved case. | `[proved]` The rule already requires this (`algebra_circuit_rules.md:251-253`). |
| 7 | `[measured]` Tuna-17 executed a requested `+,−,−,+` contrast as `+,−,+,−` (`algebra_circuit_rules.md:231-234`). | Provider/order: position effects alias into the signed response. | Verify provider timestamps and batch order before interpreting. | `[proved]` The rule already carries this check. |
| 8 | `[measured]` Tuna drifted −0.1696 against a 0.02 limit; the replacement series treated drift as a covariate, then failed its null at z=4.19 (`PATHION_KERNEL_MAP_FINDINGS.md:142-166`). | Device/preregistration/analysis: a stop condition became a model term while a decisive null failed. | Freeze stop rules and require the null before reading the signal. | `[proved]` The null and order rule exists (`algebra_circuit_rules.md:238-243`). |
| 9 | `[proved]` The proposed Tuna “1-CZ” null needs at least 3 CZ and routes to 12 CZ on the retained map; its 6-CZ alternative was unresolved (`ledger.tsv:186`). | Routing/design feasibility: the named physical test cannot be built as specified. | Compile the exact role map before naming depth or power. | `[proved]` The retained ledger records the correction; prevention remains case-specific. |
| 10 | `[measured]` IQM s124 lies 5.64 SE from its prediction while all estimates share the s808 null (`hardware-reinterpretation-audit.md:42-43,55-56`). | Estimator/covariance/decision threshold: a broad tolerance hides a prediction failure, and shared subtraction correlates readings. | Test the bound prediction and carry full shared-null covariance. | `[proved]` The case replay gate binds files but does not repair the rule (`ci/gates.json:3761-3767`). |
| 11 | `[measured]` Ascella mirror admission fails 9/46 against allowance 4 (`PATHION_KERNEL_MAP_FINDINGS.md:225-237`). | Device/placement/calibration: one anchor mesh contaminates every normalized slot reading. | Use several anchor seeds per slot and require mirror admission first. | `[measured]` Fresh anchors range 0.84–1.05 versus retained 1.082 (`PATHION_KERNEL_MAP_FINDINGS.md:447-452`). |
| 12 | `[proved]` Ascella analysis initially read model-predicted correction as corrected data; the model explains about one tenth of variance (`PATHION_KERNEL_MAP_FINDINGS.md:244-250`). | Analysis stage/model attribution: modeled output substitutes for measured correction. | Compare residual variance and failing-pair classification before claiming remediation. | `[proved]` The record retracts the claim; a generic gate is not cited. |
| 13 | `[proved]` Three Ascella requests compile differently between simulator and QPU; the mesh-identity rule was amended after simulation (`PATHION_KERNEL_MAP_FINDINGS.md:432-436`). | Platform/preregistration: a control was redefined after its first result. | Compare platform-specific compiled meshes before binding the case. | `[proved]` The replay now checks each platform separately; the first case did not. |
| 14 | `[proved]` Current measured families are omitted while the evidence table claims complete measured coverage (`evidence_pivots.md:1-3,53-91`). | Analysis stage/evidence retention: new results disappear from cross-record synthesis. | Fail when any collected Pathion group lacks a table adapter or explicit scoped exclusion. | `[proved]` The present gate reproduces the omission (`ci/gates.json:7074-7083`). |

## Conjectures from retained bit-4 structure

1. **Placement-local anti-mode**

   - `[computed]` Kingston per-region G16 gaps correlate `r = −0.828981`; the paired e1+e18-minus-e1+e26 scatter is 0.260543 (C2).
   - `[hypothesis]` A placement-local coherent or scheduling mode enters the two Walsh gaps with opposite sign because their support weights differ.
   - `[hypothesis]` Falsifier: a common-carrier direct probe preserves the anticorrelation and scatter.
   - `[computed]` Cheapest test: regress the retained gaps against ordered schedule features, idle exposure, and calibration. It uses zero QPU seconds.

2. **Fez twin differences are compile artifacts**

   - `[proved]` A5-606 removes algebraic information from the twin-primary difference (`ledger.tsv:592`).
   - `[measured]` Fez primary and twin used separate compiles, while Kingston’s matched xtwin differences shrink to −0.0064 and −0.0096 (`ledger.tsv:241`; `orientation-merged.md:173-174,181-182`).
   - `[hypothesis]` The larger Fez difference follows schedule divergence rather than bit-4 state exchange.
   - `[hypothesis]` Falsifier: a schedule-matched Fez state exchange reproduces the old gap.
   - `[hypothesis]` Cheapest test: replay retained ISA schedules through a deterministic coherent-response model before considering hardware.

3. **The positive nullity-12 Fez gap is calibration-local**

   - `[measured]` Fez e1+e18 reads +0.103, while Kingston control reads −0.015 and matched xtwin reads +0.005 (`ledger.tsv:241`; `orientation-merged.md:170,182`).
   - `[hypothesis]` The positive Fez gap belongs to one calibration’s schedule response rather than a stable operand law.
   - `[hypothesis]` Falsifier: a common-carrier direct probe gives a positive e1+e18-minus-e1+e26 contrast on another calibration or device.
   - `[hypothesis]` Cheapest test: the proposed one-job direct probe after offline schedule proof.

4. **The sign reversal has a depth threshold**

   - `[measured]` Full maps at 136–173 CZ show operand-dependent collapse; 18–27 CZ blocks restore high-contrast algebraic signs (`PATHION_KERNEL_MAP_FINDINGS.md:54-66`).
   - `[hypothesis]` The bit-4 reversal emerges only after a depth threshold and therefore reflects compiled schedule dynamics.
   - `[hypothesis]` Falsifier: the half-depth direct carrier already reproduces the full contrast.
   - `[hypothesis]` Cheapest test: the full/half-depth arms in the proposed job, preceded by a deterministic noise-model ladder.

## Deterministic calculations

`C1` — `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 python3`, using the repository’s two-sided noncentral-t formula (`orientation_bit_analysis.py:574-587`):

```text
G16 e1+e26: one=0.424 two_rho0=0.817 two_rho1=0.424 regions=18
G16 e1+e18: one=0.217 two_rho0=0.535 two_rho1=0.217 regions=26
C e1+e26:    one=0.218 two_rho0=0.536 two_rho1=0.218 regions=26
C e1+e18:    one=0.087 two_rho0=0.238 two_rho1=0.087 regions=45
direct: delta=0.258945201500 sd=0.2605425099 n=11 alpha=.05 power=0.843219
22 PUBs: scaled_plan=13.87 s; scaled_observed_rate=17.38 s
```

`C2` — deterministic reconstruction from `results/live/2026-11-28T053047.595383Z/collect.json`, using the conditional contrast at `gororoba_quantum/pathion_kernel_map.py:227-235`:

```text
e1+e26 mean=-0.0486902 sd=0.1470558
e1+e18 mean=-0.0145584 sd=0.1253145
paired e18-e26 mean=+0.0341318 sd=0.2605425 se=0.0785565 t=0.434487
corr=-0.828981 covariance=-0.015277
```

`C3` — final containment check:

```text
$ git status --short
$ git diff --stat
$ git log -1 --format='%H %s'
6014db5c2064921c5345cb1cf91fed6abd932f5e Merge pull request #1108 from Oichkatzelesfrettschen/tuna17-inventory-remaining-reads
```

- `[proved]` The checkout remains unchanged.
- `[proved]` The review used local reads and deterministic computation only. It performed no provider access, submission, API read, network action, or cloud-resource start.
