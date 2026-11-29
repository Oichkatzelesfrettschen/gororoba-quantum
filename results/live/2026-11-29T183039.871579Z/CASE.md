# Written case: complex kernel map on ibm_fez, ibm_kingston and ibm_marrakesh

Status: awaiting the owner's approval. Nothing is submitted until the owner approves this case. Each of the three jobs is
a binding dry run and `--submit` back to back through `scripts/approved_run.sh`, with
`scripts/pathion_kernel_map_check.py pathion_complex_kernel_map 4 30` as its check (both arms of each operand route to
one CZ count, at least 4 replicas, estimated charge at most 30 s), which re-plans on the calibration in force.

## What it measures

`gororoba_quantum/pathion_complex_kernel_map.py` (branch pathion-complex-kernel-map) runs the six-qubit kernel map of
`pathion_kernel_map` for five operands, each in its minus and plus arm (10 circuits, one parametrized template per
operand):

| Operand | Nullity | Circuit | Twin pair |
|---|---|---|---|
| e_1 + i e_3 | 16 over C | the real map of e_1 + e_3 plus S on data qubit 1 and S on the selector (two virtual rz gates) | A |
| e_1 + e_3 | 0 | the pinned real map; not run before on any device | A |
| e_1 + i e_26 | 12 over C | the real map of e_1 + e_26 plus S on data qubit 4 and on the selector | B |
| e_1 - i e_26 | 12 over C | the same with S-dagger | B |
| e_1 + e_26 | 4 | the pinned real map; ran on ibm_fez on 2026-11-06 (`results/live/PATHION_KERNEL_MAP_FINDINGS.md`) | B |

The selector contrast c = P_plus(s = 0) - P_minus(s = 0) is N / 16 ideally, with N the nullity over C, and t^2 = -1
swaps aligned and misaligned pairs, so a complex operand and its real twin read N_C + N_R = 16. The two operands of a twin
pair share one SELECT (same i and j) and differ by two virtual rz gates, so they share one compiled CZ skeleton and, under
a contraction of the selector contrast by a visibility V that the two share, c_C + c_R = V and

    N_C_hat = 16 c_C / (c_C + c_R)

reads the complex nullity with no visibility division. This is the decision quantity. Ratios across twin pairs (A
against B) are not used: the retained real map shows an i ^ j-dependent loss.

Pool row QPU-68 asks for this Heron reading; the pattern-basis case of PR 1059 read the complex strata through the
four-qubit coset blocks, and this case asks whether the full six-qubit map, at its depth, still reads them.

Why a noise simulation cannot answer it: the calibrated Aer model predicts visibility 0.50 to 0.74 and 32 of 32 resolved
output signs for these circuits, while the retained ibm_fez real map at 155 to 167 routed CZ measured visibility 0.09 to
0.12 with intervals touching zero (e_1 + e_26: 0.094 [-0.03, 0.22], 23 of 32 signs). The model is not a reliable
prediction at this depth; the device is the quantity.

## Jobs, shots, seconds

Primary account (about 462 s remaining after the basis runs; `usage()` is read in the submitting process), 32,768 shots
per circuit (the visibility measured on the real map needs the shots: at V = 0.1 a twin-pair contrast of 0.075 against
a per-replica standard error near 0.004), repetition delay 20 us, replica floor 0.5, reserve 20 s, minimum remaining
20 s, `--max-execution-seconds 60` and `--max-total-execution-seconds 60` per job. Estimates are the check's; the basis
runs billed 1.27 to 1.59 times their estimates. Dry runs at commit 9edaea541; seeds from
`docs/evidence/anu_qrng/draw-2026-11-28T081947Z.json`.

| Job | Backend | Dry run | Replicas | PUBs | Routed CZ | Estimate | Expected billed | Seeds | Exclusions |
|---|---|---|---|---|---|---|---|---|---|
| 1 | ibm_fez | 2026-11-29T183039.871579Z | 7 | 11 | 117 to 149 | 14.2 | 18 to 23 | #258, #259 | 2-4, 16 |
| 2 | ibm_kingston | 2026-11-29T183128.057508Z | 10 | 11 | 130 to 155 | 15.5 | 20 to 25 | #260, #261 | 0-4, 16 |
| 3 | ibm_marrakesh | 2026-11-29T183231.065195Z | 8 | 11 | 130 to 155 | 15.4 | 20 to 25 | #262, #263 | none beyond the policy |

Total: estimate 45.1 s, expected billed 58 to 73 s, worst case of the ceilings 180 s, against about 462 s.

Each submitted job joins the account's service list, so until this branch's runs are retained on main,
`scripts/retain_run.sh` of every session refuses (the inventory audit compares the service with the retained archive).

Model prediction (Aer, 32,768 shots): N_C_hat 16.0 for pair A and about 12.4 to 12.5 for pair B on each device; the model
visibility c_C + c_R reads 0.52 to 0.74.

## Preregistered readout and decision rules

Pooled values pool all replicas' shots; replica intervals are Student t over per-replica values. Per job:

1. Resolution: a twin pair is resolved when the pooled c_C + c_R exceeds 4 pooled standard errors; an unresolved pair
   is reported as unresolved and enters no other rule.
2. Pair A: on a resolved pair, N_C_hat lies in [14, 16.5] pooled, and c_R (e_1 + e_3) lies within 3 standard errors of
   0 (the real twin has no aligned pair).
3. Pair B: on a resolved pair, N_C_hat lies in [10, 14] pooled for e_1 + i e_26 and for e_1 - i e_26, and the two
   complex signs agree within their replica interval.
4. Visibility: c_C + c_R is reported per pair and per replica beside the model's value and the retained real map's.
5. Output signs: the 32 per-output contrast signs are reported per operand against the ideal; no rule depends on them.
6. Void rule: a replica whose pair-A visibility c_C + c_R is at or below 0 is void for every rule and stays void.
7. Stopping rule: one job per row. No resubmission after a failed rule; exit codes 4 and 5 of `approved_run.sh` are
   never rerun. A job whose check refuses (exit 1 or 3) is reported, and the remaining jobs run.
