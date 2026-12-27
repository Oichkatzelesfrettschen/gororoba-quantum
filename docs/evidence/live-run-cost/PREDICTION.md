# Cost of a live_run dry run: prediction before the change

## Observation

One dry run of `kernel_phase_correction` (78 circuits, 3 replicas) under cProfile: 889 million calls, 768 s of user
time, 12 min 17 s of wall time at a load average above 30 on 12 threads. Profiling inflates Python calls more than
native calls, so the shares below are upper bounds for Python. Cumulative times: Aer's native `execute` 83 s;
`execution_pubs` 171 s over 7 calls with one plan; `_assemble_delay_noise` 119 s over 2 calls; `_ops` 67 s over
2,199 calls. RZGate was constructed 13.6 million times.

## Hypotheses

1. `CircuitInstruction.operation` builds a Python gate object at each access for a gate that Qiskit stores natively.
   `name`, `params` and `is_control_flow()` read the same facts without it.
2. `QuantumCircuit.append` repeats broadcasting and parameter validation for instructions that are already valid.
3. The relaxation pass builds one thermal error per delay, although few distinct (T1, T2, duration) triples occur.

## Prediction

- Walks that read `name` in place of `operation` take at most half of the CPU time of the present walks.
- `packing.fuse` with direct appends takes at most half of the CPU time of the present function.
- One error per distinct triple cuts `_assemble_delay_noise` to at most half of its CPU time.
- Together they cut the user time of an unprofiled dry run by at least 40 percent.

## What counts against it

- Any difference in the QPY bytes of a fused circuit, in a walk's result, or in the counts of a simulation at one
  seed, on the retained input. A change with such a difference is withdrawn, whatever its speed.
- A saving below the stated fraction, measured as process CPU time, old and new code alternating in one process.
