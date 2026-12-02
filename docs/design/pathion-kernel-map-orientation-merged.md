# A5-242 orientation-bit case, merged diagonal on ibm_kingston

Status: submitted and analyzed; the run reads unresolved (Findings below). The case was a written case with its binding dry
run on the tile-template pin; the admission check of that date admitted the plan (exit 0). The unpinned dry run of the first round failed the check on the swap members and is kept as the
comparison. The pinned compile's swap members measure bit 4 on their control's qubit (Findings, "Exploratory"); since 2026-12-02 the
admission check refuses that state, so it now refuses this plan ("Readout site of the swap member" below). Parent case: [pathion-kernel-map-orientation-bit.md](pathion-kernel-map-orientation-bit.md)
(question, falsifiers, decision rule, analysis). Redesign: [pathion-kernel-map-orientation-architecture.md](pathion-kernel-map-orientation-architecture.md),
section 3(b) b1. Owner decision of 2026-11-28: merged diagonal, e1 + e26 primary, MIN_REGIONS 11 at replica floor 0.5,
ibm_kingston only.

Evidence classes: "record" is the pinned dry run results/live/2026-11-28T041415.297826Z (code commit 84b0ee5ca, tree unmodified) and
"unpinned record" the first-round dry run results/live/2026-11-28T035012.386370Z (code commit a2104903d); "exact" is an Operator or Statevector equality; "model" is the architecture document's placement model.

## What it measures

The question of the parent case: whether the character gap lambda_16 - lambda_0 of the retained map follows the
orientation qubit, the compiled SELECT or the physical qubit, and whether a state-dependent error of that qubit
contributes. The circuits are the parent case's sixteen members (roles ctrl, move, xtwin and swap, operands e1 + e26 and
e1 + e18, two arms each, same names and order) with the five-qubit oracle diagonal folded into the six-qubit SELECT
diagonal (`gororoba_quantum/pathion_kernel_map_orientation_merged.py`, group `pathion_kernel_map_orientation_merged`).
The operator of every member equals the retained member's on both arms (exact, 16 of 16,
tests/gororoba_quantum/test_pathion_kernel_map_orientation_merged.py), so the ideal outcome laws, the analysis and the
decision rule carry over unchanged. The mutation test of the algebra rules holds on the merged diagonal (honest half-sum
equals N; the cocycle-free diagonal and one negated joint sign move it).

## Why Aer cannot answer it

The parent case's reason holds unchanged: no modeled combination of depolarizing error, relaxation and asymmetric
readout predicts the retained positive gap at nullity 12 or the full nullity-4 gap, so the residue belongs to an effect
the noise models omit, and only the device measures it.

## Backend, shots, expected seconds

- Backend ibm_kingston only; exclusions ibm_kingston:0-4,16; replica floor 0.5; 17 PUBs (16 members and the isolated
  reference); 16,384 shots per PUB; repetition delay 20 us; seeds from the ANU draw below.
- Charge of the pinned dry-run plan (2 s + shots x sum of (rep delay + scheduled duration) over the 17 PUBs): 11.17 s,
  against 11.2 s from the model (the unpinned plan read 10.99 s). At the retained case's measured-to-expected ratio of
  1.14 (12.0 s over 10.5 s) the charge reads 12.7 s. Ceiling 16.8 s, which is 1.5 times the model charge as the retained 18 s ceiling is 1.5 times its 12.0 s
  expected charge; `--max-execution-seconds 17`. Credits: IBM Open plan quantum seconds only.

## Dry run against the design

| Quantity | Design (model) | Unpinned record | Record (tile-template pin) |
|---|---|---|---|
| Regions placed at floor 0.5 | 11 | 11 | 11 |
| Best and worst region score | 0.562, 0.357 | 0.529, 0.346 | 0.532, 0.343 |
| CZ per unit, e1 + e26: ctrl, move, xtwin, swap | 99, 95, 99, 102 | 100, 102, 100, 171 | 99, 95, 99, 102 |
| CZ per unit, e1 + e18: ctrl, move, xtwin, swap | 93, 93, 93, 92 | 96, 98, 96, 119 | 93, 93, 93, 92 |
| Swap ratio to control | 1.03, 0.99 | 1.71, 1.24 | 1.03, 0.99 |
| xtwin non-rz sequence equals ctrl (both operands, both arms) | required | differs at e1 + e26 | equal (check exit 0 on 2026-11-28) |
| Charge | 11.2 s | 10.99 s | 11.17 s |

Layout [7, 6, 8, 17, 5, 9] on the primary compile, transpiler seed 64202 (the best of eight consecutive seeds from index
33). The CZ counts equal the design table (model) exactly, the region count and scores match it within 0.03, and the
admission check exited 0 on the record on 2026-11-28 (since 2026-12-02 it refuses the swap members, "Readout site of
the swap member"). At the retained case's measured-to-expected ratio of 1.14 the charge reads
12.7 s, inside the 16.8 s ceiling.

### Pin of the layout

`TILE_TEMPLATES` in `gororoba_quantum/live_run.py` names the logical-edge template of the group, the spider(2,2,1) of
the SELECT diagonal with edges (0,1), (0,2), (0,3), (1,4), (2,5), so logical wires 1 and 4 are adjacent. The pin takes no
flag, so the approved command below stays flag-identical. `select_candidates` embeds the template into the admitted
coupler graph minus the excluded qubits by subgraph isomorphism (`tile_template_layout`, the lexicographically least
embedding, a function of the coupler graph and the exclusions only), compiles every seed from that layout through the
existing `pinned` branch, and rejects a seed whose compiled circuits leave a template coupler undriven
(`tile_missing_edges`). Replica placement then moves the compiled pattern onto every region by the existing embedding
search, so each region keeps the template's couplers; a graph with no embedding rejects the backend. The group record
carries `tile_template`: the edges and, per region, the wire layout and `template_on_couplers` (true for all 11
regions of the record). Other groups compile and record as before (the new key and trace entries exist only for a group in
`TILE_TEMPLATES`). Evidence: tests/gororoba_quantum/test_live_run_tile_template.py, the red-team probe of the unpinned
record and the dry run above.

### Gate order of the exchange member

On the unpinned compile the non-rz gate sequence of xtwin differed from the control's for e1 + e26 (PUBs 1 and 6, 3 and
7) and matched for e1 + e18. The admission check now compares the non-rz sequence of the packed xtwin and control
circuits, read from the archive that `isa.qpy.sha256` names, for both operands and both arms. It refuses the unpinned
record on e1 + e26 and admitted the pinned record (until the readout-site rule below): the falsifier of the first round (a pinned layout compiles both members
to one sequence) holds on this compile.

### Readout site of the swap member

Added 2026-12-02 (pool row QPU-141). The swap member exists to read data bit 4 on a second physical qubit.
`role_template` builds it as the control composed through the permutation of wires 1 and 4, with each wire measured
into its own classical bit, so the member is the control with two qubits relabeled. Every member of a candidate compiles
from one initial layout per region (`gororoba_quantum/live_run.py`, the per-member `_compile(..., layout)` of the joint
candidates; the record's `tile_template.assignments[*].initial_layout`). Routing then permutes the final sites: on the
binding dry run the control's measured sites already differ from that initial layout, and the swap's measured sites
equal the control's on all six data bits in every region, for both operands (computed from the archived compile). Every
retained orientation compile ends the swap's bit 4 on the control's measured qubit in every region, by an unfiltered
census of results/live (seven compiles, 236 swap readouts of bit 4, none on the control's bit-1 qubit): the parent group's dry runs on ibm_fez, ibm_kingston and ibm_marrakesh
(results/live/2026-11-27T225727.770557Z, T225850.191883Z, T230015.212103Z), the unpinned and pinned merged dry runs, and
the binding dry run of the submitted run (isa.qpy digest 626e6b80999c), with bit 4 never on the control's bit-1 qubit.
On the binding compile the e1 + e26 swap is the control's exact non-rz sequence behind one 3-CZ SWAP of the exchanged
pair, and the e1 + e18 swap absorbs the exchange within its opening operations (computed from the archived compile).
The agy Neon review of the QPU-80 options traced the realignment to SabreSwap on a retained ibm_kingston snapshot, and
priced a post-routing permutation (Qiskit 2.6 `LayoutTransformation`) that separates the readout site at 3 to 9 extra
CZ; Qiskit 2.6 offers no routing constraint on final sites (reviewer-computed). Such a permutation moves the readout
only, not the circuit body, and the swap enters no verdict of A5-242.

The merged admission check now reads, for every swap and control member, the physical qubit that measures data bit 4
in each replica's own register (`registers_by_replica` of the member's component, so another component fused into the
PUB cannot supply a site), and refuses a plan whose swap shares that qubit with its control in any replica. It refuses
the three merged dry runs on all four swap members and leaves every earlier verdict unchanged; the parent group's
check (`scripts/pathion_kernel_map_orientation_check.py`) is unchanged and reads no compiled readout site. A swap that
separates the qubit needs a constraint on its final measured sites (bit 4 on the control's bit-1 qubit), which no
retained compile path applies; sharing the initial layout is not enough.

## Power

Noncentral-t power for G16 of the control (alpha 0.05 over 16 tests, retained scatter and effects, one job), recomputed at
the 11 placed regions: 0.926 for e1 + e26 and 0.644 for e1 + e18 (diff_cm: 0.585 and 0.323). A shorter circuit may
shrink the scatter; no measurement supports that, so the power rests on the retained scatter (inference).

## Falsifiers

- A fresh plan on the calibration in force places fewer than 11 regions, exceeds 16.8 s, or touches an excluded qubit:
  the check refuses and nothing is sent.
- Any swap or moved member routes more than 20 percent from its control, or an xtwin member compiles to another non-rz
  sequence than its control: the check refuses (the state of the unpinned record).
- A swap member measures data bit 4 on its control's qubit in any region: the check refuses (since 2026-12-02 the state
  of every retained compile).
- The measured gap reading is decided by the parent case's rule; this case changes the circuit's cost, not the rule.

## Seeds

`seed_transpiler` is index 33 and `seed_simulator` index 34 of
docs/evidence/anu_qrng/draw-2026-11-27T222523Z.json (values 64202 and 53470), recorded in
docs/evidence/qrng_seeds/allocations.json (runtime rows of the dry run); `ci/seed_provenance.py --check` passes.

## Command the parent runs after approval

From the repository root, with the account unset (primary):

```sh
GOROROBA_IBM_ACCOUNT= sh scripts/approved_run.sh --check '"$PYTHON" ../scripts/pathion_kernel_map_orientation_merged_check.py' -- \
  --backends ibm_kingston --groups pathion_kernel_map_orientation_merged --shots 16384 \
  --exclude-qubits ibm_kingston:0-4,16 --replica-floor 0.5 --rep-delay 2e-5 --max-pending 100 \
  --min-remaining-seconds 20 --max-execution-seconds 17 \
  --seed-transpiler qrng:docs/evidence/anu_qrng/draw-2026-11-27T222523Z.json#33 \
  --seed-simulator qrng:docs/evidence/anu_qrng/draw-2026-11-27T222523Z.json#34 --out ../results/live
```

The wrapper plans afresh and submits at once; a plan that differs from the approved record writes `approval_required`
and sends nothing. The owner approved the case, and it ran on 2026-11-28 (Findings).

## Open decisions

None since 2026-12-02: A5-242 closed at unresolved (findings ledger row A5-242, status boundary; owner close-out of
QPU-80). Earlier text, kept for the record of 2026-11-28:

- Owner approval of the written case (backend, 16,384 shots, expected 11.2 to 12.7 s of quantum time) before the
  command above runs. No other decision was open on 2026-11-28: the pin resolved the swap's routing ratio, though not its readout site (Findings, "Exploratory"; "Readout site of the swap member"), and the source manifest now
  lists the merged module.
- The `results/live/archives/*.qpy` files (the isa.qpy of this and the earlier dry runs) stay untracked as in the earlier
  dry-run commit; `isa.qpy.sha256` of each record names its file.

## Residual risk: dead-region attrition

The dead-region rule (visibility below 0.05 removes a region; more than a third dead reads the live-only verdict beside
the full one) can cut the surviving regions. Noncentral-t power of the case's rule (orientation_architecture.power_cells,
one job, retained scatter and effects, alpha 0.05/16) by surviving regions, from the 2026-11-28 red team and its rerun:

| Surviving regions | ctrl G16, e1 + e26 | ctrl G16, e1 + e18 | diff_cm, e1 + e26 | diff_cm, e1 + e18 |
|---:|---:|---:|---:|---:|
| 11 | 0.926 | 0.644 | 0.585 | 0.323 |
| 10 | 0.869 | 0.552 | 0.495 | 0.262 |
| 9 | 0.782 | 0.451 | 0.400 | 0.205 |
| 8 | 0.659 | 0.346 | 0.304 | 0.153 |
| 7 | 0.505 | 0.245 | 0.214 | 0.108 |

The predecessor run lost two of five regions at scores 0.25 to 0.35; four of the eleven placed regions here score 0.34 to
0.38. A shorter merged circuit may lower the scatter (no measurement supports it), so the table uses the retained scatter.

## Findings

Evidence class: measured on ibm_kingston, one job, 11 regions, 16,384 shots per PUB; the analysis is the preregistered rule of
the parent case, run unchanged. The binding dry run is results/live/2026-11-28T052940.223096Z (sha256 of record.json
f03a5ffe3aea94efcacf8645325fdd1ffd3c3657b8553fae09c3628b85f4a2c0) and the submitted run is
results/live/2026-11-28T053047.595383Z (job dc56efeq4uuc73a9r0i0, collect.json sha256
a22a97ac7d997c8cc59357a312a68364cd72b68a89b7d516d0735a4394ee9de5, isa.qpy sha256
626e6b80999cef89b6b1ec2b40731d6595d05821883ec82f3ad3f53cc5185cf7). The run charged 14 s, against the 11.17 s of the plan and
12.7 s at the retained ratio; the ceiling was 16.8 s. The analysis records are in
docs/evidence/pathion-kernel-map/orientation-bit-merged-kingston/.

### Verdict

A5-242 reads unresolved. None of the 16 tests rejects; the smallest nominal p is 0.037 (D at e1 + e18), above the first
Holm threshold 0.05 / 16 = 0.003125. Both operands read unresolved (`orientation_bit_analysis.py` readings: replication
false, (i) false, (ii) false, (iii) unresolved, layout reading false for both). No region is dead (visibility 0.32 to 0.47
on ten regions and 0.059 on the fifth, region 4, against the 0.05 line), so the dead-region rule does not apply and the
live-only verdict does not exist. The predecessor ibm_fez run read -0.155 and +0.103 over five regions at
visibilities of 0.14 to 0.26 on its live regions and two dead regions; the merged run reads 0.32 to 0.47 on ten regions.

### Family

Estimates are means over the 11 regions (the standard error is the scatter of the region values over the square root of 11,
10 degrees of freedom). The C rows test the excess beyond the floor band, so their t and p belong to the excess (merged
floors), not to the raw difference.

| Statistic | Operand | Estimate | SE | t | p | Rejected at Holm step 1 (0.003125) |
|---|---|---:|---:|---:|---:|---|
| G16 ctrl | e1 + e26 | -0.0487 | 0.0443 | -1.10 | 0.2979 | no |
| G16 ctrl | e1 + e18 | -0.0146 | 0.0378 | -0.39 | 0.7081 | no |
| S | e1 + e26 | -0.0423 | 0.0421 | -1.00 | 0.3390 | no |
| S | e1 + e18 | -0.0049 | 0.0345 | -0.14 | 0.8892 | no |
| D | e1 + e26 | -0.0064 | 0.0057 | -1.13 | 0.2857 | no |
| D | e1 + e18 | -0.0096 | 0.0040 | -2.40 | 0.0372 | no |
| G16 swap | e1 + e26 | -0.0472 | 0.0459 | -1.03 | 0.3283 | no |
| G16 swap | e1 + e18 | -0.0117 | 0.0362 | -0.32 | 0.7533 | no |
| G2 move | e1 + e26 | -0.0660 | 0.0316 | -2.09 | 0.0635 | no |
| G2 move | e1 + e18 | -0.0644 | 0.0420 | -1.53 | 0.1558 | no |
| leak16 move | e1 + e26 | +0.0229 | 0.0109 | +2.10 | 0.0625 | no |
| leak16 move | e1 + e18 | -0.0052 | 0.0064 | -0.81 | 0.4394 | no |
| G16 xtwin | e1 + e26 | -0.0358 | 0.0405 | -0.88 | 0.3973 | no |
| G16 xtwin | e1 + e18 | +0.0047 | 0.0314 | +0.15 | 0.8843 | no |
| C = G16 ctrl - G2 move | e1 + e26 | +0.0173 | 0.0372 | -0.22 | 1.0000 | no |
| C = G16 ctrl - G2 move | e1 + e18 | +0.0498 | 0.0390 | +0.77 | 0.4596 | no |

### Falsifiers

- Replication failure with the opposite sign (the row's second falsifier): not fired. G16 ctrl at e1 + e18 is -0.015 +- 0.038
  (t -0.39) against the retained +0.103; the sign differs from the retained one, and no rejected gap carries it. The
  contrast with the retained value (0.118, about 3.1 standard errors of the new mean) is descriptive and outside the
  preregistered family.
- Reading (ii), the gap stays on bit 4 with C beyond its band and G2 not following (the row's first falsifier): not fired.
  Neither operand replicates the control gap, and C lies inside its band for e1 + e26 and has an excess of +0.030
  (p 0.46) for e1 + e18.
- G16 ctrl at e1 + e26 carries the retained sign (-0.049, 31 percent of the retained -0.155, t -1.10), and G16 swap
  (-0.047) equals it within 0.002 (diff_cs -0.0015 +- 0.0125); neither rejects, so reading (iv) reports nothing.

### Floors (analyst decision)

The case did not specify floors for the merged circuits. `compile_case.py --floors-from` builds the parent group, so the
analyst chose the floors of the merged group from the circuits that ran: `--floors-from RECORD --isa ISA` cuts every
member's compiled six-qubit circuit out of isa.qpy (the packed ISA circuit that the device executed, PUB order from
`execution_pubs` of the record), checks that its noiseless law equals the member's ideal law (176 of 176 pairs at
1e-9), and simulates it under the four noise models on the calibration of the dry run. The parent-group floors (the
parent group routed afresh onto the same 11 regions with transpiler seed 64202, `orientation_bit_analysis.py` and
`compile_case.py` are unpinned) are kept for comparison.

| Operand | Merged band, mean of 11 | Parent band, mean of 11 | Excess of C, merged / parent | p, merged / parent |
|---|---|---|---|---|
| e1 + e26 | [-0.0047, +0.0254] | [-0.0063, +0.0229] | -0.0080 / -0.0056 | 1.00 / 1.00 |
| e1 + e18 | [-0.0054, +0.0198] | [-0.0059, +0.0230] | +0.0300 / +0.0268 | 0.46 / 0.50 |

The choice moves the edges by at most 0.003 and the p values by at most 0.04; no verdict, reading or rejection differs
between the two analyses. The retained fez bands were [0, +0.054] and [-0.014, +0.026].

### Exploratory

- D at e1 + e18 is -0.0096 +- 0.0040 (nominal p 0.037, not rejected after Holm) and -0.0064 +- 0.0057 at e1 + e26. The
  asymmetric-readout model of the parent case predicts -0.005 and -0.012; the signs and sizes agree, and the data do
  not separate it from zero.
- The correlation of the control gap with the calibration readout error of the bit-4 qubit has Pearson r +0.37 (p 0.26) at
  e1 + e26 and -0.016 (p 0.96) at e1 + e18, over 11 regions. Correction of 2026-12-01: the first analysis took one list of
  readout errors, read from the bit-4 qubit of the e1 + e26 control, for both operands, and routing puts bit 4 of e1 + e18
  on another qubit in 11 of 11 regions, so its earlier -0.16 correlated the wrong qubit (found by the agy red team of
  docs/archive/reviews/a5-242-redesign/). `readout_errors.json` now holds one list per operand, written by
  `orientation-bit-merged-kingston/readout_qubits.py`.
- Compile property, read from `isa.qpy` by `orientation-bit-merged-kingston/readout_qubits.py`, not a measurement: the swap
  control does not move the measurement. Each swap member measures data bit 4 on the same physical
  qubit as its control in 11 of 11 regions for both operands, so the swap does not change the readout qubit and diff_cs
  carries no readout difference between two qubits. On e1 + e26 the compiled swap is the control's exact non-rz sequence
  (301 shared trailing operations) behind one 3-CZ SWAP of the exchanged pair (99 against 102 CZ), so its carrier path
  equals the control's; on e1 + e18 the router absorbs the exchange within the opening operations (256 shared trailing
  operations, 93 against 92 CZ).
- The scatter of G16 ctrl over regions is 0.147 (e1 + e26) and 0.125 (e1 + e18), and of C 0.123 and 0.129, against the
  retained per-replica scatter 0.0906 and 0.0808 (`sd_per_replica` of the orientation-bit `power.json`) that the
  power table uses. The nominal power of the table (0.926 and 0.644) is
  therefore an upper bound for this run (inference from one run; the scatter of 11 regions carries wide uncertainty).
  A true gap of 31 percent of the retained size at e1 + e26 lies below what the run resolves.

### Reproduction

From the repository root with the pinned environment (`PYTHONPATH=gororoba_quantum`):

```sh
D=docs/evidence/pathion-kernel-map
R=results/live/2026-11-28T052940.223096Z/record.json
I=results/live/2026-11-28T053047.595383Z/isa.qpy
C=results/live/2026-11-28T053047.595383Z/collect.json
"$PYTHON" -B $D/orientation-bit/compile_case.py --floors-from $R --isa $I --out DIR
"$PYTHON" -B $D/orientation-bit/compile_case.py --floors-from $R \
  --seed-transpiler qrng:docs/evidence/anu_qrng/draw-2026-11-27T222523Z.json#33 --out DIR
"$PYTHON" -B $D/orientation-bit/orientation_bit_analysis.py --analyze $C \
  --regions $D/orientation-bit-merged-kingston/regions.json \
  --floors $D/orientation-bit-merged-kingston/floors_merged_compiled.json \
  --readout-errors $D/orientation-bit-merged-kingston/readout_errors.json
```

`regions.json` lists the physical qubits of the 11 replicas (`groups[0].replicas` of the dry-run record) and
`readout_errors.json` (written by `readout_qubits.py --out`, checked by `--check`) the calibration readout error of the qubit
measured into data bit 4 of each region, one list per operand (`placed_qubit_calibration`, qubit read from each operand's control PUB of isa.qpy). The second floors command writes
`floors_parent_group.json`, whose analysis is `analysis_floors_parent_group.json`. The analyzer takes the collect entry of
either group name (`entry_group`), so the merged entry needs no copy of the retained rule.

### Open

- The acquisition entry of the run is registered in `docs/state/research_state.json` as
  `ibm-kingston-a5-242-orientation-merged`; no claim cites it yet.
- `compile_case.py --check` reports 77 float differences from case_compile.json at HEAD with and without this change
  (relaxation block, about 1e-5), a pre-existing environment drift.
