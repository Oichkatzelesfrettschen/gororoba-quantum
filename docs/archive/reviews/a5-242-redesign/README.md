# A5-242 next step (pool row QPU-80): red team, reconciliation and design antipatterns

Subject: the owner's request of 2026-11-30 for QPU-80. Five red-teamers review the A5-242 design, which follows the
unresolved ibm_kingston merged run (`results/live/2026-11-28T053047.595383Z`). The reconciliation keeps what survives and
mines the retained hardware records for antipatterns, the design choices that left readings unresolved.

Files: [brief.md](brief.md) (one brief for every reviewer, with paths made repository-relative); the reports of
[agy on gemini-4-neon-high](agy-neon-high.md), [grok-4.7 at xhigh](grok-4.7-xhigh.md),
[codex on gpt-daybreak-blue-latest at high](codex-daybreak-blue.md), and [opencode on glm-5.3](opencode-glm-5.3.md) and
[on deepseek-v4-pro](opencode-deepseek-v4-pro.md). Every reviewer ran read-only with its MCP servers off. `git status`
of the reviewed checkout was clean after the runs. The deepseek run's harness denied it git, rg and python3, so that report
rests on file reads alone. [g16_dd_reading.py](g16_dd_reading.py) recomputes the one new measurement below from the retained
collects.

## Claims of the brief

| # | Claim | Verdict (reviewers) | Evidence |
|---|---|---|---|
| 1 | The kingston run leaves A5-242 unresolved, not refuted | holds (5 of 5) | no preregistered rejection: the smallest nominal p is 0.037 against a Holm threshold of 0.003125; neither falsifier fires (design doc `pathion-kernel-map-orientation-merged.md`, "Findings") |
| 2 | A two-job rerun of the merged design resolves the retained effect | refuted (5 of 5) | at the measured region scatter (G16 0.147 and 0.125) two independent jobs reach about 0.5 power on e1 + e18, and correlated regions add nothing (codex C1: 0.817, 0.535, 0.536, 0.238 for the four tests; glm and agy agree within rounding) |
| 3 | A5-242 is a device question, so IBM is admissible | holds (5 of 5) | A5-606 (proved) leaves the bit-4 difference without algebraic content; AGENTS.md admits a device question, and admission grants no submit authority |
| 4 | The decay is identifiable at 92 to 102 routed CZ | split | visibility survives (0.32 to 0.47 on ten regions), but the Walsh-gap estimator's scatter hides the effect; a matched-schedule direct probe is the identifiability test |

## The finding of the round (verified)

agy found a zero-QPU reading that no record states, and `g16_dd_reading.py` reproduces it exactly. The PR 1088 run carries
the real twin `ckmap_e1pe26`, which is A5-242's nullity-4 operand. That run executed the operand on one ibm_kingston
placement in three arms, 8 replicas each:

| Arm | G16 = lambda_16 - lambda_0, mean +- se (sd) | Paired against baseline |
|---|---|---|
| baseline | -0.1648 +- 0.0509 (0.144) | |
| XX dynamical decoupling | +0.0038 +- 0.0214 (0.061) | +0.169, t 3.48 (7 dof) |
| XX decoupling and twirling | -0.0119 +- 0.0102 (0.029) | +0.153, t 3.07 (7 dof) |

The baseline reproduces the retained fez gap of -0.155 for this operand. Decoupling, which refocuses static Z and ZZ phase
over idle windows and leaves relaxation in place, removes it. Hypothesis: the bit-4 gap of A5-242 is a coherent
idle-window phase, not an operand-dependent decay.

Four limits bound the reading:

- It is post hoc and on one operand. The nullity-12 operand e1 + e18 did not run in that case.
- The decoupling arm compiled under its own seed, with 157 against 149 CZ on these PUBs. The twirled arm keeps the baseline's
  CZ partner order, but it combines twirling with the 4.16 times denser decoupling that boxing causes (CASE-approval.md,
  "Correction").
- The merged run read only -0.049 for the same operand on 11 other regions.
- Two tests at t of about 3 on 7 degrees of freedom carry nominal p of 0.01 and 0.02, before any multiplicity correction.

## Design candidates

Every reviewer rejects a rerun of the merged design. Four reviewers recommend a direct, schedule-matched probe of the bit-4
qubit, and agy recommends closing at unresolved with this finding filed, or else a preregistered ablation.

| Source | Design | QPU seconds (expected) | What it decides |
|---|---|---|---|
| agy | the merged ctrl units of e1 + e26 and e1 + e18, a nullity-0 null (e1 + e17) and a one-sign mutation, run on one frozen ISA across baseline, XX decoupling and decoupling with twirl; TOST equivalence margin +-0.05 | 25 (ceiling 33) | whether the gap of both operands collapses under refocusing on an identical schedule: the preregistered form of the finding above |
| codex | a schedule-conditioned Ramsey probe of bit 4 on one parameterized carrier with an exact-prefix half-depth control | one job | direct bit-4 coherence by operand at one schedule |
| glm | Ramsey frames after the SELECT with ctrl, sign mutation, dark selector and state exchange, plus a matched DD job and an in-circuit readout pair | 78 to 112 | decay against coherent phase, and the readout half D |
| grok | a Hahn echo inside each operand's retained ISA, a duration-matched null and a phase-stripped mutation | 14 to 20 | echo contrast by schedule; refuses a verdict when replica sd exceeds 0.02 |
| deepseek | a matched-schedule direct coherence probe | not priced | as glm, without file checks |

## Refuted or corrected in the reports

- glm and its antipattern note on cost give "230 s free". The usage() read of 2026-11-30 gave 230 s consumed and 370 s
  remaining (refuted; the brief states 370).
- agy calls the swap control "broken" (Sabre returned bit 4 to the ctrl's measured qubit on 11 of 11 regions). It also
  reports that the readout correlation of e1 + e18 used the selector qubit (r -0.157 becomes -0.016). Both were read from
  `isa.qpy` by the reviewer and are not rechecked here. They stay open defects until a qpy read confirms them.
- grok reports that `orientation-merged.md` "Open" says the acquisition is unregistered, while
  `docs/state/research_state.json` lists `ibm-kingston-a5-242-orientation-merged`. Confirmed: the registry holds the entry and
  no claim cites it.

## Antipatterns (consolidated; the first column names who raised each)

| Raised by | Antipattern | Record that shows it | Check that catches it before a submit | Carried today |
|---|---|---|---|---|
| all | power priced from a scatter class the design does not have | merged power 0.926 and 0.644 at scatter 0.083 and 0.082 (a pair-difference sd of another circuit, codex defect 1), measured 0.147 and 0.125 | price power at the worst retained scatter of the same contrast and add a half-effect column; refuse after a pilot whose scatter exceeds the plan | no gate |
| glm, deepseek | one replication that moves device, depth and placement at once | fez 136 to 173 CZ on 5 regions against kingston 92 to 102 CZ on 11 | hold two axes fixed in a falsifying replication, or scope the falsifier | no |
| all | equal CZ count taken for an equal schedule; arms compiled under separate seeds | the DD/twirl A/B (157 against 149 CZ); ibm_marrakesh pair A (label-swap record) | an ordered non-rz skeleton digest per arm pair, with one seed and one compile across the arms of a case | xtwin against ctrl only |
| glm, deepseek | an all-replicas premise that voids a case on one tail | coherent-phase rule 2: median 0.91, minimum 0.59 | quantile premises sized below the family error | no |
| all | admission minima above the reachable packing | MIN_REGIONS 14 against exact maxima 11, 13, 13; the parent check still ships 14 | compute the packing bound on the live exclusion set first | corrected in the merged check only |
| glm, codex | readings formed after the data and priced as full effect | A5-242 itself; operands chosen as the largest gaps | a half-effect power line, with the selection named | practice only |
| glm | a ratio estimator near zero visibility | N_hat bias rows of PATHION_KERNEL_MAP_FINDINGS.md | a per-replica visibility floor and pooled beside replica-mean readings | per case |
| glm | a rule that counts forced identities | coset rule 2: 10 of 32 blocks read 4 regardless of the device | a census of forced blocks before the run | corrected in records |
| all | floors and bands chosen after the run | merged floors (sensitivity retained: no verdict changed) | the floor producer and its inputs named in the case | no |
| glm, Garnet replication | a shared null correlating subtracted estimates | A5-669 and its replication (s808 null 0.016, then -0.048) | an independent null per difference, or a preregistered covariance | no |
| glm | a model-predicted field read as data | the Ascella mechanism retraction | a class label (measured, model, derived) on every record field | no |
| codex, deepseek | the +, -, -, + order and the null arm waived for a PUB cap | parent case (orientation-bit.md) | the rule in algebra_circuit_rules.md is binding; a cap waiver needs the owner | rule exists, waived |
| codex, grok | a coverage claim the table does not meet | evidence_pivots.md drops the merged, Gram and complex-map runs | a coverage invariant in the table gate | no |

## Status

The reconciliation stands. The Advisor's review follows, and then the owner's decision on spending QPU seconds.
