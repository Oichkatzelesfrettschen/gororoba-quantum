# Running quantum jobs fast on a busy machine

Inventory of the Python that plans, simulates and records an IBM run, with the cost of each part and the setting to use.
Measurements: [live-run-cost](../evidence/live-run-cost/RESULT.md). Library options:
[library-flags.md](library-flags.md). Memory caps: [compute-flags.md](compute-flags.md). Earlier planner work:
[simulation-cost-levers.md](simulation-cost-levers.md).

## Rules, in order of effect

1. **Do the work once.** Most of the saving came from removing repeated work, which helps on every machine and under any
   load.
2. **Give each small circuit one thread and run circuits side by side.** Threads inside a 6-qubit density matrix
   wait for each other, and on a busy machine they wait for other programs too.
3. **Name the group.** `--groups NAME` builds that campaign alone.
4. **Cap the workers beside other work:** `GOROROBA_WORKERS=6` on a 12-thread host. The dry run and its submission
   need one value, since the policy records the thread count.
5. **Compare CPU time** (`/usr/bin/time -v`, "User time") when other programs run; wall time measures them too.
6. **Take the graphics card for static density matrices of 7 or more qubits** once the environment has a CUDA build.
   The card's work leaves the processor free, which matters most under load.

## Inventory

CPU seconds on one captured plan of 78 circuits and 4 replicas, before and after; "profile" marks a share read from
cProfile, which inflates Python calls.

| Function | Calls in a run | Before | After | State |
|---|---|---|---|---|
| `local_compute.run`, unpadded circuits | 1 | 120 | 46 | changed |
| `local_compute.run`, idle-padded circuits | 1 | 121 | 45 | changed |
| Aer `execute` inside each | 2 | 59 | 31 | changed: circuits side by side |
| Aer `assemble_circuits` | 2 | profile | 37 s of 138 s, both calls | open: Python builds every gate for Aer |
| `local_compute._assemble_delay_noise` | 2 | profile, 119 s | profile, 29 s | changed |
| `packing.fuse` (78 circuits) | 7 | 6.6 | 0.9 | changed |
| `live_run.compiled_violations` | 8 | 3.6 | 1.4 | changed |
| `live_run.check_target_matches_properties` | 2 | 7.5 | 0.8 | changed |
| `live_run.fingerprint` | 1 | 7.6 | 0.7 | changed |
| `live_run.duration_s` | 2 or more | 8.5 | 0.6 | changed |
| `idle_padding.pad` | 1 | 7.8 | 4.3 | changed |
| `live_run._ops` (78 circuits) | about 30 | 1.4 | 0.5 | changed |
| `local_compute.is_dynamic` (390 circuits) | about 7 | 1.1 | 0.4 | changed |
| `experiments.all_experiment_groups` | 1, and the standalone part twice | profile, 82 s | the named group | changed |
| `parallel.ordered_map` | many | 13 pools a run | the named group's calls | open: the pool restarts when a call has fewer items than workers; the file is bound by digest in retained evidence |
| `live_run.execution_pubs` | 7 | profile, 88 s after round one | profile, 47 s | open: the same circuits are fused seven times |
| `kernel_echo_frames.group`, `kernel_label_shifts.group` | 1 each when named | profile, 19 and 16 s | same | open: `kernel_echo_frames.circuits` takes 2.5 of 2.7 s of the group and the exact laws 0.1 s (timed 2026-12-28, no profiler); `kernel_label_shifts` not timed |
| `qpy.dump` of the archive | 3 | profile, 3.5 s | same | small |

## Costly replays

The `seconds` of a gate in `ci/gates.json` are processor seconds over all workers. To find the next cost, sort the gates
by that field, then sample the program with `py-spy record --subprocesses --nonblocking -r 25`; the blocking mode starves
a pool.

- A program whose sha256 stands in a retained record keeps its bytes. `scripts/pinned_replay.py PROGRAM ...` runs it with
  exact faster functions; `ROUTES` lists the programs it covers, and the gates call it. To add one, write the function,
  compare it with the pinned one in `tests/scripts/test_pinned_replay.py`, and replay a whole record.
- `scripts/ghost_run.py` cuts the circuits of one run and calibration into at most 64 shards on the processor, each with
  the Aer seed its first circuit has in the whole run, so the counts do not depend on the number of workers. Aer fuses
  the gates of a density matrix only above 7 qubits by default; the program turns fusion on for the processor. With it
  the 49 merged runs and all 818 added pairs give their retained counts again (2027-01-02). The pairs take 7,153
  processor seconds a slice in the mean, half an hour on four threads of the build host. The card is unmeasured.
- `ci/runner_image_records.py write` mounts an overlay on the live tree in place of a copy and refuses the record if the
  tree changed during the run, tool caches aside.
- Tried and left: batching or caching the retention grids of `qi_pathion_null_phase_scan_cases.py`, and the product inside
  the fit of `iqm_grover_plane_case.py`, whose record needs equal bits.

The times of each form, the slower ones too, stand in gororoba-infrastructure `python-libraries/optimization.md`
("Programs bound by digest, and exact arithmetic").

## Tools tried and their place

| Tool | Finding |
|---|---|
| Threads inside one circuit | slower and costlier than one thread per circuit at 6 to 7 qubits; at 8 qubits the sweeps disagree |
| Processes | the pool serves Python work; Aer's own threads serve a batch without copying the noise model |
| CUDA cores through Aer | equal counts and less CPU time at every width of the sweep |
| cuStateVec | within the noise of plain CUDA below 12 qubits |
| Tensor cores | use half, bfloat16 or 8-bit matrices; these simulations need complex doubles. Single precision already changed counts |
| OptiX and ray-tracing cores | trace rays through triangles; no step of these runs has that form (reasoning, unmeasured) |
| Numba, JAX, CuPy | no hot loop in the plan is array arithmetic: the cost is Python objects, so they have nothing to compile here |
| CPU and card together | open: route each batch by width, with narrow circuits on the processor and wide ones on the card |

## Finding the next cost

```sh
cd gororoba_quantum
/usr/bin/time -v "$PYTHON" -m cProfile -o run.prof live_run.py --groups NAME ...   # sends nothing without --submit
"$PYTHON" -c "import pstats; pstats.Stats('run.prof').sort_stats('cumulative').print_stats(60)"
```

Then ask who calls the constructor that dominates (`print_callers('rz.py')`): repeated construction shows there and
hides in a list of slow functions. Compare the changed code with the original on one calibration and require equal QPY
bytes and equal predictions.
