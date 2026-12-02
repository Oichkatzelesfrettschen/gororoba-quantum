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
| 4 | The decay is identifiable at 92 to 102 routed CZ | qualified failure (agy falsified as implemented, codex partly falsified, grok rate unidentified, deepseek weakened, glm split); a direct probe is untested | visibility survives (0.32 to 0.47 on ten regions), but the Walsh-gap estimator's scatter hides the effect; a matched-schedule direct probe is the identifiability test |

## A reproduced observation (post hoc)

agy found a zero-QPU reading that no record states. [g16_dd_reading.py](g16_dd_reading.py) reproduces its means and extends
it to the earlier runs of the same circuit. It writes [g16_dd_reading.json](g16_dd_reading.json), and gate
`core-a5-242-g16-dd-reading` replays it with `--check`. The unit is the real twin `ckmap_e1pe26` of the six-qubit complex
map, A5-242's nullity-4 operand, on a different compiled circuit from the merged A5-242 units. Every row below is a separate
compile.

| Run | CZ per replica | G16 mean +- se | t against 0 | Mean with V >= +0.05 (replicas) |
|---|---|---|---|---|
| PR 1077, ibm_fez, no DD | 149 | -0.126 +- 0.028 | -4.53 | -0.137 (6 of 7) |
| PR 1077, ibm_kingston, no DD | 155 | -0.125 +- 0.079 | -1.59 | -0.115 (7 of 10) |
| PR 1077, ibm_marrakesh, no DD | 155 | -0.020 +- 0.014 | -1.51 | -0.026 (7 of 8) |
| PR 1088, ibm_kingston baseline, seed 266 | 149 | -0.165 +- 0.051 | -3.24 | -0.148 (7 of 8) |
| PR 1088, XX decoupling, seed 268 | 157, other partner order | +0.004 +- 0.021 | +0.18 | +0.004 |
| PR 1088, XX decoupling and twirling, seed 270 | 149, baseline partner order | -0.012 +- 0.010 | -1.16 | -0.012 |

Sources of the table: the transpiler seeds are read from each run's `record.json` (draw-2026-11-28T081947Z.json indices 258,
260, 262, 266, 268 and 270). The CZ counts, the partner orders, the 3.83 decoupling ratio and the shared physical-qubit
tuples come from `results/live/pathion_complex_map_coherent_phase.json` as grok read it, and they are not recomputed here.

The arms carry no cross-job replica identity, so they are compared as independent samples. Against the baseline, the XX arm
differs by +0.169 (Welch t 3.05, p 0.013) and the twirled arm by +0.153 (t 2.95, p 0.020). The three PR 1088 arms share
one placement (the same eight physical-qubit tuples).

The six runs support an observational statement. On two 149-CZ compiles, one on fez and one on kingston, the DD-free gap
sits near -0.13 to -0.16. The kingston PR 1077 compile (155 CZ) leans on low-visibility replicas: with a signed floor of +0.05 (agy found that the earlier |V| floor admitted a phase-inverted replica) it reads -0.115 on 7 of 10.
Marrakesh does not reject zero. On one kingston placement, the arm that keeps the baseline's CZ partner order, depth,
duration and qubit map while adding XX decoupling and twirling reads -0.012. Its decoupling is 3.83 times denser than the XX
arm on these PUBs (6,240 against 1,628 delay-adjacent X gates). A separately compiled XX arm reads +0.004.

The runs do not isolate the cause. Decoupling, twirling, compilation, placement and device move together, so neither
"XX decoupling removes it" nor "it depends on the device" follows (codex and grok review of this PR). The hypothesis carried
forward is that the gap is an idle-window effect of the 149-CZ compile that the matched decoupled-and-twirled arm removes.
The settling check is one frozen ISA with four arms (baseline, XX only, twirl only, both) under one calibration. The
zero-QPU noise sweep below decides first whether static ZZ or slow dephasing on the bit-4 wire can move G16 by 0.15.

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
  `isa.qpy` by the reviewer. Both are confirmed and corrected in PR 1131: e1 + e18's correlation with its own bit-4 qubit
  is r -0.016, and the swap members measure bit 4 on the control's readout qubit in 11 of 11 regions.
- grok reports that `orientation-merged.md` "Open" says the acquisition is unregistered, while
  `docs/state/research_state.json` lists `ibm-kingston-a5-242-orientation-merged`. Confirmed: the registry holds the entry and
  no claim cites it.

- The merged power table's 0.926 and 0.644 come from `sd_per_replica` (0.0906 and 0.0808 in orientation-bit
  `power.json`), not the pair-difference sd (0.0835 and 0.0818) that the merged design doc names. Recomputed with
  `power_at` at 11 regions, the pair-difference column gives 0.965 and 0.630 (grok review of this PR). The measured region
  scatters 0.147 and 0.125 exceed both columns.

The rows above are the ones whose sources were opened here: the merged design doc, power.json, the research-state
registry, the three PR 1088 collects and the three PR 1077 collects. Every other citation in the reports stays the
reviewer's.

## Antipatterns (consolidated; the first column names who raised each)

| Raised by | Antipattern | Record that shows it | Check that catches it before a submit | Carried today |
|---|---|---|---|---|
| several (see reports) | power priced from a scatter class the design does not have | merged power 0.926 and 0.644 at scatter 0.083 and 0.082 (a pair-difference sd of another circuit, codex defect 1), measured 0.147 and 0.125 | price power at the worst retained scatter of the same contrast and add a half-effect column; refuse after a pilot whose scatter exceeds the plan | no gate |
| glm, deepseek | one replication that moves device, depth and placement at once | fez 136 to 173 CZ on 5 regions against kingston 92 to 102 CZ on 11 | hold two axes fixed in a falsifying replication, or scope the falsifier | no |
| several (see reports) | equal CZ count taken for an equal schedule; arms compiled under separate seeds | the DD/twirl A/B (157 against 149 CZ); ibm_marrakesh pair A (label-swap record) | an ordered non-rz skeleton digest per arm pair, with one seed and one compile across the arms of a case | xtwin against ctrl only |
| glm, deepseek | an all-replicas premise that voids a case on one tail | coherent-phase rule 2: median 0.91, minimum 0.59 | quantile premises sized below the family error | no |
| several (see reports) | admission minima above the reachable packing | MIN_REGIONS 14 against exact maxima 11, 13, 13; the parent check still ships 14 | compute the packing bound on the live exclusion set first | corrected in the merged check only |
| glm, codex | readings formed after the data and priced as full effect | A5-242 itself; operands chosen as the largest gaps | a half-effect power line, with the selection named | practice only |
| glm | a ratio estimator near zero visibility | N_hat bias rows of PATHION_KERNEL_MAP_FINDINGS.md | a per-replica visibility floor and pooled beside replica-mean readings | per case |
| glm | a rule that counts forced identities | coset rule 2: 10 of 32 blocks read 4 regardless of the device | a census of forced blocks before the run | partial: the mutation rule and gate core-nhat-bias-loader-agreement carry the self-test; no pre-run census |
| several (see reports) | floors and bands chosen after the run | merged floors (sensitivity retained: no verdict changed) | the floor producer and its inputs named in the case | rule exists (algebra_circuit_rules.md binds the decision prediction into the approved case); the merged case broke it; no gate |
| glm, Garnet replication | a shared null correlating subtracted estimates | A5-669 (ledger row: one s808 null, ratio 0.016) and its replication in PR 1112 (results/iqm/runs/2026-11-30T212019Z-garnet-a5-complex-kernel-garnet-replicate-kernel, null ratio -0.048) | an independent null per difference, or a preregistered covariance | no |
| glm | a model-predicted field read as data | the Ascella mechanism retraction | a class label (measured, model, derived) on every record field | no |
| codex, deepseek | the +, -, -, + order and the null arm waived for a PUB cap | parent case (orientation-bit.md) | the rule in algebra_circuit_rules.md is binding; a cap waiver needs the owner | rule exists, waived |
| codex, grok | a coverage claim the table does not meet | evidence_pivots.md drops the merged, Gram and complex-map runs | a coverage invariant in the table gate | no |

## Local review of PR 1114

codex and grok reviewed this record on one [brief](local-review-brief.md) ([codex](local-review-codex.md),
[grok](local-review-grok.md)). Every finding is applied above: the arms are confounded, the replica pairing is undefined
(Welch replaces it), the record gained `--check` and a gate, two carried-today cells are corrected, the power scatter
source is corrected, and the shared-null row cites the PR 1112 run.

## Noise sweep (zero QPU)

The [noise sweep](noise-sweep/README.md) ran on the retained 149-CZ compile. No single bit-4 idle mechanism reproduces
the gap: static ZZ has the wrong sign, quasi-static detuning tops out at -0.047, and dephasing is too weak. The gap
therefore needs a mechanism beyond the bit-4 wire's idle noise.

## Status after the Advisor

The Advisor reviewed the reconciliation last. Its points, each with the action taken:

- Replicate the finding before any spend: done above, at no QPU cost, on three earlier runs.
- No candidate design is ready to build. agy's ablation moves the circuit (ckmap 149 CZ, one placement) to the merged units
  on 11 regions. Its 0.989 power covers equivalence at the DD-and-twirl scatter and not the baseline re-detecting the gap at
  sd 0.145. A baseline near zero would pass every equivalence test vacuously, so a case must preregister "the baseline
  rejects zero, else no reading". Each direct probe rests on a prerequisite its reviewer did not run: grok's idle-duration
  table, codex's common carrier and glm's injection check.
- PR 1105 (twirl targets, draft) and the PR 1100 session build the same DD and twirl arm machinery, so any `live_run.py`
  change waits on them.
- The hypothesis is narrowed to an observation, above, after the codex and grok review of this PR.
- The two `isa.qpy` defects of agy, the stale "Open" note of `orientation-merged.md` and hardware-controls G5 are
  corrected in PR 1131.

The owner chose the zero-QPU noise sweep first (2026-11-30). Its result enters this record before any case is written. Two
points follow from the Advisor's review of the sweep brief. XX decoupling padded on one wire does not reproduce
`live_run.py --dd XX`, which can align pulses on both qubits of a ZZ pair. The idle windows come from the retained
`isa.qpy` of the 149-CZ compile, not from a fresh compile.
