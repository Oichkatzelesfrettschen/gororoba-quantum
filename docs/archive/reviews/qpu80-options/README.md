# QPU-80 next step (A5-242 close-out): agy Neon red team and reconciliation

The owner's instruction of 2026-12-02 was to red-team each option for QPU-80 with agy neon high, reconcile the findings,
have the Advisor review them, and proceed with the best method. agy gemini-4-neon-high ran read-only, with every agy
MCP server disabled, on one [brief](brief.md): [report](agy-gemini-4-neon-high.md).

## Reconciled method

| Option | Red-team finding | Disposition |
|---|---|---|
| O1, close A5-242 at unresolved | recommended, after the record fixes; its "no zero-QPU computation can change the reading" was contradicted by O4a | done: ledger row A5-242 is `boundary` with the closing basis, and claim `ibm-kingston-a5-242-orientation-merged-unresolved` cites the merged run |
| O2, offline swap design | SabreSwap undoes the relabeling with one SWAP (e1 + e26) or within the opening operations (e1 + e18); Qiskit 2.6 has no routing constraint on final sites; a post-routing permutation costs 3 to 9 CZ; the swap enters no A5-242 verdict | not built. The prefix SWAP and the shared tails were verified on the archived compile; the SabreSwap trace and the permutation costs are reviewer-computed and recorded in the merged design doc |
| O3, region-1 check | reviewer-computed: twirling removes region 1's -0.14 XX-arm gap, and the twirled arm is shot-noise limited, but four confounders (baseline compile, measurement twirling, about 3.8 times the pulse density, one of 32 randomizations retained) block a mechanism | recorded as descriptive, not retained as a record |
| O4a (reviewer's fourth option), coherent idle phase on the 2026-11-06 ibm_fez compile | the one zero-QPU computation that could change the parent case's "no noise model predicts it" | run: prediction committed first (`fez_scan_prediction.md`, with the joint P3 added before the joint scan), `fez_forward_scan.py` and `fez_scan.json` (gates core-bit4-fez-scan-replay and -self-test). One static idle phase of 5 kHz reproduces the whole sign pattern (-0.110, -0.077 at nullity 4; +0.088, +0.039 at nullity 12) in every region; the parent statement is scoped to incoherent models |
| O4b, frozen-ISA hardware ablation | for device physics only, not needed for A5-242 | not proposed |

## Record defects

| Defect | Disposition |
|---|---|
| The module docstring said diff_sm loses the readout difference | fixed: diff_cs, control minus swap, loses it, and diff_sm keeps it |
| bit4 README: "M2 beats M0 on both twins on 8 of 8" | fixed: 6 of 8 and 7 of 8 (verified in `oos.json`) |
| merged doc: the carrier path "may still differ" | fixed: on e1 + e26 the swap is the control's exact tail behind one SWAP (verified) |
| merged doc: "exits 0" and "still waits for approval" | fixed: dated |
| merged doc: power table scatter named 0.083 and 0.082 | fixed: `sd_per_replica` 0.0906 and 0.0808 |
| bit4 README: unclipped matched visibility; "M2 fails in every region" | fixed: the scale is stated as unconstrained; scoped to the fit unit and twins (8 of 8), with 7 of 8 and 4 of 8 on the e3 units |
| ledger row A5-242 and research state behind | fixed |
| parent doc: "family of 14"; "not on main yet"; awaiting approval | fixed: 16; rows named; status withdrawn and dated |

The Advisor's review of PR 1139 added the joint test (a per-unit scan cannot show one point giving the joint pattern), the
verification of the established claim's numbers against `analysis_floors_merged_compiled.json` and `power.json`, and the
pin of the duration sub-table. The reviewer choice and the merge rest on the owner's close-out instruction. The Advisor reviewed the reconciled method
before execution, and reviews the diff last.
