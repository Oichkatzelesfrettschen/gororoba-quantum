# Written case: Gram-moment pattern basis on ibm_fez, ibm_marrakesh and ibm_kingston

Status: approved by the owner on 2026-11-29 (question tool, 16:47 UTC): "Approve and submit". Submitted the same hour;
the submitted runs are 2026-11-29T164815.625191Z (ibm_fez), 2026-11-29T164915.521637Z (ibm_marrakesh) and
2026-11-29T165013.404827Z (ibm_kingston). Each of the three jobs is
a binding dry run and `--submit` back to back through `scripts/approved_run.sh`, with
`scripts/pathion_kernel_map_check.py pathion_gram_moment_basis MIN_REPLICAS 15` as its check (MIN_REPLICAS 8 on fez and
kingston, 6 on marrakesh), which re-plans on the calibration in force and admits the fresh plan only inside those bounds.

## What it measures

The four-qubit Gram-moment circuit of `pathion_gram_moment` (retained ibm_kingston run 2026-11-28T231158.410069Z) reads
p_2 = tr((B^* B)^2) / 2 of one 2 x 2 coset block B = M / 2 of a two-term operand e_i + t e_j: 1/2 when the block is
aligned (det M = 0) and 1/4 when it is misaligned. The circuit depends only on the block's sign pattern
(s_i(x), s_i(y), s_j(x), s_j(y), t), so the 416 blocks of the A_5 operands with t = +-1, the A_6 and A_7 operands up to
nullities 28 and 60, and the A_5 complex operands at t = +-i use 16 circuits up to global phase
(`gororoba_quantum/pathion_gram_moment_tower.py`, `basis_blocks`): 8 real patterns, which the retained run already
used, and 8 at t = +-i, which no device has run. Group `pathion_gram_moment_basis` runs each pattern once with both
moments (32 members, 33 PUBs with the readout reference).

Question: does each of the 16 patterns read on its correct side of 3/8 on three Heron devices, the 8 complex patterns
included? The summary then maps every operand onto the measured pattern table, so each nullity it reports (8, 12, 4 and
0 for both signs at A_5; 28, 24, 0, 60 and 32 at A_6 and A_7; 16, 12, 12 and 8 over C) is the measured classification of
the operand's patterns weighted by cd_core's block census. It is not an independent device reading per block, and the
case claims no more than the pattern table.

Why a noise simulation cannot answer it: the dry runs' Aer model assumes the reported gate and readout errors with
independent depolarization; the quantity is whether the compiled circuits, with the S and S-dagger phases of the complex
patterns, keep both classes on their side of 3/8 on these chips. The model is the prediction.

## Jobs, shots, seconds

Primary account (496 s remaining at the dry runs, instance sha256 e3de05b6901e), 8,192 shots per circuit, repetition
delay 20 us, replica floor 0.5, reserve 20 s, minimum remaining 20 s, `--max-execution-seconds 30` and
`--max-total-execution-seconds 30` per job. Estimates are the check's 2 + shots * sum(rep_delay + scheduled duration).
Two billing forms: the retained run's ratio of billed to estimated seconds (23 / 16.9 = 1.36, one job) and the
capabilities note's additive form (about 2 s per sub-job plus the shot loop); both give about 11 s per job. Dry runs at
commit 10a8c034a of branch pathion-gram-moment-tower; seeds from `docs/evidence/anu_qrng/draw-2026-11-28T081947Z.json`.

| Job | Backend | Dry run | Replicas | PUBs | Estimate | Expected billed | Seeds | Exclusions |
|---|---|---|---|---|---|---|---|---|
| 1 | ibm_fez | 2026-11-29T063605.864320Z | 15 | 33 | 7.9 | 11 | #252, #253 | 2-4, 16 |
| 2 | ibm_marrakesh | 2026-11-29T063700.931743Z | 12 | 33 | 8.2 | 11 | #254, #255 | none beyond the policy |
| 3 | ibm_kingston | 2026-11-29T063741.120047Z | 15 | 33 | 8.1 | 11 | #256, #257 | 0-4, 16 |

Total: estimate 24.2 s, expected billed about 33 s, worst case of the ceilings 90 s, against 496 s.

Model prediction (Aer): 0 of 16 patterns misclassified on each device; aligned means 0.485 to 0.489, misaligned 0.253
to 0.255, first-moment means 0.498 to 0.499.

## Preregistered readout and decision rules

Replica intervals are Student t over the placed replicas; pooled values pool all replicas' shots. Per job:

1. Classification: on the pooled p_2 every one of the 16 patterns lies on its side of 3/8, and on at least 75 percent of
   the non-void replicas for each pattern. A miss names the pattern, its t and its p_2.
2. Complex patterns: the 8 patterns at t = +-i satisfy rule 1 on their own; their aligned and misaligned means are
   reported beside the real ones, and a difference larger than the replica interval is reported as a phase-dependent
   device error.
3. Null: the misaligned mean lies in [0.235, 0.265]; the implied selector relaxation r = 2 sqrt(null) - 1 is reported
   beside the bound sqrt(3/2) - 1.
4. Signal: the aligned mean is at least 0.45; the visibility (aligned - misaligned) / (1/4) is reported.
5. Blind control: the first-moment mean lies in 0.5 +- 0.03 and no first-moment pattern leaves [0.45, 0.55].
6. Void rule: a replica whose first-moment mean leaves 0.5 +- 0.10 is void for every rule and stays void.
7. Stopping rule: one job per row. No resubmission after a failed rule; exit codes 4 and 5 of `approved_run.sh` are
   never rerun. A job whose check refuses (exit 1 or 3) is reported, and the remaining jobs run.
