I'll read the workspace guide, the reviews section, and this checkout's AGENTS.md, then check each claim against the cited records.

The checkout is at `6014db5`. QPU-80 is not in this tree under that name, so I'll locate the pool row and read the design records the brief cites.

The merged diagonal stays unresolved under its own rule, and a two-job rerun of it does not decide the retained gap. The step that can decide the decay hypothesis is a matched-schedule Hahn echo of the bit-4 wire. Checkout `6014db5c2064921c5345cb1cf91fed6abd932f5e`. No provider was called. The 370 s balance is the brief's `usage()` reading of 2026-11-30, not a new read. Powers below are `orientation_bit_analysis.power_at` (deterministic quadrature), alpha `0.05/16 = 0.003125`, effects `0.15549` and `0.10345` from `power.json`.

## Decision

Run the echo in the design section. Leave A5-242 unresolved under the preregistered rule. Do not buy two more jobs of the merged circuit.

One merged job on ibm_kingston charged 14 s (`pathion-kernel-map-orientation-merged.md:148`). Two jobs are 28 s, a small slice of the stated 370 s. The constraint is power at the scatter the job measured. Region standard deviations of G16 are `0.044339 * sqrt(11) = 0.14706` (e1+e26) and `0.037784 * sqrt(11) = 0.12531` (e1+e18), from `analysis_floors_merged_compiled.json` means and standard errors. At that scatter the retained effects have power **0.424** and **0.217** on 11 regions. A second job on the same 11 regions, averaged before the t test, reaches **0.817** and **0.535** if the two replicas of a region are independent, and stays at **0.424** and **0.217** if they are the same reading. Twenty-two distinct blocks, the no-overlap upper bound of two jobs, reach **0.930** and **0.696**. Power 0.8 on the retained e1+e18 gap needs **26** blocks. Guard-1 packing of this tile on kingston is 13 regions (`pathion-kernel-map-orientation-architecture.md:130`). The discriminating gap is the nullity-12 sign. Every two-job accounting of this estimator leaves that gap under power 0.8.

The Holm threshold on this run's standard errors is a mean of absolute value **0.171** (e1+e26) and **0.146** (e1+e18) (`t.isf(0.0015625, 10) = 3.867`). Both retained effects sit under those thresholds. A noise-free repeat of the retained e1+e18 gap would still fail to reject.

## Claims

**1. The kingston run leaves A5-242 unresolved, under the preregistered rule. Measured. Holds.**

`analysis_floors_merged_compiled.json` has `row.verdict = unresolved`, both operands `sign_flipped: false`, and no rejected test. The smallest p is `flip_d:e1pe18` at 0.0372, above the first Holm step 0.003125 (`orientation-bit.md:160-164`; `orientation_bit_analysis.py:191-199`). The opposite-sign falsifier requires a rejection. The e1+e18 mean is −0.0146 (t −0.39 against zero).

The retained points lie outside the unadjusted 95 percent intervals of this run (computed): e1+e26 interval [−0.147, +0.050] against −0.155 (p 0.037), e1+e18 [−0.099, +0.070] against +0.103 (p 0.011). That contrast is the one the design already marks as outside the family (`orientation-merged.md:188-191`). It does not fire the row's falsifier. Power to detect the retained effects at the Holm level is 0.42 and 0.22, so this run also lacks the power that would have resolved them. Ledger status remains open (`ledger.tsv` A5-242).

**2. A two-job rerun of the same merged design resolves the retained effect. Hypothesis. Fails.**

The nominal powers 0.926 and 0.644 are `power_at` at the retained G16 standard deviations 0.09062 and 0.08082, n = 11 (computed; matches `orientation-merged.md:82-84` and `orientation-architecture.md:171-172`). The sentence in the merged design attributes those powers to scatter 0.083 and 0.082. Those two figures are `sd_pair_difference` in `power.json` (0.08346 and 0.08180), the stand-in for C, and they reproduce 0.965 and 0.630, a different pair. Measured over retained G16 scatter, the ratios are **1.62** and **1.55**. Pool row QPU-80's "1.5x" matches the e1+e18 ratio.

At the measured scatter the two-job powers are the numbers in the decision. Seconds: 28 against the stated 370. The falsifier of the claim fires on the power, with budget to spare.

**3. The question A5-242 asks is a device question, so a register under 16 qubits is admissible on IBM. Inference. Holds for the orientation question.**

A5-606 (ledger status proved; `twin_sign_relation.py` not replayed here) states that a twin-minus-primary difference measures a state-dependent error of the bit-4 qubit and carries no algebraic information. The orientation t test's null is zero (`orientation_bit_analysis.py:182`). No sentence in A5-242 or A5-606 assigns algebraic content to that difference. The ideal sign network is a different question: A5-726 says it is shared by every `B_t` at `t ≠ 0`, and a six-qubit job aimed at that network fails the routing rule (`AGENTS.md`, "QPU time and calibration": IBM serves 16 or more qubits, or a smaller run whose question concerns the device). The merged case's stated question is where a non-ideal gap sits (`orientation-merged.md:15-17, 25-29`). That question is a device question, and the six-qubit job is admissible on that clause.

One limit, measured: at nullity 4, character 16 holds ideal power 0.5625, and the bias note says the gap largely restates where that power sits (`nhat-bias/README.md:242-243`; `result_spectral.json`). The nullity-12 gap sits on ideal power 0.0625. The device half of the row is the nullity-12 sign.

**4. Operand-dependent SELECT decay is identifiable at 92 to 102 routed CZ. Hypothesis. The stated visibility falsifier does not fire. The rate is still not identified.**

Routed counts on the admitted compile are 99, 95, 99, 102 and 93, 93, 93, 92 (`orientation-merged.md:46-47`). Visibilities on the 11 regions are 0.32 to 0.47 on ten regions and 0.059 on region 4 (`analysis_floors_merged_compiled.json` `regions.visibility`). A log-linear interpolation between the cocycle-free visibility near 0.55 at 50 CZ and 0.139 at 162 CZ (`PATHION_KERNEL_MAP_FINDINGS.md:17-21, 25`) gives about 0.31 at 97 CZ. The circuits are not dark. `0.968^100 = 0.039` is the per-CZ figure from a different series (`FINDINGS.md:164`) and does not describe this visibility.

Identification fails on three retained facts. The minimum detectable G16 at n = 11 and the measured scatter is **0.216** and **0.184**, above both retained effects. The two schedules differ by about six CZ, and the spectral note already records that 142 CZ sits on both sides of the sign (`nhat-bias/README.md:245-246`). D, which the case defines to be zero under SELECT decay and nonzero for readout or a tail angle (`orientation-bit.md:114-121`), is the precise statistic (standard deviations 0.0189 and 0.0133) and does not reject (means −0.0064 and −0.0096). A character gap at one depth does not name a rate.

## Design that can decide

**Question.** On the bit-4 wire of one pinned layout, does the Hahn-echo contrast differ between the compiled SELECT schedules of e1+e26 and e1+e18, after a duration-matched null?

This is a device question (claim 3). Aer answers a T1 channel the parent models already ran: relaxation reaches −0.044 at nullity 4 and the wrong sign at nullity 12 (`orientation-bit.md:337-339`). The echo asks whether the two schedules add a coherence difference the calibration channel does not carry. A four-qubit coset block does not ask it: e1+e18 has no weight-matched block (`orientation-architecture.md:191-200`).

**Circuits.** Six qubits, the admitted spider(2,2,1) layout, primary compile layout `[7, 6, 8, 17, 5, 9]`, transpiler seed 64202 (`orientation-merged.md:52-53`). Logical edges of the pin: (0,1), (0,2), (0,3), (1,4), (2,5). Each arm starts from that arm's retained ctrl ISA (99 CZ at e1+e26, 93 CZ at e1+e18). The echo is one X at the midpoint of the bit-4 wire's idle, between `sx` bookends, using `delay` (a supported instruction, `hardware-controls.md:631`). Spectator CZ stay in the retained order. A wire with no idle long enough for that X fails a `scheduler_timing` check on the retained `isa.qpy` and the job is not submitted. That duration table is owed; this review did not read the schedule.

**Schedule match.** The non-rz spectator sequence of each arm equals the retained ctrl sequence. The check is the one the merged admission already applies to xtwin against ctrl (`orientation-merged.md:72-78`). Equal CZ counts are not the match (antipattern below). The shorter schedule is padded with a terminal delay and no extra CZ, so duration is common and the CZ window is the contrast.

**Arms, in +, −, −, + order.** Plus is the e1+e26 echo, minus the e1+e18 echo: e26, e18, e18, e26. The contrast is the mean of the two adjacent differences. `algebra_circuit_rules.md:238-242` requires this order. The parent case waived it for a 24-PUB cap (`orientation-bit.md:364-368`). This job has room.

**Null.** A delay equal to the longer schedule, no spectator CZ, same four-slot order. The decision statistic is the schedule contrast minus the null contrast.

**Mutation.** A third pair with the same CZ timing and the diagonal phases replaced by the identity. A pure decay model keeps the echo contrast when phases change. A coherent spectator phase moves it. If the phase-stripped arm moves the contrast by as much as the operand swap, the reading is phase. This ideal check is a one-qubit filter with one kick per spectator CZ, run before submit. It was not run here.

**Controls.**

| Control | In or out | Reason |
|---|---|---|
| Hahn echo in the retained idle | in | The observable is the rate. One ISA, one seed. |
| `--dd XX` as a job option | out | Job 2 of `2026-11-30T012150.797374Z/CASE-approval.md:72-76` recompiled pair B to 157 CZ against 149 and moved the members that moved. |
| Gate twirl | out | Job 3 changed the decoupling density (4.16 times the pulses on the shared PUBs, `CASE-approval.md:77-80`) and turns spectator phase into Pauli noise, which is part of what the echo asks. `hardware-controls.md:724` still says no retained run used twirling. |
| Measure twirl | out | It symmetrizes the assignment channel (`hardware-controls.md:765`). The asymmetry is a named alternative. |
| Readout pair | in | Two PUBs, prepare \|0⟩ and \|1⟩ on the echoed qubit. If the assignment gap exceeds the echo contrast, the result is readout. D was this control inside a six-qubit estimator and did not resolve a −0.005 effect (`orientation-bit.md:234`). |
| Repetition delay 20 µs | in | The merged job's setting, inside the backend range (`hardware-controls.md:644`). The \|0⟩ arm carries the state-prep check. |

**Shots and seconds.** 8,192 shots. Fourteen PUBs: four schedule, four null, four phase-mutation, two assignment. Scaling the measured 14 s (17 PUBs, 16,384 shots, overhead 2 s in the case's charge formula) by `(14/17)*(8192/16384)` on the 12 s variable part gives **6.9 s**, ceiling 1.5 times that, **10 s**. Two jobs, **14 to 20 s**, against the stated 370 s.

**Power.** One test, alpha 0.05. Shot noise of a probability difference at 8,192 shots is `sqrt(0.25/8192) = 0.00552` per replica. At 8 identical replicas the shot-noise minimum detectable effect is **0.0064**. That number is a floor. The eight-replica baseline of the coherent-phase case had a replica interval about 0.20 wide on one six-qubit contrast (`CASE-approval.md:28`). Stop rule, preregistered: if the replica standard deviation of the echo contrast exceeds 0.02, the minimum detectable effect at n = 8 is **0.023** and the job reports the standard deviation and does not issue a verdict. Power is not taken from the character-gap scatter 0.13.

**Rule.** A two-sided t on the schedule contrast minus the null, over replicas.

- Rejected: the two SELECT schedules set different echo contrasts on this wire. The character-gap row stays unresolved until a model maps that contrast onto `lambda_16 - lambda_0`. The parent relaxation model does not supply that map for the positive sign.
- Interval contains 0 and lies inside the job's own minimum detectable effect: the decay hypothesis is closed at that scale. A5-242 stays unresolved as a character-gap claim.
- Assignment gap larger than the echo contrast: readout.
- Phase-stripped arm carries the contrast: coherent phase.
- Spectator sequence or idle check fails: nothing is sent.

The merged rule has no close branch. Unresolved is the likely reading under zero and under the retained effect (power 0.22 on e1+e18). The echo has a close branch at a scale it states in advance, on the qubit the hypothesis names.

## Antipatterns

Each line is a pattern that produced an unresolved, voided, or reinterpreted reading. "Gate" means a check in `ci/` or a rule in `AGENTS.md` that already binds a future submit.

1. **Power from another circuit's scatter, on an effect chosen after the data.** Dimension: preregistration, cost. The retained G16 scatter is five replicas of the full map at 136 to 173 CZ (`orientation-bit.md:197-201`). The merged power table reused it and said a shorter circuit might shrink it, with no measurement (`orientation-merged.md:82-84`). The run measured 1.55 to 1.62 times that scatter, and the operands were the largest of six units (`orientation-bit.md:165-167`). Pre-submit check: recompute `power_at` at a scatter at least 1.5 times the planning scatter, and refuse a family whose Holm threshold sits above the effect. No `ci/` gate does this. `AGENTS.md` does not either. The replication sentence in the case is the check that caught the non-replication after the spend.

2. **An admission minimum above the reachable region count.** Dimension: placement. `scripts/pathion_kernel_map_orientation_check.py:22` sets `MIN_REGIONS = 14`. The architecture note says 14 cannot be met on the sampled exclusions (`orientation-architecture.md:233`). Kingston at floor 0.5 places 11. The merged check then set the minimum to 11, equal to one calibration's count (`orientation_merged_check.py:32`), so the next calibration that places 10 is refused and a count of 11 is not evidence of margin. Pre-submit check: the minimum is at most the minimum over the sampled backends at the stated floor, with one region of slack. The check script enforces whatever constant it is given. No gate compares that constant to a dry-run maximum.

3. **A reading formed after the data, including floors.** Dimension: analysis stage. A5-242 names this in the ledger. The merged floors were built from the circuits that ran (`orientation-merged.md:198-206`). The edges moved by at most 0.003 and the verdict did not change, so the numerical harm was small and the process still chose the null after the sample. The IQM diagnostic prose said the rebuild criterion runs on all six qubits; the code dropped QB11 below readout scale 0.5, and the prose rule would have returned `readout_loss` (`iqm-garnet-measurement-sequence-diagnostic.md:114-119`). Belenos jobs `6de00147` and `04f3d55a` left the overlap unresolved because mesh spread inflated the standard error about tenfold, and the largest-|D| inversion was chosen afterward (`belenos-associator-visibility-case.md:124-129`). `algebra_circuit_rules.md:252` says to bind the prediction into the approved case. No `ci/` gate hashes the analysis floors into the approval record.

4. **Equal CZ count read as one schedule.** Dimension: depth, placement. On ibm_marrakesh, pair A of the complex map has one CZ count (130) and two orders (`a5-mutation-label-swap/README.md:46-53`). The coherent-phase decoupling arm differs by eight CZ on the members that moved (`CASE-approval.md:72-76`). The merged admission compares the xtwin and control sequences and is the right check, scoped to that pair. Gate `core-a5-mutation-label-swap` records the fact. It does not run on a new submit.

5. **A shared null inside several subtracted estimates.** Dimension: estimator. Garnet job `01a22041`: s124 is 4.705, 5.26 standard errors above 4 and 5.64 above the case prediction 3.948, and s016, s412, and s124 share the s808 null (`a5-scalar-mutation-identifiability/README.md:46-51`; ledger A5-669). The tolerance of 2.0 absorbs it, and the z is not five independent events. The Ascella D-arm zero over-subtracts where D is deeper than C (`FINDINGS.md:402-404`). Pre-submit check: the null is its own circuit, and the covariance of every subtracted pair is in the preregistered standard error. The hardware-probe rule requires a null arm (`algebra_circuit_rules.md:238-242`). It does not require the covariance.

6. **A ratio whose denominator is a signed visibility.** Dimension: estimator. The bin-dependence index on the coherent-phase baseline spans [−1.45, +1.57] where pair-B visibility is near zero, and rules 3 to 5 are reported, not decided, because the premise failed on the minimum replica (`CASE-approval.md:34-46`). The full map's `N_hat` is unresolved on the replicas whose visibility is about zero (`FINDINGS.md:18, 31-38`). The orientation dead-region line is 0.05 (`orientation-bit.md:168-171`). Region 4 of the merged run sits at 0.059, so the line did not trip, and a visibility floor still belongs on any ratio before submit. No general gate.

7. **Executed order leaving the design order.** Dimension: device, preregistration. Tuna-17 ran one listed +, −, −, + contrast as +, −, +, −, and the bright vector carried a signed response of −0.017 while the kernel's difference from it was z −1.0 (`algebra_circuit_rules.md:227-234`). The rule tells the case to read timestamps and decide only on contrasts whose order held. The orientation case documented a partial balance and proceeded (`orientation-bit.md:364-368`). The rule exists. A submit gate on PUB order does not.

8. **A model visibility, or a shot-noise standard error, where the device scatter is the mesh or the placement.** Dimension: depth, estimator. The calibrated full-map band 0.49 to 0.58 is above the pooled 0.09 to 0.24 (`FINDINGS.md:50-51`). Dry-run models 0.87 to 0.91 over-predict a later visibility by 0.06 to 0.11 (`FINDINGS.md:392`). Belenos, as in item 3, measured the mesh. Pre-submit check: power uses an empirical scatter from a circuit of the same depth, or the first job is a scatter measurement with a stop rule. `AGENTS.md` separates mock outcomes from analysis. It does not bind the scatter source.

9. **A placement score used as a visibility guarantee.** Dimension: placement. Lowering the replica floor from 0.7 to 0.5 bought regions whose worst scores are 0.34 to 0.38, the band in which the predecessor lost two of five regions (`orientation-merged.md:137-139`). Region 4 then measured visibility 0.059. Pre-submit check: a region's admission score is not a visibility, and the dead-region power row (the table at 7 to 11 survivors) is the one the approval quotes. The table exists in the design. It was not a refuse condition.

## Conjectures

Nothing here is a fitted model. Each has a falsifier and a local test.

**The nullity-12 positive sign is carried by character 16 alone, on the one fez map.** Computed from `result_spectral.json`, run `2026-11-06T183538.809814Z`. For e1+e18 the characters with |t| > 2 are c4 −0.069, c8 −0.058, c16 **+0.103**, c20 −0.046, c24 −0.054. Character 16 is the only positive one at that threshold. The twin e17−e2 keeps +0.059 on c16 and adds c20 at +0.044 (t +2.1). Nullity 4 is a field of negative signs, with c16 among the large ones because its ideal power is 0.5625. Falsifier: a second character of a nullity-12 unit on that file with `minus_zero > +0.05` and |t| > 2. The twin's c20 is the near miss. Cheapest test: the same extraction on a recomputed character table of the retained coset collects (1 to 20 CZ, visibility about 0.8). Those units have no character-16 row in `result_spectral.json`. Not run.

**The exchange-even part shrinks with depth, and the exchange-odd part stays a few hundredths.** On fez, separate compiles: S about −0.111 and +0.081, D about −0.045 and +0.022 (half-sum and half-difference of the ledger triples). On the kingston merged run, where xtwin matches ctrl: S −0.042 and −0.005, D −0.006 and −0.010. The fez twins differ by 12 CZ and 9 CZ from their primaries (`FINDINGS.md:18-24`), so the fez D is not a pure exchange (ledger A5-242). Falsifier: a placement where D moves with the schedule and S does not, on one ISA. The echo's phase-stripped arm is that test. A coset-depth character table is the cheaper negative test for the even part.

## Defects

- `docs/design/pathion-kernel-map-orientation-merged.md:82-84` assigns the powers 0.926 and 0.644 to scatter 0.083 and 0.082. Those powers match G16 standard deviations 0.09062 and 0.08082. The 0.083 pair is `sd_pair_difference` (`power.json`).
- `docs/design/pathion-kernel-map-orientation-merged.md:253-256` says the acquisition is not registered. `docs/state/research_state.json:4548` has `ibm-kingston-a5-242-orientation-merged` on this commit.
- `docs/notes/ibm_quantum/hardware-controls.md:724` says no retained run used twirling. `results/live/2026-11-30T012150.797374Z/CASE-approval.md:13` records `--dd XX --twirl`, job `dc6da0ds2omc738hsga0`, 12 s, and the schedule confound that followed.
- `docs/evidence/pathion-kernel-map/evidence_pivots.md:61` drops `2026-11-28T053047.595383Z` as a group without a table family. A table-driven audit misses the decision run. The ledger row still cites it.
- `scripts/pathion_kernel_map_orientation_check.py:22` still ships `MIN_REGIONS = 14` after `orientation-architecture.md:233` recorded that 14 is unreachable. The merged successor uses 11. The parent constant remains.
- `orientation-merged.md:257` reports 77 float differences in `compile_case.py --check`, called pre-existing environment drift. The check is red on this tree for that reason. Not re-run here.

`algebra_circuit_rules.md` already states the mutation test, the arm order, the null, and the bound prediction. `AGENTS.md` states the device-question clause and the approval rule. Neither file, nor a `ci/` gate, recomputes power at a scatter the same circuit has measured, nor refuses a control arm whose non-rz sequence differs from the arm it claims to match, outside the one xtwin check.
