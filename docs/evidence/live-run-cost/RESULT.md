# Cost of a live_run dry run: result

Measured on 2026-12-27 and 28 on the build host (6 cores, 12 threads) at load averages of 17 to 45 from other work.
Prediction: [PREDICTION.md](PREDICTION.md). CPU time decides, since wall time depends on the other work.

## Verdict

The prediction holds. One dry run of `kernel_label_shifts` (78 circuits, 4 replicas), original and changed code started
at the same moment on one calibration:

| | Original | Changed |
|---|---|---|
| User CPU time | 713 s | 249 s |
| Wall time | 10 min 48 s | 4 min 41 s |
| Peak memory | 3.11 GB | 2.16 GB |

`isa.qpy.sha256` is equal. In `record.json` every circuit, placement, score and predicted number is equal; the fields
that differ are times, the commit, the run id and digest, Aer's thread report and the declared
`parallel_experiments`.

## Mechanisms

| Mechanism | Change | CPU before, after (s) | Output |
|---|---|---|---|
| `CircuitInstruction.operation` builds a Python gate at each read | walks read `name`, `params`, `is_control_flow()` | `_ops` 1.4, 0.5; target check 3.6, 1.4 | equal |
| Every instruction's calibration was compared, repeats included | each distinct (name, qubits) once | match 7.5, 0.8; fingerprint 7.6, 0.7 | equal |
| A static circuit was copied before its duration was read | the circuit itself is read | 8.5, 0.6 | equal |
| Fusion copied each circuit three times through `append` | one pass of native appends | 6.6, 0.9 | equal QPY bytes |
| The relaxation pass built one error per delay | one error per distinct delay and qubit | with the next row | equal counts |
| Aer ran one 6-qubit circuit at a time on 12 threads | circuits side by side, one thread each | one simulation 120, 46; wall 109, 20 | equal counts |
| The process pool restarted when the item count changed, 13 times in one run | one pool of the process budget | inside the full run | equal order |

The first six rows come from one captured planning input, original and changed code in separate processes.

## Processor against graphics card

Noisy density matrices of synthetic circuits, Aer 0.18.4 with CUDA, RTX 4070 Ti, 4,096 shots, best of two runs
(`aer_width_sweep.py`; exploratory, stopped by its time limit before 11 qubits):

| Qubits | Circuits | CPU, one at a time | CPU, six at a time | GPU, cuStateVec | Counts |
|---|---|---|---|---|---|
| 6 | 78 | 17.2 s | 7.0 s | 10.1 s | equal |
| 8 | 24 | 16.4 s | 3.7 s | 1.8 s | equal |
| 10 | 12 | 13.0 s | 14.3 s | 1.1 s | equal |

Single precision on the card was slower at each width and changed the counts. `GPU_MIN_ACTIVE_QUBITS` is 11, and the
pinned environment's Aer has no CUDA build, so no run takes the card today. The sweep suggests a threshold of 8.
A change waits for a CUDA build under the repository's Aer identity check and a sweep on captured circuits.

## Limits

- One family, one device and one host. Families with mid-circuit measurement keep one circuit at a time.
- The side-by-side setting changes the declared policy from 1 to 0, so submitting a
  dry run approved before this change plans again in place of reusing its predictions. Records that state 1 still
  replay.
