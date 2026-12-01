I'll start by reading the required guides and the checkout's AGENTS.md.

The shell is restricted to `pwd`/`ls`; `git`, `rg`, and `python3` are denied by the harness despite the brief authorizing them. I'll work with `read`/`grep`/`glob`, do arithmetic by hand, and mark tool-computed items honestly. Let me read the core records.

I have the full picture. I'll write the report now.

---

# Red team of A5-242 next step (pool row QPU-80) and antipattern mining

**Tooling note (recorded, not a finding of the code).** The harness denied `git`, `rg` and `python3`
(`Permission denied: shell` for every external binary; only `pwd` and bare `ls` ran), and denied the workspace
`AGENTS.md` and `gororoba-infrastructure/reference.md` as `external_directory`. So `git log -1` did not run, and the two
external guides were unreachable. Power numbers below are hand arithmetic (normal approximation to the noncentral t),
marked `computed by hand`; no tool-computed number is claimed. The checkout `AGENTS.md` (read) governs.

## Claims under review

**1. The kingston run leaves A5-242 unresolved, not refuted — CONFIRMED (measured).**
`docs/design/pathion-kernel-map-orientation-merged.md:152-160` states the verdict "A5-242 reads unresolved. None of the 16
tests rejects; the smallest nominal p is 0.037". `:186-196` records both row falsifiers as "not fired": replication with
opposite sign (G16 ctrl e1+e18 = -0.015 ± 0.038 against retained +0.103, t -0.39, `:188-190`) and reading (ii) (`:192-194`).
The claim's own falsifier — "a preregistered falsifier the run fires" — is empty. Confirmed.

**2. A two-job rerun of the same merged design resolves the retained effect — FALSIFIED (computed by hand).**
The power table (`merged.md:80-84`, `:130-139`) uses per-replica scatter 0.083/0.082; the run measured region scatter
0.147/0.125 (`merged.md:223-226`). The noncentrality parameter ncp = δ·√n/σ, n = 11 regions:

| operand | δ (retained) | σ nominal | σ measured | ncp nominal → power | ncp measured → power (hand) |
|---|---|---|---|---|---|
| e1+e26 | 0.155 | 0.083 | 0.147 | 6.19 → 0.926 | 3.50 → ≈0.40 |
| e1+e18 | 0.103 | 0.082 | 0.125 | 4.17 → 0.644 | 2.73 → ≈0.19 |

(two-sided α = 0.05/16, df = 10, t_crit ≈ 3.9; normal approximation to the noncentral t). Two jobs at rho = 0 multiply ncp
by √2 → ≈0.74 and ≈0.50; at rho = 1 no gain. Cross-check: the scatter ratio (0.082/0.125)² = 0.43 maps 11 regions to ≈4.7
effective regions, matching the dead-region table's "7 regions 0.245, 5 regions 0.108" (`merged.md:130-139`). Cost: the run
charged 14 s (`merged.md:148`); a two-job rerun ≈ 28 s against 370 s free, so cost is not the blocker — power is. Falsified.

**3. A5-242 is a device question (A5-606), so an IBM job is admissible — CONFIRMED (inference).**
`AGENTS.md:151-153`: IBM serves 16+ qubits, "or a smaller run whose question concerns the device itself". The merged design
is 6 qubits. `bit.md:21-24`: "The observable is a property of the device's realization of the circuit… the case tests the
device." `ledger.tsv:592` (A5-606): the twin-primary difference "measures a state-dependent error of that qubit and carries
no algebraic information." No statement in either row says the bit-4 difference carries algebraic content. Confirmed, with
the caveat A5-606 itself records: "not covered: the compiled circuits themselves, whose SELECT may route the twin
differently" (`ledger.tsv:592`).

**4. The operand-dependent decay is identifiable at 92–102 routed CZ — WEAKENED (measured, falsifier misses but the claim
does not hold).**
The falsifier named is "retained visibilities too low"; the merged run measured visibility 0.32–0.47 on ten regions
(`merged.md:156-159`), adequate and far above the full-map 0.09–0.35 (`PATHION_KERNEL_MAP_FINDINGS.md:17-25`). So the
visibility falsifier does not fire. But the identifiability claim still fails, on scatter not visibility: the measured
region scatter 0.147/0.125 puts the retained effect (0.155/0.103) below 1 SE per region (`merged.md:223-226`), so the
hypothesis is identifiable only for a larger effect or more regions. Depth is not the binding limit; scatter is.

## Decision

**Recommend a different design, not a rerun, not close.** Close-at-unresolved is the defensible bound if the owner wants
no new spend (the row is not refuted; the retained effect is a post-data winner's-curse selection, `bit.md:165-167`). A
two-job rerun is the one option to reject: it is underpowered at the measured scatter (claim 2). The merged G16 design is
also structurally confounded — the +,−,−,+ arm order and null arm were knowingly dropped for the 24-PUB cap and "the
in-circuit zero character as the null" (`bit.md:397-398`), which the hardware-probe rule
(`algebra_circuit_rules.md:238-243`) says lets a position effect and an incoherent offset pass for a signed response.

### Recommended design: bit-4 coherence under matched operand schedules (direct device probe)

The repository already carries both mechanisms to borrow: `gororoba_quantum/conditional_ramsey.py` (a rank-three
conditional Ramsey that reads a qubit's phase/decay under a conditional idle, with in-circuit |0>/|1> assignment
calibration, `conditional_ramsey.py:1-51,141-176`) and `scripts/iqm_idle_schedule_probe.py` (idle T1/T2 over a compiled
ALAP/ASAP schedule, `iqm_idle_schedule_probe.py:1-43`).

- **Question.** Does the bit-4 (orientation-phase) physical qubit decay (T1) and dephase (T2*) at a rate that differs
  between the compiled SELECT schedules of e1+e26 (m = 27, nullity 4) and e1+e18 (m = 19, nullity 12)?
- **Register and placement.** The merged six-qubit layout, the same 11 kingston regions (spider(2,2,1) pinned tile,
  `merged.md:57-70`). Probe = the physical qubit of data bit 4 per region (`regions.json`,
  `orientation-bit-merged-kingston/`).
- **Circuits.** Ramsey arm: probe in |+>, wait T (at ≈ T2 of that qubit), read <X> and <Y> (two quadratures); during T the
  five other data qubits execute the operand's merged diagonal + CX fan as a schedule. T1 arm: probe in |1>, schedule runs,
  read P(1) and fit A exp(−T/T1) over 3–4 delays. In-circuit |0>/|1> readout-pair calibration circuits
  (`conditional_ramsey.py:141-176`).
- **Arms in +,−,−,+ order:** [e26 schedule, e18 schedule, e18 schedule, e26 schedule] within one calibration. **Null arm:**
  bare idle (no diagonal) — the qubit's intrinsic T1/T2. **Mutation control:** the cocycle-free (unsigned) SELECT; the ideal
  Ramsey/T1 law is independent of the sign table, so the mutation confirms the two operand schedules are not accidentally
  the same schedule.
- **Schedule matching between arms (in):** one transpiler seed/ISA across every arm, and an ordered-CZ-skeleton equality
  check, not a count — the DD A/B lesson (`CASE-approval.md:66-89`) and the label-swap record ("a count is not enough:
  ibm_marrakesh matched the pair-A count and not its order", `a5-mutation-label-swap/README.md:42-53,67`).
- **Readout and coherent-error controls.** DD (XX) in, as a *separate* arm: the retained A/B showed DD restores pair B
  9.75→12.04 and twirl removes the residual 0.075→0.007 (`CASE-approval.md:23-28`). Gate and measurement twirling each as
  their own arm, not folded into DD, because the retained A/B could not attribute the effect ("no twirl-only arm… the
  twirled arm changes the decoupling schedule as well", `CASE-approval.md:53-55,79-81`). Readout pair in (above).
- **Shots, seconds.** 16,384 shots/PUB; the readout is single-qubit, so the scheduled duration is dominated by the operand
  schedule's idle windows, near the merged charge of ≈14 s per job. A 2-operand × (Ramsey+T1) × null × mutation × (DD /
  twirl / none) design fits ≈1–2 jobs, ≈15–35 s against 370 s.
- **Power.** Single-qubit Ramsey contrast carries shot noise ≈ 1/√(2·16384) ≈ 0.006, and the rate is a slope over delays, so
  its SE is far below the merged G16 region scatter (0.125–0.147). Power at the measured scatter is therefore not the
  binding limit here (hypothesis — the T2/T1-rate SE must be computed from the qubit's live T1/T2 at the dry run).
- **Preregistered rule.** Reject "operand-dependent decay" iff the fitted T1 (and T2*) rate of the bit-4 qubit differs
  between the e26 and e18 schedules by > k combined SE (k = 3), with the null arm fixing the intrinsic rate and the mutation
  control confirming the schedules differ. **Falsifiers:** (a) the two operand schedules compile to one CZ skeleton — no
  schedule difference, hypothesis untestable at that calibration; (b) rate difference within k SE — decay is not
  operand-dependent, refuting the mechanism and leaving readout asymmetry as the explanation.
- **What it decides that merged cannot.** A null rate difference refutes the operand-dependent-decay mechanism directly; a
  real difference confirms it with the intrinsic coherence separated by the null arm. Neither is reachable from the G16
  contrast, whose exchange test D has power 0.12–0.33 for the predicted asymmetry size and whose C sits behind a floor band
  (`bit.md:234-236`).

## Antipattern mining (the harvest)

Each entry: records (path, quantity), mechanism, dimension, the check that would have caught it, and whether a `ci/` gate
or `AGENTS.md` rule already carries it. Ranked by consequence.

1. **Power planned from per-replica scatter (not region scatter).** `merged.md:80-84` uses 0.083/0.082; `bit.md:197-206`
   admits "a weak estimate from five replicas" (two dead of five); the run measured 0.147/0.125 (`merged.md:223-226`).
   *Dimension:* estimator. *Mechanism:* the retained scatter is 5-replica, and the operands were chosen post-data as the
   largest effects (`bit.md:165-167`), so the scatter underestimates and the effect overestimates. *Catch:* require the
   power plan to state the scatter's degrees of freedom and re-plan at the binding dry run's measured region scatter. *Gate:*
   none; `AGENTS.md:160-163` (calibration is a property of the run) is adjacent but does not force a measured-scatter re-plan.

2. **Admission minimum above the reachable region count.** `architecture.md:69-78`: the exact maximum of disjoint,
   guard-separated embeddings is 11/13/13, so "the admission minimum of 14 regions in
   `scripts/pathion_kernel_map_orientation_check.py` is unreachable on those three sampled calibrations"; open item
   `:233`. *Dimension:* placement/cost. *Mechanism:* the minimum is a geometric tile count, not bounded by the packing
   program. *Catch:* gate the admission minimum against `M.max_packing` at the binding dry run. *Gate:* none.

3. **Readings formed after the data.** `ledger.tsv:241` ("reading formed after the data"); the hypothesis "the orientation
   qubit decays at an operand-dependent rate" was written after the fez run. *Dimension:* preregistration. *Mechanism:*
   post-hoc selection of the effect and its direction. *Catch:* preregister the reading, its falsifier and the effect size
   before the run. *Gate:* none directly; `algebra_circuit_rules.md:213-253` requires the mutation test and preregistered
   arms, but no gate blocks a post-hoc reading from entering a ledger row.

4. **Equal CZ count taken for equal schedule.** `a5-mutation-label-swap/README.md:42-53` ("Equal CZ counts do not show a
   shared schedule"; fez pair A "counts differ (136 vs 117), order differs"); `CASE-approval.md:66-80` (the DD arm
   recompiled deeper, 157 vs 149 CZ, "beyond a reordering of commuting CZ gates"). *Dimension:* device/schedule.
   *Mechanism:* a recompiled arm changes idle windows and the coherent/dephasing exposure while keeping or nearby-matching
   the count. *Catch:* compare the ordered CZ skeleton per arm (now `a5_mutation_label_swap.py`'s
   `ordered_skeleton_equal`). *Gate:* the check exists post hoc in the label-swap record; it is not in the admission check
   for a live A/B.

5. **Confounded A/B arms (two controls changed at once).** `CASE-approval.md:50-55,79-81`: "DD alone restores… twirling…
   removes" is retracted to "one of two candidates, the other being the denser decoupling", because each arm compiled under
   its own seed and the twirl arm re-layered the DD schedule. *Dimension:* preregistration/design. *Mechanism:* arms differ
   in more than the intended control, so the attribution is unidentified. *Catch:* one-control-at-a-time arm design with one
   ISA across arms. *Gate:* none; the follow-up (`CASE-approval.md:61-64`) is proposed, not built.

6. **Floors chosen after the run.** `merged.md:198-214` ("The case did not specify floors for the merged circuits… the
   analyst chose the floors"); the choice moves p by up to 0.04. *Dimension:* analysis-stage/preregistration. *Mechanism:*
   the floor-band edges are post-hoc, so C's rejection boundary is not preregistered. *Catch:* bind the floor-generation
   command to the approved case (as `cases.json` binds a prediction, `algebra_circuit_rules.md:251-253`). *Gate:* none for
   the merged case's floors.

7. **A shared null correlating subtracted estimates.** `hardware-reinterpretation-audit.md:43` (A5-669 s124: "the three
   subtracted estimates share one null reading"); `PATHION_KERNEL_MAP_FINDINGS.md:103-125` (A5-229: the nullity-8/12
   readings ride on the sign-forced blocks, so the informative part is block k0 alone). *Dimension:* estimator.
   *Mechanism:* a difference of two estimates that share a null carries the shared component's error and cancels
   information. *Catch:* enumerate shared readings in a difference estimator before the run. *Gate:* none; ledger rows
   A5-229/A5-230/A5-241 record it post hoc.

8. **Winner's curse on operand selection.** `bit.md:165-167` ("the two operands were chosen after the data as the largest
   retained effect… carry a winner's curse"). *Dimension:* estimator/preregistration. *Mechanism:* the largest observed
   effect over-estimates the true effect. *Catch:* preregister the operands or shrink the effect estimate for selection.
   *Gate:* none.

9. **Separate compiles for arms that must be one schedule.** `ledger.tsv:592` (A5-606: retained twins are "separate
   compiles (155 against 167 CZ)… not a pure state exchange on hardware"); `CASE-approval.md:66-80`. *Dimension:*
   device/schedule. *Mechanism:* the bit-flip control is a different circuit, so it does not isolate the qubit exchange.
   *Catch:* fix one seed/ISA across the control and treated arm (the CASE-approval follow-up, `:89`). *Gate:* none.

## Conjectures (each with falsifier and cheapest test)

**C1 (strongest).** The retained bit-4 gap is asymmetric readout plus a coherent idle component, not an operand-dependent
T1/T2 rate. Evidence: DD restores pair B 9.75→12.04 and twirl removes the offset (`CASE-approval.md:23-28`); the merged,
shallower run's gap shrank ~7-fold (0.103→−0.015, `merged.md:188-190`); D at e1+e18 (−0.0096, p 0.037) matches the
asymmetric-readout model −0.012 (`merged.md:218-220`). *Falsifier:* a direct T1/Ramsey of the bit-4 qubit under each
operand schedule shows a real rate difference. *Cheapest test:* re-analyze the retained kingston full-map raw
(`2026-11-07T042346.084449Z`) for the readout-corrected bit-4 Walsh gap — zero QPU.

**C2.** The sign structure (nullity-4 negative, nullity-12 positive) follows the compiled SELECT's CX fan (m = 27 bits
0,3,4 vs m = 19 bits 0,1,4), not the qubit. Evidence: the full-map operand-dependent collapse rides the selector's path to
bit 3 (`PATHION_KERNEL_MAP_FINDINGS.md:54-60`). *Falsifier:* the gap persists when m's bit pattern changes but the qubit is
held. *Cheapest test:* already partly measured — the merged swap unit (bit 4 moved to the physical qubit of bit 1) read
G16 swap −0.047 vs ctrl −0.049 at e1+e26 (`merged.md:175-176,195-196`), i.e. the gap followed bit 4, not the qubit.

**C3.** The merged run's nullity-12 flip to −0.015 is a per-run calibration transient, so the retained +0.103 will not
replicate on any single future calibration. *Falsifier:* a rerun on one calibration reproduces +0.103 at > 3 SE.
*Cheapest test:* regress the merged run's 11 region gaps on the bit-4 readout error (already computed, Pearson r +0.37
e1+e26 / −0.16 e1+e18, `merged.md:221-222`) — extend to e1+e18's sign flip to see if readout error explains the sign.

## Defects (file:line)

- `merged.md:80-84` vs `:223-226` — the Power section states 0.926/0.644 with no measured-scatter correction; the correction
  lives only in Findings, so a reader of the Power section is misled about the run's power.
- `merged.md:200-204` — floors unspecified for the merged circuits, a preregistration gap the case itself names.
- `bit.md:397-398` — the +,−,−,+ order and null arm are knowingly dropped for the 24-PUB cap, violating
  `algebra_circuit_rules.md:238-243`; the merged run inherited this deviation.
- `CASE-approval.md:50-55` vs `:66-89` — the headline Reading attributes causality ("DD restores", "twirl removes") that the
  Correction then retracts to "one of two candidates"; the overclaim precedes the post-hoc record.
- `a5-mutation-label-swap/README.md:38` (L7 "confirmed on ibm_fez: every replica of e_1 + i e_3 carries 136 CZ") vs
  `:46-48` — on fez the complex circuit and its real twin do not share a schedule ("counts differ, order differs"), so the
  matched-schedule requirement is unmet on the very device the successor would run; the file flags this at `:67` but the L7
  "confirmed" wording overstates.
- `architecture.md:69-78,233` — the admission minimum of 14 regions in the check script is unreachable under the sampled
  calibration exclusions; the check carries a minimum no packing program can satisfy.
- `evidence_pivots.md:61` — the merged run is "a collected run of a group without a table family", so A5-242's reading is
  absent from `evidence_table.csv` and pivot d; the cross-record machinery does not cover the row that matters.

**Bottom line.** Claim 1 confirmed, claim 3 confirmed, claim 2 falsified, claim 4 weakened. Recommend a direct bit-4
coherence probe (conditional Ramsey + T1 under matched operand schedules) as the next step; reject the two-job rerun on
measured-scatter power; treat close-at-unresolved as the defensible bound. The harvest's two highest-consequence
antipatterns — power planned from per-replica scatter, and one-ISA-not-enforced confounded arms — are the ones a future
case must gate before submit, and no `ci/` gate or `AGENTS.md` rule currently carries either check.
