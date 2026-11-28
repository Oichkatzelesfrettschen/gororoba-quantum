# Written case: second Gram moments of the two-term A_5 coset blocks on ibm_kingston (pgm)

Status: approved by the owner on 2026-11-28 (question tool, 23:10 UTC): "Approve and submit" on ibm_kingston, primary account, one job of 81 PUBs, 14 replicas, 8,192 shots, estimated 16.9 s against a 30 s ceiling. The run is a binding dry run and `--submit` back to back through
`scripts/approved_run.sh` with `scripts/pathion_kernel_map_check.py pathion_gram_moment 8 30` as its check. Dry run of
record: [2026-11-28T230656.807321Z](record.json), calibration 2026-11-28T22:37:16Z, code `gororoba_quantum/pathion_gram_moment.py`.

## What it measures

For each operand e_i + e_j of the retained Fez kernel map (e_1 + e_10, N = 8; e_1 + e_18, N = 12; e_1 + e_26, N = 4; the
invertible e_1 + e_17, N = 0), the 16 two-dimensional coset blocks {x, x XOR m} of L_a, each a 2 x 2 signed matrix M
read from `cd_core` (tested equal to the restriction of `cd_core.left_mult_matrix_exact`). One four-qubit circuit per
block prepares a data-reference Bell pair, applies the selector block encoding of B = M/2 and then of B^T, and measures
all four qubits. The probability that both selectors read 0 is the unconditional second moment
p_2 = tr((B^T B)^2)/2: 1/2 on an aligned block (det M = 0, one kernel dimension) and 1/4 on a misaligned one, so the
number of blocks above 3/8 is an integer estimate of N with no visibility division and no postselection denominator.
Sixteen one-selector circuits on the blocks of e_1 + e_10 measure the first moment p_1 = 1/2 on every block, the blind
control. Full depolarization of the two selectors also yields 1/4, so the misaligned blocks are the null and the aligned
blocks carry the signal. 80 members, each 2 or 3 routed CZ.

## Why a noise simulation cannot answer it

The calibrated model of the dry run predicts aligned 0.484, misaligned 0.250, first moment 0.494 and every count exact;
FakeFez and FakeMarrakesh give the same picture (aligned 0.49, misaligned 0.244). The question is the device's: whether
measurement relaxation (|1> read as |0> during the 2.18 us Kingston readout) and T1 decay lift the misaligned null above
1/4 and compress the aligned blocks, which the depolarizing-type model does not represent, and whether the unconditional
moment stays visibility-free at 2 to 3 CZ on hardware. The retained Fez kernel map refuted its calibrated model by about
a factor 2 in visibility at depth (`results/live/PATHION_KERNEL_MAP_FINDINGS.md`); this run measures the model error at
the shallowest depth the A_5 blocks reach, against an observable with an exact null.

## Backend, shots, seconds

| Run | Account | Dry run | Replicas (scores) | PUBs | Estimated seconds |
|---|---|---|---|---|---|
| ibm_kingston | primary (519 s remaining, instance sha256 e3de05b6901e) | `2026-11-28T230656.807321Z` | 14 (0.92 to 0.78), qubits 0-4 and 16 excluded | 81 | 16.9 |

8,192 shots per circuit, repetition delay 20 us, replica floor 0.5, ceiling 30 s, reserve 20 s. Seeds: transpiler
`qrng:docs/evidence/anu_qrng/draw-2026-11-28T081947Z.json#200`, simulator `...#201`.

## Preregistered readout and decision rules

Replica intervals are Student t over the placed replicas; pooled values pool all replicas' shots.

1. Resolution: on the pooled p_2 the block count equals N for all four operands (8, 12, 4, 0), and on at least 12 of 14
   replicas for each operand. A miss names the block.
2. Null: the mean p_2 of the misaligned blocks (36 blocks over the four operands) lies in [0.235, 0.265]; its signed
   offset from 1/4 is reported with its interval. An interval that excludes 1/4 by more than 0.015 refutes the
   depolarizing-null reading on this device and is reported as a measured bias of the null.
3. Signal: the mean p_2 of the aligned blocks (24 blocks) is at least 0.45 (model 0.484); the linear estimate
   N_hat = sum of 4 (p_2 - 1/4) is reported beside the count, with N_hat / N as the measured visibility.
4. Blind control: the first-moment mean lies in 0.5 +- 0.03 and no first-moment block leaves [0.45, 0.55].
5. Void rule: a replica whose first-moment mean leaves 0.5 +- 0.10 is void for every rule and stays void.
6. Stopping rule: one job. No resubmission after a failed rule; exit codes 4 and 5 of `approved_run.sh` are never
   rerun.
