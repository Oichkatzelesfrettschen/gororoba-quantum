# A_5 scalar-mutation successor: Heron r2 routing red team and reconciliation

Subject: a plan to run the successor experiment of the [identifiability record](../../../evidence/a5-scalar-mutation-identifiability/README.md)
on IBM Heron r2, read on 2026-11-30 after issue [#1067](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/issues/1067)
closed. A rerun of the pure-complex nullities or the compiled SELECT sign maps cannot separate A_5 from B_t (A5-720;
the sign maps under B_t are retained by PR 1099, pool row MATH-303), so the plan asked which device runs the successor's
observables.

Files: [brief.md](brief.md) (the brief agy received, paths made repository-relative), [neon-report.md](neon-report.md)
(`agy --model gemini-4-neon-medium -p`, MCP servers disabled, read-only; `git status` unchanged after the run), and
[heron-targets-2026-11-30T0323Z.json](heron-targets-2026-11-30T0323Z.json) (`scripts/heron_target_snapshot.py` output,
usage block removed).

## Reconciliation

| Neon finding | Verdict | Evidence |
|---|---|---|
| Replicating Garnet s124 tests no B_t parameter | holds | s124 reads a pure-complex nullity, which is t-invariant (A5-720) |
| 2 to 3 qubit circuits miss the 16-qubit IBM routing rule; packing is throughput, not width | holds | [machine-routing.md](../../../notes/machine-routing.md) routing table; AGENTS.md "QPU time and calibration" |
| ibm_kingston outranks ibm_fez for static shallow circuits | holds at tile level | best 16 disjoint 3-qubit chains (selector centered, one-hop buffer, couplers below 0.05, dead and readout >= 0.1 qubits and kingston 0 and 1 excluded; score 1.5 (cz_ab + cz_bc) + sum readout + 4 sum sx) from the snapshot: mean 0.0288 kingston, 0.0337 fez, 0.0457 marrakesh; worst readout asymmetry 0.0137, 0.0176, 0.0491. Against it: kingston failed null N_hat, the odd part and one within-arm repeat in the parallel-coset run where fez was uninformative ([PATHION_KERNEL_MAP_FINDINGS.md](../../../../results/live/PATHION_KERNEL_MAP_FINDINGS.md)) |
| Kingston exclusion of qubits 0 to 4 and 16 | unsourced | the capability note documents qubits 0 and 1 only |
| The record's X law drops the sign eta | partly refuted | the identifiability README, line 66, states the squared-singular-value contrast ((1-r)^2 - (1+r)^2)/((1-r)^2 + (1+r)^2) = -2r/(1+r^2), equal to the analysis's X law 2 eta r/(1+r^2) at eta = -1 only; the wording needs "at eta = -1" |
| Protocol A's Z reading alone fails the mutation test | holds | the analysis's own "Falsification limitation"; [Hardware probes](../../../notes/algebra_circuit_rules.md#hardware-probes) |
| The shot law imports IQM heralding, phi and V | holds | the analysis's section 15 states an assumed visibility and inherited dispersion |
| Twirling and DD help (the orchestrator's earlier claim, not a Neon finding) | withdrawn as a device advantage | [hardware-controls.md](../../../notes/ibm_quantum/hardware-controls.md) section 7.1 and G5 predate the one retained A/B: the ibm_kingston coherent-phase case ([CASE-approval.md](../../../../results/live/2026-11-30T012150.797374Z/CASE-approval.md), PR 1088) ran baseline, XX DD and DD with twirling on one placement; DD brought pair B from 9.8 to 12.0 and twirling removed the e_1 + e_3 offset, read on one six-qubit placement and reported, not decided under its rule 2, so it sets no default and no device ranking |
| Conjecture: rzz(2 arctan r) gives <X_s> = (1-r^2)/(1+r^2) with one entangler | identity holds; classed as a device calibration | it reads back a programmed angle and holds no multiplication operator; pool row MATH-304; the [density-matrix comparison](rzz-witness/README.md) gives it a shot ratio of 6.0 over Protocol B at r = 1 |

The table rows name every Neon citation that was opened on the page; the report's other citations were not opened, and their wording carries no weight here. The Advisor reviewed the reconciliation last and moved the device question behind the routing question. The X-law wording fix of the identifiability README lands in the same change.

## Decisions (owner, 2026-11-30)

- The successor case routes to IQM Garnet, where the A5-669 case ran, so the device stays fixed and only the observable
  changes; ibm_kingston if a Heron arm is ever added.
- The case is built by the session of PR 1093 (`a5-mutation-label-swap`) on that PR's requirements map; pool row QPU-137.
