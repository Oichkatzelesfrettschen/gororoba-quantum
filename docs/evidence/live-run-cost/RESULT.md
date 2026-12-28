# Cost of a live_run dry run: result

Measured on 2026-12-27 and 28 on the build host (6 cores, 12 threads) at load averages of 17 to 45 from other work.
Prediction: [PREDICTION.md](PREDICTION.md). CPU time decides, since wall time depends on the other work.

## Verdict

The committed code saves 66 percent of the CPU time of a dry run. The prediction of at least 40 percent named three
mechanisms and was written from a profile of `kernel_phase_correction`. Those three were never timed alone in an
unprofiled run, so their share is unknown and that prediction stays untested. Of its parts, the walks and `fuse` fell by
more than half as predicted, and `idle_padding.pad` fell by 45 percent, short of it. One dry run of `kernel_label_shifts` (78 circuits, 4 replicas), original and changed code started
together on one calibration:

| Pair | Original, CPU and wall time | Changed, CPU and wall time | CPU saved |
|---|---|---|---|
| **Committed code** (48acc135f) | 603 s, 7 min 8 s | **204 s, 2 min 37 s** | **66 %** |
| First six mechanisms, with a one-pool `parallel.py` | 713 s, 10 min 48 s | 249 s, 4 min 41 s | 65 % |
| The same and named groups only | 725 s, 10 min 54 s | 224 s, 5 min 12 s | 69 % |

Peak memory fell from 2.8 to 3.2 GB to 2.2 GB. The two versions of a pair started together and shared the machine, so
the seconds of different pairs do not compare. The branch does not carry the one-pool `parallel.py` of the lower rows.
The registry's own share was not measured. The original is `main` at 9557909f6, c0c67d195 and 12c31b164, in the order
measured (rows two, three and one). Each run had 12 threads, twice the count the runbook advises beside other work.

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
| A run of one campaign built all 43 registered groups, the standalone ones twice | a registry builds the named groups | inside the full run | equal |

The first six rows come from one captured planning input, original and changed code in separate processes.

## Processor against graphics card

Noisy density matrices of synthetic circuits, Aer 0.18.4 with CUDA, RTX 4070 Ti, 4,096 shots, better of two runs, load
average 34 to 43, six threads, depolarizing noise alone (`aer_width_sweep.py`; exploratory). Seconds of wall time, with the CPU time of the
same run in parentheses:

| Qubits | Circuits | CPU, one at a time | CPU, six at a time | GPU | GPU, cuStateVec |
|---|---|---|---|---|---|
| 6 | 78 | 14.6 (9.6) | 8.0 (9.9) | 6.7 (4.6) | 8.5 (4.1) |
| 7 | 40 | 9.1 (9.0) | 2.9 (10.9) | 1.6 (1.7) | 1.7 (1.5) |
| 8 | 24 | 2.8 (6.7) | 5.5 (6.4) | 2.0 (0.9) | 2.7 (0.9) |
| 9 | 12 | 9.4 (8.9) | 4.3 (8.6) | 0.7 (0.3) | 0.7 (0.4) |
| 10 | 12 | 18.0 (20.0) | 9.7 (19.5) | 0.5 (0.3) | 0.4 (0.4) |
| 11 | 6 | 22.0 (29.7) | 12.7 (28.4) | 0.5 (0.4) | 0.4 (0.4) |

CPU and GPU gave equal counts at one seed in double precision at every width. Single precision changed the counts at 7,
9 and 11 qubits and was no reliable gain. An earlier sweep with longer circuits put the CPU ahead at 6 qubits (7.0 s
against 10.1 s), so 6 qubits is near the crossover in wall time. `GPU_MIN_ACTIVE_QUBITS` is 11, and the pinned
environment's Aer has no CUDA build, so no run takes the card today. Wall times at this load scatter by a factor of two
(8 qubits: 2.8 s and 5.5 s at equal CPU time), so the CPU times carry the comparison: from 7 qubits on the card needs
less than a fifth of the processor time. A threshold of 7 or 8 is a proposal for a quiet machine to test. The change
waits for a CUDA build under the repository's Aer identity check and a sweep on captured circuits.

## Limits

- The process pool restarts when a call has fewer items than workers: 13 times in the profiled run before the registry.
  That file is bound by digest in retained evidence, so the branch keeps its bytes, and the registry removes the
  restarts that other groups caused.
- Aer reported success without counts when `max_memory_mb` held fewer than one shot state of a dynamic batch, at either
  setting; `get_counts` then raises. Batches with one or four dynamic members gave equal counts at both settings, at 3
  and 10 qubits.
- One family, one device and one host. Families with mid-circuit measurement keep one circuit at a time under the
  default method; under `--local-compute-method density_matrix` they too run side by side, with equal counts in the
  batches tried.
- The side-by-side setting changes the declared policy from 1 to 0, so submitting a
  dry run approved before this change should plan again in place of reusing its predictions. That is read from the
  description of `approved_family_design`, not tried. Records that state 1 still
  replay.
