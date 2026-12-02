# PR 1114 review

The arithmetic result survives. The causal interpretation does not. The six runs show a gap in untreated arms and its absence in two treated arms; they do not isolate XX decoupling or device identity.

## Ranked findings

1. **SERIOUS — `[proved, measured]` The “verified” section promotes a confounded association into a causal result.**

   README.md (`docs/archive/reviews/a5-242-redesign/README.md:24`) labels the finding verified, and lines 40–46 state that decoupling removes a device-dependent gap. Each arm instead uses a distinct transpiler seed: baseline `#266`, DD `#268`, and DD-plus-twirl `#270` (`record.json:33` in the three run directories). The source record states that the DD arm changes the relevant circuits from 149 to 157 CZ, while the twirled arm adds twirling and 4.16-times denser DD (CASE-approval.md (`results/live/2026-11-30T012150.797374Z/CASE-approval.md:66`)). Thus neither treated arm changes XX alone.

   The device comparison has the same problem. Fez, Kingston, and Marrakesh use seeds `#258`, `#260`, and `#262`, distinct placements, and distinct calibrations. Device identity is therefore confounded with compilation and placement.

   The narrowest supported statement is: **the untreated G16 gap is negative on Fez and two Kingston acquisitions, small on one Marrakesh acquisition, and absent in two separately compiled treated Kingston acquisitions. The responsible intervention and device dependence remain unresolved.**

   Settling check: compile one base ISA per operand, preserve its ordered non-`rz` skeleton and placement, and compare baseline against inserted XX under one calibration. Repeat the matched comparison across calibrations and devices before assigning a device effect. The proposed offline static-ZZ/dephasing sweep tests mechanism plausibility; it cannot establish a silicon cause.

2. **SERIOUS — `[proved, computed]` The reported paired tests pair replicas that lack cross-job identities.**

   g16_dd_reading.py (`docs/archive/reviews/a5-242-redesign/g16_dd_reading.py:87`) subtracts the two arrays positionally. The separate collect records expose member-level PUB metadata and unlabeled replica arrays; they provide no key connecting baseline replica `j` to treated replica `j`. Different transpiler seeds further defeat a circuit-level pairing interpretation.

   Recalculation gives:

   ```text
   dd_xx:       paired t=3.477; Welch t=3.054, p=0.0130
   dd_xx_twirl: paired t=3.073; Welch t=2.947, p=0.0197
   ```

   All 40,320 permutations of the positional pairing give `t=2.494..4.496` and `2.517..3.733`, respectively. The mean shifts remain visible, but the exact paired standard deviations, t-values, and the interpretation at README.md:42 (`docs/archive/reviews/a5-242-redesign/README.md:42`) lack a defined experimental pairing. Use independent-arm inference unless the record supplies a common blocking key.

3. **SERIOUS — `[proved]` The central computed record lacks the repository’s required replay gate.**

   AGENTS.md requires historical replays and record checks in `ci/gates.json`. The added script only prints JSON; it has neither `--check` nor a bounded fixture. `rg -n "g16_dd_reading" .` finds references only inside this review packet and finds no gate. A later source or retained-record change can therefore leave `g16_dd_reading.json` stale while CI remains green.

   Settling check: add a `--check` mode and an on-demand gate that compares the generated object with the retained JSON and rejects a perturbed input or coefficient.

4. **MODERATE — `[proved]` Two “Carried today” entries understate existing rules and gates, falsifying claim 4.**

   - README.md:99 (`docs/archive/reviews/a5-242-redesign/README.md:99`) marks post-run floors and bands as carried by “no” rule. algebra_circuit_rules.md (`docs/notes/algebra_circuit_rules.md:251`) already requires the approved case to bind the prediction that analysis decides against. The accurate disposition is “rule exists; merged case violated it; enforcement gate absent.”
   - README.md:98 (`docs/archive/reviews/a5-242-redesign/README.md:98`) says forced identities are merely “corrected in records.” The mutation rule at `algebra_circuit_rules.md:213–215` already requires the ideal observable to move, and `core-nhat-bias-loader-agreement` runs the forced-block mutation self-test at `ci/gates.json:7088`. A future-case census remains absent, so the correct disposition is “partial.”

   The remaining antipattern rows have records that show the stated mechanism, although several use shorthand rather than resolvable paths.

5. **SLOPPY — `[proved]` The claim-4 reconciliation label implies reviewer disagreement where the reports largely agree.**

   README.md:22 (`docs/archive/reviews/a5-242-redesign/README.md:22`) says “split.” Agy says “falsified as implemented,” Codex says “partly falsified,” GLM splits visibility from estimator identifiability, Grok says the rate remains unidentified, and DeepSeek says the claim does not hold. The shared verdict is: visibility survives, while the current estimator fails to identify decay. “Qualified failure; direct probe untested” records that consensus more faithfully.

## Claim dispositions

1. **Reconciliation fidelity — `[proved]` Mostly confirmed.** Claims 1–3 match all five reports. Claim 4’s evidence cell is faithful, while “split” is misleading compression.

2. **G16 computation — `[computed]` Confirmed arithmetically, qualified statistically.** The implementation matches `nhat_spectral.py`: both form Walsh coefficients, divide observed coefficients by the ideal coefficients, and compute `lambda_16 - lambda_0` per replica. An independent reader derived `c0=0.25`, `c16=-0.75` and reproduced every mean, SD, SE, and replica value within `4.92e-7`. The positional paired test remains unsupported.

3. **“Refocusable by XX decoupling, device dependent” — `[hypothesis]` Falsified as the narrowest supported wording.** Compilation, schedule, twirling density, placement, calibration, and device all move. The observational wording under finding 1 is narrower.

4. **Antipattern records and carriers — `[proved]` Falsified.** Rows 98 and 99 misstate existing carriers.

## Conjectures suggested by the data

- **`[hypothesis]` Schedule-local idle exposure controls G16 more strongly than operand nullity.** Falsifier: a fixed-base-ISA XX arm leaves G16 unchanged while a skeleton-only mutation moves it. Cheapest test: extract ordered skeleton and idle-window features from the retained ISA files and regress the six G16 means against them.

- **`[hypothesis]` The apparent device effect is a compile-and-placement effect.** Falsifier: schedule-conditioned repeats preserve a stable between-device offset across at least two calibrations per device. Cheapest test: fit the retained replicas with schedule and placement features, then test whether a device term retains explanatory value.

- **`[hypothesis]` Low or signed visibility drives G16 heteroscedasticity rather than its mean.** Falsifier: pooled-law and preregistered visibility-floor estimates retain both the same mean and scatter. Cheapest test: recompute pooled G16 and a threshold sensitivity table from the existing collect files.

## Verification boundary

`git diff --check origin/main...HEAD`, Python AST parsing, and JSON parsing pass. The exact Qiskit replay aborts before execution because the read-only harness exposes no writable temporary directory; the independent retained-law reconstruction supplies the numeric check. `git status` remains clean, and the review changed no file.
