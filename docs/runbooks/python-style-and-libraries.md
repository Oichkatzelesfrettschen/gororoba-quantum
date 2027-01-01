# Writing fast Python here: style, imports and settings by library

How the Python of this repository gets its speed, the style that follows from it, and what to import, set and record for
each library. Module names without a directory are in `gororoba_quantum/`. Read with it:
[quantum-run-performance.md](quantum-run-performance.md) (cost of each planning function),
[library-flags.md](library-flags.md) (every flag and how it was verified), [vectorized-fits.md](vectorized-fits.md) and
[PYTHON.md](../PYTHON.md) (interpreter and environments). Facts read from the code of 2026-12-28.

## What made the dry run faster

One dry run of a kernel group went from 603 to 204 CPU seconds and from 7:08 to 2:37 minutes, with the same circuits to
the byte ([record](../evidence/live-run-cost/RESULT.md)). That is one pair of runs for all changes together; no part below
adds up to it. "Alone" gives CPU seconds before and after where a part was timed.

| Kind | Change | Where | Alone | Equal output holds while |
|---|---|---|---|---|
| fewer objects | read `instruction.name` and `.params`; ask `.operation` only for control flow and unitary gates | `live_run._ops`, `local_compute.is_dynamic`, `idle_padding`, `packing` | `_ops` 1.4 to 0.5 | the gate is a standard one, or only the name is read |
| fewer calls | one dict from qubit to index for each circuit, in place of `find_bit` | `live_run._ops` | not timed | the dict follows `circuit.qubits` |
| fewer calls | check each distinct operation once | `live_run.fingerprint`, `check_target_matches_properties` | 7.6 to 0.7; 7.5 to 0.8 | the answer depends on name, qubits and typed parameters alone |
| no copy | a circuit without control flow is read as it is | `live_run._gate_time_view` | 8.5 to 0.6 | the caller only reads |
| one pass | move native instructions straight into the fused circuit | `packing.fuse` | 6.6 to 0.9 | no free parameter, variable, stretch, label or control flow; the general path takes the rest |
| cache | one relaxation error for each duration and qubit | `local_compute._memoized_passes` | 0.18 to 0.016 on 20 small circuits | the pass reads only duration, unit and qubits |
| less work | build only the group that is named | `experiments.all_experiment_groups` | not timed | no builder needs another's side effect |
| threads | one thread for each small circuit, many circuits side by side | `local_compute.circuit_slots` | 120 to 46, with the cache above | Aer seeds a circuit by its place in the batch |

The gain comes from doing less, not from more cores. Side-by-side circuits gave 12 threads their gain; with 2 threads a
trial of 40 circuits gave none.

**Tried and dropped:** a pool of fixed size (the file is bound by digest in retained results), single precision (counts
changed), shot branching (failed the noisy check), cuStateVec below 12 qubits (no gain). Numba, JAX, CuPy, tensor cores
and OptiX have no step to work on in the planner, whose cost is Python objects (reasoning, not measured).

## Style

1. **Profile first, and write the prediction down** before the change. Compare CPU time, with old and new in turn.
2. **Do less before doing it in parallel:** drop unread work, then repeated work, then needless objects.
3. **Map independent items with `parallel.ordered_map`.** The item function sits at module level, takes everything from its
   item and returns its result. A script that calls it needs `if __name__ == "__main__":`, since workers start by spawn.
   Its pool has one worker for each item up to the budget and starts anew when that number changes, so a search that asks
   for 1 to 32 items in turn pays the imports at each step. `ghost_residual.pooled_laws` keeps one pool instead.
4. **Leave a loop serial only under 100 ms** at its largest size, and write the time down
   ([rule](../../ci/AGENTS.md)).
5. **Draw all seeds before the map,** in the generator's order.
6. **Spend one thread budget.** Pool workers get one library thread each. A library that threads a batch itself (Aer, BLAS)
   gets the batch and no pool around it. `GOROROBA_WORKERS` caps both.
7. **Cache pure values only.** The key holds every input that changes the value, with its type where `1` and `1.0` differ.
   A cache lives as long as the call or object that owns its inputs. In a worker that lives as long as the run, bound it
   by the measured size of an entry: an Aer noise model takes 3.8 MB, a Kraus stack under 20 kB.
8. **Keep the general path** and fall back to it when a condition of the fast one fails.
9. **Require equal bytes, counts and predictions,** and keep a test that compares both paths.
10. **Leave a file alone whose digest a record holds;** put the new form in a new file.

## Which technique

Take the first yes.

1. No profile names the cost? Profile.
2. Is something built that the run never reads? Build only what is named.
3. Does one call repeat on equal inputs? Cache it or remove the repeats.
4. Does the time go into gate objects, `append`, copies or `find_bit`? Read and move the native form.
5. Does a library thread batches itself? Hand it the batch: small items one thread each, one large item all threads.
6. Are the items independent and over 100 ms together? `parallel.ordered_map`.
7. Is it array arithmetic over replicas? Batch it as arrays ([vectorized fits](vectorized-fits.md)).
8. Otherwise leave it serial.

## Imports

- Standard library, then third party, then ours, at the top of the file.
- Import inside a function when only one environment holds the package (`qxelarator`, `iqm`), when it is optional (`torch`,
  `cupy`, `numba`), or when one campaign of many needs it (`experiments._build`).
- One alias each: `numpy as np`, `numba as nb`, `cupy as cp`, `jax.numpy as jnp`, `perceval as pcvl`, `rustworkx as rx`,
  `sympy as sp`. Never bind `sp` to SciPy; import its functions by name.
- A thread variable works only when it is set before the library loads.

## Libraries

"Record" is what a result file or its text must state so that another machine can repeat it, beside the package version.

### Numbers

| Library | Import | Use it for | Set | Watch | Record |
|---|---|---|---|---|---|
| numpy | `import numpy as np` | arrays, shot tables | BLAS threads by `OPENBLAS_NUM_THREADS` | the thread count moves the last bits of `lstsq` and SVD; `np.float64` in JSON needs `tolist()` or `float()` | dtype; the BLAS and its threads when float bits matter |
| scipy | `from scipy.optimize import minimize` | fits, statistics | the method by name; `gelsy` for stable `lstsq` bits | `linprog(method="simplex")` is leaving | method, tolerance, start |
| python-flint | `from flint import fmpq_mat` | exact matrices, certified balls | `ctx.prec` for each computation; `ctx.threads` 1 beside other jobs | `ctx` is global, with 53 bits by default | precision, ball radius |
| fractions | `from fractions import Fraction` | small exact sums | build from integers | `Fraction(0.1)` holds the float's error | exact strings |
| sympy | `import sympy as sp` | symbols, small exact algebra | `DomainMatrix` for matrices | slow for large matrices: use flint | domain |
| mpmath | `import mpmath` | high-precision reference | `with mpmath.workdps(n):` | `mp.dps = n` changes every later call of the process; two scripts do so | digits |
| numba | optional, inside `try` or `importlib` | array loops that no batch form fits (`tess/orbit_score.py`, `demarrais_structures.py`) | thread count, restored afterwards | `cache=False` compiles again in each process | backend used, threads |
| cupy, torch | inside the function | modular elimination, transit search on the card | device by name | first use pays for the start; hold the card's lock | device, driver, dtype |
| jax | `import jax.numpy as jnp` | `jax_bridge.py` | `precision="highest"` in `einsum` | complex64 by default | x64 on or off, device |
| threadpoolctl | `from threadpoolctl import threadpool_info` | reading the loaded BLAS | `threadpool_limits` around one call | it sees only libraries already loaded | its output |
| astropy | `from astropy.io import fits` | TESS files, coordinates, time | nothing for speed | `iers` may ask the network for a table (not checked here) | file digests |

### Quantum

| Library | Import | Use it for | Set | Watch | Record |
|---|---|---|---|---|---|
| qiskit | `from qiskit import QuantumCircuit` | circuits, compiling | `optimization_level`, `seed_transpiler`, `num_processes=1` for small batches or in a worker | level 1 and above removes gates a structure-preserving case needs; `.operation` builds an object at each read | level, seed, layout, digest of the QPY file |
| qiskit-aer | `from qiskit_aer import AerSimulator` | noisy and exact simulation | threads, circuits side by side and memory through `local_compute` | `run` holds the interpreter lock, so Python threads gain nothing; it can report success without counts when the memory cap is below one state | method, precision, device, seed, threads |
| qiskit-ibm-runtime | `from qiskit_ibm_runtime import QiskitRuntimeService` | IBM reads and jobs | through `live_run.configure_sampler` | twirling hides a coherent CZ phase; it applies to static jobs only | job, calibration, options as sent |
| samplomatic | by name, from its submodules | twirled programs as sent | nothing | the service holds other circuits than `isa.qpy` for a twirled job | the samplex |
| rustworkx | `import rustworkx as rx` | coupling graphs, placement | `RAYON_NUM_THREADS`, 1 in a worker | a target without couplers gives a graph without edges | nothing beyond the version |
| perceval | `import perceval as pcvl` | Quandela circuits and simulation | `compilation_seed`, `max_shots` | seeds come from a retained quantum draw | seed, served mesh digest, mitigations key |
| iqm | inside the function | native compile and transport checks | `optimization_level` | separate environment | calibration set, native circuit |
| qxelarator | inside the function | Tuna-17 emulator | `iterations`, `seed` | Quantum Inspire environment only | iterations, seed |
| exqalibur | inside the function | second decoder for a served mesh | nothing | without it the cross-check prints a skip line and passes | whether the check ran |

PennyLane, mitiq, pymatching and pauli-prop have no import in the code that produces results.

### Standard library

- **`concurrent.futures`:** use `parallel.ordered_map` for Python work, `parallel_threads.ordered_thread_map` for calls that
  release the interpreter lock, and a thread pool of one's own for network reads.
- **`functools.cache`:** for functions of module constants. Tests clear it with `cache_clear()`.
- **`json`:** sorted keys or a fixed order, so that a record keeps its bytes.

## Open

- `experiments.experiment_groups` builds the default suite serially in 0.56 s, over the limit of rule 4.
- The deduplicated checks and the uncopied static circuit have no test of their own against the old path.
- `execution_pubs` fuses the same circuits seven times in a run. This is the largest known repeat.
- The side-by-side setting has no sweep between 2 and 12 threads.

## Kingston circuit archives and IBM imports

[Signed replay settings](../evidence/kingston-matched-epochs/signed.sh)
apply before Python starts. A single process reads each digest-checked
QPY archive once. The two angle arms share one search for the 41 CZ
locations. Copy each source and insert a fresh `CircuitInstruction`
with an `RZGate` at each location in descending order. Earlier indices
stay valid. Keep the zero angle as an explicit virtual Z instruction in the reference.
Loading the clock functions alone leaves the Qiskit stack unloaded.

On a Linux x86-64 CPU with the pinned interpreter, three alternating
pairs of the original 124-template export at base `3be451f9f` and
the revised export give median process CPU times of 4.359 and 2.384 s.
Median elapsed times are 7.594 and 3.689 s. Median peak RSS is 801,504 and
801,944 KiB. Each run uses a fresh process, one worker, the thread
settings above and `--reference-qpy` with a fresh file. Compare both
the complete JSON and QPY with `cmp`. All six exports match.
CPU time includes input verification and serialization. Wall time
depends on machine load. The original profile records 390,528 calls
to `QuantumCircuit.append` from rebuilding the arms.

The signed export checks 3,672 measurements across 138 circuits.
Two passes over 1,073,052 instructions in Python take 191 and 208 ms
of process CPU time. Filtering with `get_instructions` takes 202 ms
in each pass. Converting to a directed acyclic graph with
`circuit_to_dag(copy_operations=False)` and selecting
`named_nodes("measure")` takes 99.5 and 99.4 ms. Each pass includes
sorting the same classical and physical index pairs. Keep the shared
operations read-only. Compare the named register bits to the circuit's
flat bit order separately. A register can reverse its own bits without
changing the flat indices. Route the full check through `ordered_map`.
The one-worker replay avoids moving circuits between processes.
A two-worker replay gives the same JSON and QPY.

The import measurements use CPython 3.14.7 with Qiskit 2.6.2,
Aer 0.18.2, Runtime 0.51.0, IBM Quantum schemas 0.13.20261016,
IBM Cloud SDK core 3.28.3 and IBM platform services 0.77.2.
The environment includes Samplomatic 0.21.0, Qiskit mitigation 0.1.1,
Pydantic 2.14.3, rustworkx 0.18.1, NumPy 2.5.4 and SciPy 1.18.1.
The [library register](../state/hypercomplex-libraries/libraries.md)
separates historical observations from execution pins.

Each row times one import in a separate process with `-B -W error`
and the same thread settings. Start `time.perf_counter()` after loading
`importlib.metadata`, `sys`, `time` and `resource`. Stop after
`__import__(name)`. Read peak process KiB from `resource.getrusage`.
Filesystem caches can be warm. Rows include transitive imports and
cannot be added. Package roots alone can defer their submodules.

| Import | Seconds | Peak KiB | Work that needs it |
|---|---:|---:|---|
| kingston_matched_epochs | 0.0276 | 23116 | Clock checks and plan definitions |
| hypercomplex_libraries | 0.0220 | 23096 | AST inventory and package roles |
| qiskit | 0.2684 | 90192 | Circuit construction and transpilation |
| qiskit.qpy | 0.2169 | 90176 | Archive load and dump |
| qiskit_aer | 0.3154 | 101376 | Local simulation |
| qiskit_ibm_runtime | 0.9697 | 191360 | Service and job records |
| qiskit_ibm_runtime.executor_sampler | 0.8403 | 191872 | Client-side Sampler |
| ibm_quantum_schemas | 0.0001 | 17476 | Package root only, excludes payload validation |
| ibm_quantum_schemas.executor.version_2_0 | 0.2596 | 104548 | Versioned executor payloads |
| ibm_quantum_schemas.sampler.version_0_1 | 0.2663 | 104428 | Versioned Sampler payloads |
| qiskit_ibm_runtime.executor_sampler.prepare | 0.6641 | 191572 | Client-side program construction |
| qiskit_ibm_runtime.options_models | 0.5934 | 191604 | Sampler options and validation |
| ibm_cloud_sdk_core | 0.1041 | 42756 | IBM Cloud SDK core |
| ibm_platform_services | 0.1306 | 55180 | Platform clients |
| pydantic | 0.0173 | 23024 | Model validation |
| samplomatic | 0.2267 | 92824 | Twirling templates |
| qiskit_mitigation | 0.4210 | 131288 | Mitigation methods |
| rustworkx | 0.0020 | 20972 | Layout graph |
| numpy | 0.0356 | 32876 | Count arrays |
| scipy.stats | 0.3769 | 102736 | Binomial tails |
| live_run | 1.1969 | 229976 | Live planner and collection |

The Runtime import loads Aer, Samplomatic, IBM Quantum schemas,
Pydantic and mitigation in the measured environment. Keep those
imports outside the offline clock path. Recheck installed options
with [the offline inventory](../../scripts/ibm_runtime_options_inventory.py)
after changing a pin. The probes construct neither a service nor a job.

## Transit and compiler measurements

The two workloads spend CPU time in different places. The optical model
uses NumPy arrays. The compiler trial measures process startup for
small circuits. Neither workload needs a provider account.

| File | Import and operation | Reuse and boundary |
|---|---|---|
| `tess/transit_profile.py` | NumPy builds the Gauss rule. `operator.index` converts integer orders to a Python integer. `functools.lru_cache` retains eight orders per process. | For node x and weight w, store read-only arrays 1 + sin(πx/2) and w cos(πx/2). The interval and occulted arcs still depend on each separation. Keep the division by two after interval multiplication. |
| Same module, clock and fit | Astropy units, coordinates, time and IERS load inside `barycentric`. Constants load inside `physical`. SciPy supplies `least_squares` inside `fit`. | Profile-only callers avoid both stacks. Clock conversion uses the built-in ephemeris with IERS downloads disabled. A missing dependency surfaces at its first use. |
| `tests/test_microobservatory_transit.py` | `subprocess`, `sys` and `os` start a fresh interpreter on the test search path. NumPy checks exact equality. | The child isolates import state. Switching 32, 64, 32 tests order separation and reuse. Writes to either array must fail. |
| `scripts/hypercomplex_libraries.py` | `ast` finds static imports. `importlib.metadata` associates roots with distributions. `parallel.ordered_map` parses the runtime files. | One scan produces both the mapping and its validation. Installed versions, declared pins and unresolved roots stay separate. Dynamic imports need separate inspection. |
| `tests/scripts/test_hypercomplex_libraries.py` | The registry module and pytest's monkeypatch supply two successive source snapshots. | Regeneration reads once. A later check must reject an added dependency. |
| Compiler trial below | Qiskit builds and transpiles. Aer loads after the timer and checks a CPU statevector. | The settings file controls compiler dispatch. Aer and native libraries have separate thread limits. |

### Optical replay

Measurements use CPython 3.14.10 on Linux under WSL with the
[replay inputs and pins](../evidence/microobservatory/TIMING.md#inputs-and-replay),
NumPy 2.5.4, a 150% CPU quota, 1600 MiB memory cap, two workers and one OpenBLAS
and OpenMP thread each. Alternate the original tree at `3be451f9f` and
the changed tree, reversing their order on the second pair. Times are
medians in seconds. Process CPU excludes child processes in the first
two rows. The shell measures the replay including its children.

| Work | Pairs | Original | Changed |
|---|---:|---:|---:|
| 100 warm profile calls, CPU | 7 | 0.071 | 0.039 |
| Fresh import, CPU | 7 | 0.99 | 0.21 |
| Full replay, user plus system CPU | 3 | 6.8 | 6.4 |
| Full replay, wall | 3 | 5.2 | 4.9 |

Use `time.process_time()` around the import in a fresh interpreter,
then separately around 100 calls after a warm-up. The call is
`profile(np.linspace(-3.5, 3.5, 210), .15, 6.05, .12, 2.150008197, 120, (.4, .2))`
with the grid built once. Profiling the original shows 100 calls to
`leggauss` for one order. Orders 4, 16, 32, 64 and 128 give identical
arrays across trees. The import loads 182 modules versus 1,049 originally.
Run the linked timing command under shell `time`. The wall pairs in
original/changed order are 5.402/5.572, 5.151/4.947 and 5.162/4.206.
One pair reverses the gain. The repeated full fits reproduce
`timing.json` byte for byte. The separate dark replay reproduces
`darks.json`. Exact equality applies to the tested environment.

For the 366-distribution register the initial single trial takes
8.326 then 3.623 user CPU seconds. Three additional pairs on a fixed
tracked snapshot give median 5.9 then 3.4 seconds. Start each trial
with the original register and switch only the generator. Check each
output against the corresponding retained JSON. The scan-count
regression test measures the mechanism directly.

The samples below give seconds in pair order, rounded for display.
The replay CPU entries sum shell user and system times. The register
entries give user CPU alone.

```json
{
  "profile": [[0.08103,0.03862],[0.07980,0.03855],[0.07108,0.03874],[0.06882,0.03920],[0.07756,0.04257],[0.06981,0.03937],[0.07074,0.03938]],
  "import": [[1.03844,0.20753],[0.91325,0.24031],[0.99407,0.31206],[1.85589,0.47805],[1.27806,0.14271],[0.70236,0.15967],[0.66384,0.14888]],
  "replay_cpu": [[7.120,7.148],[6.801,6.370],[6.766,5.457]],
  "register": [[6.252,3.288],[5.857,3.369],[5.685,3.468]]
}
```

Run both commands on the same tracked tree with the existing register in place.

```sh
out=docs/state/hypercomplex-libraries
"$PYTHON" scripts/hypercomplex_libraries.py --out "$out"
"$PYTHON" scripts/hypercomplex_libraries.py --out "$out" --check
```

### Small Qiskit batches

Use the [worker file](../../packaging/qiskit-worker.conf) inside a
subshell for small compiles when another layer already supplies the
workers. `QISKIT_SETTINGS` selects a file in place of the user's usual
settings. An explicit process count supersedes the configured count.
The separate parallel switch still controls dispatch. Set the variables
before import. A spawned process imports the entry module again, so
the main guard keeps setup and timing in the parent. An unguarded trial
repeats setup in children and contributes no timing here.

The CPU trial uses Qiskit 2.6.2 and Aer 0.18.2 in a separate binary-wheel
directory with NumPy 2.5.4, SciPy 1.18.1 and rustworkx 0.18.1. Install
with `uv pip install --target sdk --only-binary :all:` followed by those
exact distribution pins (`qiskit-aer` supplies `qiskit_aer`). Prepend
that directory to PYTHONPATH only in the test shell. A missing wheel
stops installation. Keep CPU and GPU Aer wheels in separate environments.

An initial in-basis X and CX trial measures dispatch overhead and
simulates the input. The stronger check below requires each SWAP to
lower to three CX gates. Aer evaluates the first compiled result and
all 20 must equal the expected circuit. Five pairs give median wall
times of 1.5 seconds with dispatch enabled and 0.014 seconds with it
disabled. The pool/single samples in seconds are 1.430/0.01414,
1.525/0.01450, 1.396/0.01217, 1.618/0.01224 and 1.664/0.01361.

Both requests specify two processes. The timer includes process startup
inside transpilation and excludes the parent imports and simulation.
This measures small-batch overhead under basis translation. Routing,
SABRE thread behavior and larger batches need separate trials.

Save as `probe.py` in a disposable checkout and run the shell block there
with Python assertions enabled.

```python
import multiprocessing as mp
import sys
from time import perf_counter


def main():
    mp.get_start_method()
    from qiskit import QuantumCircuit, transpile
    from qiskit.utils.parallel import default_num_processes, should_run_in_parallel

    expected = (2, True) if sys.argv[1] == "pool" else (1, False)
    assert (default_num_processes(), should_run_in_parallel(2)) == expected
    qc = QuantumCircuit(2)
    qc.x(0)
    qc.swap(0, 1)
    qc.cx(1, 0)
    expected_circuit = QuantumCircuit(2)
    expected_circuit.x(0)
    expected_circuit.cx(0, 1)
    expected_circuit.cx(1, 0)
    expected_circuit.cx(0, 1)
    expected_circuit.cx(1, 0)
    start = perf_counter()
    out = transpile([qc] * 20, basis_gates=["x", "cx"], optimization_level=0, num_processes=2)
    elapsed = perf_counter() - start
    assert len(out) == 20 and all(c == expected_circuit for c in out)
    from qiskit_aer import AerSimulator

    backend = AerSimulator(method="statevector", device="CPU", max_parallel_threads=1)
    compiled = out[0]
    compiled.save_statevector()
    assert backend.run(compiled, shots=1).result().get_statevector().data.tolist() == [0, 0, 0, 1]
    print(sys.argv[1], elapsed)


if __name__ == "__main__":
    main()
```

```sh
set -eu
export PYTHON=${PYTHON:-python3} GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1
export QISKIT_SETTINGS="$PWD/packaging/qiskit-worker.conf"
unset QISKIT_IGNORE_USER_SETTINGS QISKIT_NUM_PROCS QISKIT_PARALLEL
for kind in pool single single pool pool single single pool pool single; do
    if [ "$kind" = pool ]; then
        QISKIT_NUM_PROCS=2 QISKIT_PARALLEL=TRUE "$PYTHON" -B -W error probe.py pool
    else
        "$PYTHON" -B -W error probe.py single
    fi
done
```

## Template scans, count files and moving-source maps

Three evidence programs share this advice: the quasar scan
([spectra layers](../evidence/spectra-layers/README.md)), the X-ray count reader
([record types](../evidence/spectra-record-types/README.md)) and the source-free maps of
[po175_map_null.py](../evidence/tess-tglc-star-model/po175_map_null.py). Each change keeps every output byte.

| Work | Before | After | Same bytes on | Change |
|---|---:|---:|---|---|
| `spectra/redshift.py` `scan`, 33 templates, CPU s a file | 0.243 | 0.126 | 792 scans of 24 files | each distinct input is transformed once: 18 forward transforms, not 42 |
| one map of 1,681 track offsets, ms | 27.1 | 7.7 | a synthetic cube, by test | one `take` of `complex64` for two three-array gathers |
| source-free maps of one filtered strip | | 5,436 maps in 55 s | | control maps are shared between centers |

The first two rows are medians of five alternating runs with one BLAS thread, on a shared 12-thread host under load
(Python 3.14.7, NumPy 2.5.4, SciPy 1.18.1).

### FFT correlation

- `scipy.signal.correlate(a, b, method="fft")` transforms both inputs on every call. Where inputs repeat, write the three
  steps out and keep the transforms:

  ```python
  count = len(a) + len(b) - 1
  length = next_fast_len(count, real=True)
  full = irfft(rfft(a, length) * rfft(b[::-1], length), length)[:count]
  ```

  This gives the bits of `correlate(a, b, mode="full", method="fft")` for real 1-D input of two values or more.
- Keep the transforms in local variables of one scan; the length follows the template, so another template needs new ones.
- Transform rows one at a time where bytes count. `rfft` of eight stacked rows differs in the last bits from eight
  single transforms at 56 of the 182 real fast lengths from 256 to 30,000 (4e-16 of the largest value at one of them): 7,680 and 6,400 differ, 12,960 does
  not. Stacking is about a fifth faster than single rows in the scan above, so take it for new records that no older bytes bind.
- `workers=2` changed no bit at 60 lengths. The default is one worker.
- `numpy.fft` and `scipy.fft` are two libraries: single real transforms agree in every bit at 75 of those 182 lengths. Name the one a
  record used.

### Gathers from image cubes

- Store two `float32` values that are always read together as the last axis, and view them as one `complex64`
  (`a.view(np.complex64)`). One `take` then moves both. The view needs a C-contiguous array.
- Build the flat index once per axis and add: `(t * ny + y) * nx + x`. Rounded pixels repeat between offsets, so round once for each
  axis and not once for each pair.
- Open a strip with `np.load(path, mmap_mode="r")`, slice the box, then copy it. A worker reads its crop and not the cube.
- Pass a path to a pool worker and open it behind `functools.lru_cache`. The array is then mapped once per process and never pickled.
- Set `min_items=2` on `ordered_map` when an item takes seconds; the default threshold runs a short list serially.

### Files and servers

- `astropy.io.fits.open(path, memmap=False)`, then `np.array(hdu.data)`: the values outlive the file handle, and gzipped
  `.FTZ` files open the same way. FITS columns are big-endian; `np.asarray(column, dtype=float)` makes them native.
- Refuse an OGIP count file on a missing `BACKSCAL`, an `AREASCAL` other than one or energies outside keV. Each of them moves a
  flux without an error message.
- Download to a `.part` name, rename at the end and skip files that exist. A stopped fetch then resumes by running it again. The SDSS
  servers left many connections unanswered on 2026-12-29, whatever the query, and a retry of the same query succeeded.
- Retry on `URLError` and `TimeoutError`, and raise at once on `HTTPError`, which is an answer and a subclass of `URLError`.

### Errors against scatter

Compare a scatter with the root mean square of the stated errors. The median error is smaller when the errors spread to the high side, as errors of faint lines do; it
read 0.88 of the scatter where the root mean square read 1.02 ([measurement](../evidence/spectra-record-types/README.md#why-the-line-energy-ratio-is-below-one)).

## Sequential Kingston client

Use CPython 3.14.7, Qiskit 2.6.2 and IBM Runtime 0.51.0. From the root,
run `. ./packaging/kingston-client.conf` before starting Python. It sets
`GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096`,
`GOROROBA_WORKERS=1`, `QISKIT_NUM_PROCS=1`, `QISKIT_PARALLEL=FALSE`
and one thread each for Rayon, OpenBLAS and OpenMP before startup.
Keep provider objects in the controlling process. The independent
circuit maps use `parallel.ordered_map`. A live series waits for
settlement between jobs.

| Module | Import and execution boundary |
|---|---|
| `kingston_series.py` | Standard library hashing and file locks bind the dry records. QPY loads the 142 unique templates once. The transpiler checks each template at level zero with identity layout, routing disabled and one process. The calibration probe collapses duplicate static operations by name, physical operands and typed parameters. One read-only mapping binds this probe to the bank. Only copies of the original templates enter Sampler preparation. |
| `ibm_account.py`, `live_run.py`, `qpu_planning.py` | The default Runtime service supplies the live target, instance and usage. Check a single refreshed set of target and property values. Runtime's executor sampler prepares scalar items. Compare ordered circuit data and registers directly and check the postprocessor options against the result. |
| `kingston_windows.py` | The clock and budget functions use the standard library. SciPy 1.18.1 evaluates the vector of asymmetric binomial tails. NumPy 2.5.4 reads the six low bits of each classified shot and selects the partner before calculating the quadratures. |
| `test_kingston_series.py`, `test_approved_run.py` | Import BitArray only in classified fixtures. Use synthetic service and shell fixtures for interrupted sends and account contention. |

An exploratory Linux x86-64 single-worker profile charges 19.104 s to
284 graph comparisons for one compile and one prepared block. Keep
graph comparison for compilation. Check item order directly after
preparation. The full eight-window read-only command in the
[acquisition protocol](../evidence/kingston-matched-epochs/README.md#four-depth-sequential-acquisition)
takes 150.69 s before the changes and 48.10 s after them on the same
calibration. Peak RSS rises from 990,588 to 1,276,744 KiB. The target
fingerprints match. These single observations include service latency. A repeat of the
ordered comparison during concurrent disk scans takes 145.06 s with
the same target fingerprint. The single pair cannot establish a speedup.

### Static support and fresh IBM checks

The calibration probe scans 1,073,256 instructions on 142 templates
with 156 wires each. Its 5,088 distinct operations depend only on the
verified QPY bank. Each target read repeats the exclusion, calibration
and assignment checks. Each SDK preparation keeps the complete circuit
order and validates all scalar items. Strict instruction order between
the original circuit and its recompilation fails on all 142 of these
templates because independent gates can change order. Keep graph
equality there.

The pre-send process reads distribution metadata through
`importlib.metadata`. It checks the interpreter, the seven planning
packages, IBM Cloud SDK core and platform services, IBM Quantum schemas,
Samplomatic, Qiskit mitigation, Pydantic, Requests and urllib3. It streams the QPY file through
`hashlib.file_digest`. A planned or partially submitted series requires
matching versions and remaining calibration time. Completed receipts
retain their acquisition clocks. The wrapper treats Python warnings as
errors on this route.

The offline comparison uses separate Linux x86-64 processes on one
Zen 4 workstation, one worker, the versions above and the same private
four-depth bank. Load QPY, construct Runtime's FakeKingston, compile
142 templates, check target properties and extract calibration values
nine times, and prepare eight blocks with the client-side Sampler.
The control rebuilds support on every check. The candidate builds it
during load. The order is AB, AB, BA with A the control. Elapsed time
runs from the client import through preparation. Peak RSS comes from
`getrusage`. All 54 calibration fingerprints agree across 782 values.
Each compile gives the same sum of durations. The local backend runs
no circuits.

| Pair | Control seconds | Candidate seconds | Control peak KiB | Candidate peak KiB |
|---|---:|---:|---:|---:|
| 1 | 34.453 | 22.864 | 1,009,136 | 1,090,340 |
| 2 | 42.835 | 22.872 | 1,009,156 | 1,087,240 |
| 3 | 33.285 | 36.543 | 1,009,140 | 1,089,024 |

The median falls by 33.6%. Pair three reverses the timing and all
three candidates use more memory. Run order and load can confound
the difference. The comparison omits service calls,
queuing, actual execution, and receipt handling. It measures the
probe change alone, before the later admission checks.

The follow-up uses the same workload with equal numbers of AB and
BA pairs. A uses the series module from a5e9db48f. B uses 2aafd9c5c
and releases the QPY bytes after compilation. Both use the same
supporting modules, thread limits and FakeKingston snapshot.

| Order | Control seconds | Candidate seconds | Control peak KiB | Candidate peak KiB |
|---|---:|---:|---:|---:|
| AB | 37.309 | 22.926 | 1,009,488 | 1,077,600 |
| BA | 35.549 | 22.826 | 1,009,516 | 1,229,360 |
| BA | 34.954 | 22.850 | 1,009,404 | 1,077,548 |
| AB | 33.895 | 20.708 | 1,009,428 | 1,077,536 |

All 72 fingerprints match the earlier comparison. Each process
reports the same sum of compiled durations. The median falls from
35.251 to 22.838 seconds (35.2%). Median peak RSS rises by
68,116 KiB (6.7%). Pair two reaches 1,229,360 KiB. Releasing the
buffer leaves a memory penalty. These pairs measure preparation
under shared load. They establish neither a cause for the peak
nor a change in provider latency.
