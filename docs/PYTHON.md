# Python in this repository: multi-environment audit and governance

## Defaults

The [TESS trajectory replay](evidence/tess-tglc-star-model/survey-response/trajectory-support/RESULT.md)
uses the [process and import settings](#trajectory-replay-and-offline-circuit-construction) below.

The [survey transfer replay](evidence/tess-tglc-star-model/survey-transfer/RESULT.md) checks position transfer, disk depth and block choices. Its [import register](evidence/tess-tglc-star-model/survey-transfer/imports.tsv) separates the CPU simulator from the image workers.

The [sky calibration profile and per-file import register](evidence/tess-tglc-star-model/sky-anchors/PERFORMANCE.md) bind the [Gaia, orbit and later-visit checks](evidence/tess-tglc-star-model/sky-anchors/RESULT.md) to the pinned interpreter.

Start every task from its row. Retained records and approved case bytes stay on their pinned interpreters; `gq-max` is exploratory, unpinned, and enters no retained record.

| Task class | Interpreter | What it holds | Rule |
| --- | --- | --- | --- |
| Exploratory hypercomplex and quantum work: probes, scans, cross-checks | `~/venvs/gq-max` on the compute workstation (CPython 3.14) | the repository pins of qiskit, Aer, runtime, samplomatic and perceval-quandela; python-flint, sympy, numpy, scipy, galois; the algebra libraries of [hypercomplex-libraries.md](notes/hypercomplex-libraries.md) that it lists as present; qiskit-addon-utils, -cutting, -sqd, -mpf, -obp and -aqc-tensor, mthree, stim, pymatching, mitiq, qiskit-experiments; iqm-client; the lock is [gq-max.lock.txt](notes/gq-max.lock.txt) | Start here for a new idea. Rerun the result on a pinned interpreter before it enters a record. A package result enters evidence only through a declared map onto `cd_core` ([AGENTS.md](../AGENTS.md#grounding-and-algebra)). |
| Retained records, case bytes, gates, replay | the pinned CI interpreters `ci-py3.14.7` and `replay-py3.14.7` under `${XDG_CACHE_HOME:-~/.cache}/gororoba-quantum/`, or `$PYTHON` where it matches them | the pins of the manifests below | `sh ci/pr_checks.sh` and `ci/run_gates.py` pick them ([ci/AGENTS.md](../ci/AGENTS.md)). A retained byte never comes from `gq-max`. |
| IBM submission and collection | `$PYTHON` on the pinned stack: submission through `scripts/approved_run.sh`, collection through `live_run.py --collect RUN_DIR` (from `gororoba_quantum/`, same account value) | qiskit, runtime and Aer at the `requirements.txt` pins | The approval rules of [AGENTS.md](../AGENTS.md#qpu-time-and-calibration) apply. Runtime 0.51.0 requires pydantic 2.13 or newer, so an IQM client that pins pydantic below 2.13 never shares this interpreter. |
| IQM case bytes | the runner image: `sh ci/runner_image.sh sh -c '"$PYTHON" scripts/CASE.py check DIR'` (CPython 3.14.7 on Ubuntu 26.04, glibc 2.43) | the `requirements.txt` pins, with no IQM client | New case bytes build here. A retained case replays in the environment that built it, and its `check` command decides which: on 2026-12-30 `a5-complex-kernel-garnet`, its replicate and `a5-complex-kernel-garnet-star` rebuild in this image and differ under glibc 2.44, `signed-kernel-probe` and `kernel-cancellation-probe` rebuild on the glibc 2.44 hosts and differ in this image. The `check` of `grover-line-ccz` and `grover-depth-sedenion-walsh` passes in the image and on both hosts: `scripts/iqm_case_rebuild.py` reads the phase of a gate modulo a full turn, and takes the retained transpile of the generic arm if its CZ sequence, measurement, pulsed qubits and outcome distribution (to 2e-9) are those of the rebuilt one, with at most one `prx` more or less on a qubit; the fused and padded arms, the digests and the prediction then have to follow from it. The numbers in `prediction.json` of `kernel-cancellation-probe` agree to 2e-9, and `cases.json` binds the retained file. |
| IQM reads and submission | `iqm-python` of the iqm-resonance-stack package on the build host | iqm-client 36 on qiskit 2.1.2 | [iqm/README.md](notes/iqm/README.md) holds the procedure. A submission through iqm-client needs a transport hash to bind the approved bytes by digest. |
| Quandela (Perceval, Belenos) | `$PYTHON`; `QD_PYTHON` only for the MCP server | perceval-quandela and exqalibur at the pins | [quandela/README.md](notes/quandela/README.md). |
| Quantum Inspire | `QI_PYTHON`, the replay venv: a CPython 3.13 venv from [requirements-qi.txt](notes/quantum_inspire/requirements-qi.txt) (`~/venvs/qi-z127` on the compute workstation) | quantuminspire 4.1.0, qiskit-quantuminspire 0.18.5, qiskit 2.3.1 (the lock's lines 47 to 49) | The SDK declares Python below 3.14 ([setup.md](notes/quantum_inspire/setup.md#environment)); no 3.14 interpreter runs it. The build host's Arch package stack (`qi-stack-python`, also CPython 3.13) is a second stack with quantuminspire 4.2.0, qiskit-quantuminspire 0.18.6 and qiskit 2.3.0 ([quantum-inspire-family.md](notes/qiskit-packages/quantum-inspire-family.md)); neither stack stands in for the other. |
| Computer algebra | Singular, msolve, Macaulay2 and Sage on the build host; python-flint in `$PYTHON` or `gq-max` | [computer-algebra.md](runbooks/computer-algebra.md) | Exact replays run in global orderings. Bertini 1.7 (serial and an OpenMPI 5 build) and Julia 1.13 with HomotopyContinuation 2.24.1 run on the compute workstation from its user prefix, which the infrastructure chart records. |
| Hosted CI | a pinned venv that each runner restores or builds (CPython 3.14.7, [.github/actions/pins-venv/action.yml](../.github/actions/pins-venv/action.yml)) on the Ubuntu runners, x64 and arm64, of every workflow that calls it | the locked manifests below | Hosted checks admit a merge; no local interpreter substitutes. The container of [ci/AGENTS.md](../ci/AGENTS.md#on-demand-gates) serves the replays of records that the runner-image ledger binds and the build of IQM case bytes, and no workflow runs either. |

A task class missing from the table runs on `$PYTHON`. Every interpreter starts with `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096`.

This document is the central governance and routing authority for Python libraries,
environments, dependency manifests and interpreters across the repository.
Versions live in the locked manifests and machine-audited inventories, never in
prose:
- [requirements.txt](../requirements.txt) (tested core runtime);
- [ci/requirements-ci.txt](../ci/requirements-ci.txt) (gate tools and testing), the lock of [ci/requirements-ci.in](../ci/requirements-ci.in), which states a minimum version, or an exact one with its reason;
- [ci/requirements-browser.txt](../ci/requirements-browser.txt) (browser validation of the measured explorer);
- [ci/requirements-replay.txt](../ci/requirements-replay.txt) (historical Qiskit 2.5.2 replays);
- [packaging/qiskit-aer-cuda/build-requirements.txt](../packaging/qiskit-aer-cuda/build-requirements.txt) (qiskit-aer CUDA wheel packaging);
- the build host's Arch packages in [python-stack.md](notes/build_host/python-stack.md), and the Qiskit-adjacent packages and `/opt` stacks beyond the core in [qiskit-packages/README.md](notes/qiskit-packages/README.md);
- the host AWS Python packages and command-line programs in [python-packages.md](notes/aws/python-packages.md), and the account's scope (a tooling cloud without Braket) in [aws/README.md](notes/aws/README.md);
- the isolated provider environments: [Quantum Inspire](notes/quantum_inspire/README.md), [Open Quantum](notes/open_quantum/README.md), [Quandela](notes/quandela/README.md) ([quandela/python-stack.md](notes/quandela/python-stack.md)), [IQM](notes/iqm/README.md) ([iqm/python-stack-versions.json](notes/iqm/python-stack-versions.json)), and [Kaggle](notes/kaggle/README.md) ([kaggle_kernel/AGENTS.md](../kaggle_kernel/AGENTS.md)).

The central [library register](state/hypercomplex-libraries/libraries.md) lists every
distribution across all source surfaces with its role, and its sibling
[libraries.json](state/hypercomplex-libraries/libraries.json) retains the roles,
pins and import-root mapping behind it; gate
core-630 (`scripts/hypercomplex_libraries.py --out docs/state/hypercomplex-libraries --check`)
computes the files that import each distribution from an AST scan of `gororoba_quantum/`,
`scripts/`, `ci/` and `kaggle_kernel/` at check time and fails an import root that the
mapping does not cover, so a new distribution enters the register in the same change.

Regeneration validates the same syntax trees it uses to build the mapping.
A separate `--check` scans the live tracked sources again. Keep the tree
stable during generation and check again after edits. The
[transit and compiler measurements](runbooks/python-style-and-libraries.md#transit-and-compiler-measurements)
map imports to individual operations and show when to select the
[worker configuration](../packaging/qiskit-worker.conf).

The manifest scan uses tracked `*requirements*.txt` files outside hidden
directories. Two records stay outside that denominator.

- [gq-max.lock.txt](notes/gq-max.lock.txt) freezes an exploratory environment.
  It records what was installed. The gates install their own requirements.
- [constraints-iqm-qccsw-4.7.0.txt](notes/iqm/constraints-iqm-qccsw-4.7.0.txt)
  limits versions when resolving the [IQM environment](notes/iqm/README.md).
  A constraints entry alone does not request installation. The resolved
  requirements supply the install set.

## Multi-environment architecture

The repository segregates Python execution across six distinct runtime environments
to prevent dependency conflicts, preserve bit-for-bit historical replay, and respect
platform boundaries:

1. **Build Host (Arch Linux / CachyOS System Environment, `$PYTHON`)**
   - Python 3.14 (system interpreter).
   - Package management: Arch system packages (`pacman`, `paru` for AUR recipes) and the workspace's own
     recipes in gororoba-infrastructure `packaging/`, all linking the system OpenBLAS (`blas-openblas`) as
     BLAS and LAPACK. `/etc/makepkg.conf` builds with `-march=native -O3`, LTO and Rust `target-cpu=native`.
   - Hardware acceleration: NVIDIA RTX 4070 Ti (SM 89), CUDA 13.5.1, cuQuantum 26.09.0.8
     (libcustatevec.so.1 and libcutensornet.so.2), and cutensor 2.9.0.5.
   - Locally compiled packages: `python-qiskit` (2.6.2), `python-qiskit-aer-cuda` (0.18.4-1 with cuStateVec support and unique provider names),
     `python-samplomatic` (0.21.0), and `python-qiskit-ibm-runtime` (0.52.1); the library wiring
     is in [python-stack.md](notes/build_host/python-stack.md).
   - Computer algebra: System `sagemath` (10.10) for exact algebraic geometry and
     rotation-composite audits.
   - Local hypercomplex verification stack: 17 packages extracted and validated against
     `gororoba_quantum/cd_core.py` by `scripts/algebra_package_tables.py`.
   - AWS clients, console scripts, and local stand-ins on this interpreter are catalogued
     in [python-packages.md](notes/aws/python-packages.md). The account's scope is in
     [aws/README.md](notes/aws/README.md). A package enters the library
     register when a scanned tree imports it.

2. **Hosted CI / Pull-Request Verification (`ci/`)**
   - A per-runner pinned venv (CPython 3.14.7, built by `.github/actions/pins-venv/action.yml` through `ci/install_pins.sh`) on the Ubuntu runners, x64 and arm64; the image-bound replays of `ci/AGENTS.md` run in a container and belong to no workflow.
   - Strictly locked dependencies from `requirements.txt` and `ci/requirements-ci.txt`.
   - Tool pinning: `ci/pinned_tool.py` runs `ruff` and `mypy` at the versions [ci/requirements-ci.txt](../ci/requirements-ci.txt) locks: as modules of `$PYTHON` where it holds them, as in every hosted job, else through uv on a local run.
   - Browser checks: `ci/requirements-browser.txt` installs `playwright==1.64.0` for
     headless validation of rendered explorer artifacts.

3. **Historical / Replay Runtime (`REPLAY_PYTHON`)**
   - Interpreter satisfying `ci/requirements-replay.txt`: Qiskit 2.5.2, pydantic 2.13.5,
     ibm-quantum-schemas 0.12.20260921, and samplomatic 0.21.0.
   - Gates marked `"runtime": "qiskit-2.5"` execute under this runtime to verify
     bit-for-bit equivalence of retained historical evidence, circuit routing, and receipts.

4. **Isolated Provider Virtual Environments**
   - **Quantum Inspire (`QI_PYTHON`, Python 3.13)**: Located in `~/.local/share/quantuminspire/venv`
     or `QI_ENV`; the `quantum-inspire` MCP server runs on it. Isolates `quantuminspire`, `qxelarator`, `libqasm`, `opensquirrel`, and
     `qiskit-quantuminspire` from main Qiskit versions.
   - **Open Quantum (`OQ_PYTHON`, `OQ_ENV`)**: Located in `~/.local/share/openquantum/venv`. Runs
     `openquantum-sdk`, `openquantum-sdk-qiskit`, and `openquantum-mcp`.
   - **Quandela**: Perceval, exqalibur and the Quandela MCP server (`scripts/qd_mcp_server.py`) all run on
     `$PYTHON`; `QD_PYTHON` overrides the server's interpreter and the build host leaves it unset.
   - **IQM Resonance (`iqm-python`)**: Independent Python 3.13 environment under
     `/opt/iqm-resonance-stack` running IQM OS 4.7 (`iqm-client`, `qiskit 2.1.2`, `cirq-core`,
     `qrisp`, `iqm-pulla`, `iqm-pulse`).
   - **Other Providers**: Pinned venvs under `~/.local/share/<provider>/venv` for IonQ,
     BlueQubit, Quafu, and Origin Quantum.

5. **Kaggle Kernel Multi-Substrate Execution (`kaggle_kernel/`, `scripts/kaggle_run.py`)**
   - **CPU Kernels**: Kaggle Python 3.13 container, image numpy/scipy/sympy/torch,
     pip `--no-deps` hypercomplex stack from pinned archives (`hypercomplex.json`),
     and optional `quantum-tools` group (`PIN_GROUPS`).
   - **GPU Kernels (Tesla T4)**: `qiskit-aer-gpu-cu11` 0.17.2, `cuquantum-cu11` 24.8.0,
     `cutensor-cu11` 2.2.0, or custom CUDA 13 Aer wheel (`qiskit-aer-gpu-cu13`).
   - **TPU Kernels (`TpuV5E8`, `TpuV6E8`)**: JAX differentiable array sweeps only;
     Aer has no TPU backend.

6. **Native Packaging and Wheel Building (`packaging/`)**
   - Locked build-system dependencies in `packaging/qiskit-aer-cuda/build-requirements.txt`
     (`build==1.6.0`, `scikit-build==0.19.1`, `pybind11==3.1.0`, `setuptools==84.0.0`, `wheel==0.48.0`).


## Locally installed vs. otherwise used libraries

The repository audit recognizes four operational statuses across all Python distributions:

1. **Locally Installed and Directly Imported on Build Host**
   - *Core runtime*: `numpy`, `scipy`, `sympy`, `python-flint`, `rustworkx`, `qiskit`,
     `qiskit-aer`, `qiskit-ibm-runtime`, `pydantic`, `qiskit-mitigation`, `samplomatic`,
     `ibm-quantum-schemas`, `astropy` (FITS and WCS of the vendored TGLC star model).
   - *Imported by one function each*: `pint-pulsar` 1.1.8 (`gororoba_quantum/spectra/timing.py`, `load` and `from_pint`);
     no pinned listing holds it, and the tests of that module run without it.
   - *CI and verification*: `mypy`, `ruff`, `matplotlib`, `pytest`, `pytest-xdist`,
     `threadpoolctl`, `perceval-quandela`, `exqalibur`, `cvxpy`, `clarabel`, `mcp`,
     `playwright`.
   - *Local computer algebra*: `sagemath`.
   - *In-tree specifications*: `gororoba_quantum/cd_core.py` (canonical Cayley-Dickson multiplication),
     `gororoba_quantum/parallel.py` (order-preserving spawn process pool).

2. **Locally Installed for Hardware Acceleration, Probes and Negative Controls**
   - *Host CUDA/BLAS support*: `cuquantum` (libcustatevec, libcutensornet), `cutensor`,
     `cuda`, OpenBLAS (`blas-openblas`) as the BLAS and LAPACK provider.
   - *Algebra reference packages*: Installed as Arch packages and bound by SHA256 digests in
     `docs/evidence/algebra_packages/tables.json` to verify `cd_core`:
     `hypercomplex`, `hypercomplex-engine`, `hypercomplex-algebra`, `cayley-calculator`,
     `cayley-dickson`, `octonion`, `splitoct` (split-signature negative control), `mathdunders`,
     `numpy-quaternion`, `quaternionic`, `pyquaternion`, `clifford`, `kingdon`, `galgebra`,
     `pyoctonion`, `octonion-sedenion`, `hyprat`.
   - *Exact arithmetic backends*: `python-flint` (modular rank, rational null spaces) and
     `pyadic` (finite-field and p-adic valuations), which define no Cayley-Dickson table.

3. **Otherwise Used in Isolated Virtual Environments or Containers**
   - Distributions that would create conflicting requirements if installed into the main host
     environment:
     - Quantum Inspire: `quantuminspire`, `qxelarator`, `libqasm`, `opensquirrel`, `qiskit-quantuminspire`
       (requires isolated Python 3.13 venv).
     - IQM Resonance: `iqm-client 36.0.0`, `qiskit 2.1.2`, `cirq-core 1.7.0`, `qrisp 0.9.10`
       (pinned in `/opt/iqm-resonance-stack`).
     - Open Quantum: `openquantum-sdk`, `openquantum-sdk-qiskit`, `openquantum-mcp`.
     - Kaggle GPU simulation: `qiskit-aer-gpu-cu11`, `cuquantum-cu11`, `cutensor-cu11`
       (containerized T4 runtime).

4. **Documented Ecosystem Candidates and Evaluated Alternatives**
   - Distributions evaluated during architectural surveys and cataloged in
     [docs/notes/packages/candidates.md](notes/packages/candidates.md) and
     [docs/notes/qiskit-ecosystem.md](notes/qiskit-ecosystem.md).
   - Each carries a recorded status:
     - *Declined or not required*: `qiskit-addon-mpf` (declined multiproduct workflow; CVXPY presence does
       not establish admission), `qiskit-dynamics` (archived upstream), `benchpress` (unqualified oracle),
       `mapomatic` (unqualified against live Target), `pennylane`, `qutip`.
     - *Machine register tracking*: Every evaluated distribution is tracked with its
       retained roles, host presence, and citation records in
       [docs/state/hypercomplex-libraries/libraries.md](state/hypercomplex-libraries/libraries.md).


## Interpreters

| Interpreter | Runs | Authority |
| --- | --- | --- |
| `$PYTHON`, exported | default-stack scripts, gates and dry runs; a provider-dependent script or gate half runs under its provider interpreter below | [AGENTS.md](../AGENTS.md) "Layout and gates" |
| `--replay-python` or `REPLAY_PYTHON` | gates marked `"runtime": "qiskit-2.5"`; with neither, the running interpreter serves when it holds every replay pin, and an unresolved runtime exits 127 | [ci/AGENTS.md](../ci/AGENTS.md) |
| `${XDG_CACHE_HOME:-~/.cache}/gororoba-quantum/ci-py3.14.7` and `replay-py3.14.7` | `sh ci/pr_checks.sh` lanes and gates when `$PYTHON` differs from the pins (Arch's pytest-xdist reports a git `3.8.1.dev0` version, so the system interpreter never matches exactly); `sh ci/build_host_envs.sh` builds both from the pin files through CI's installer, and `XDG_CACHE_HOME` relocates them for a branch whose pins differ from main's | [ci/AGENTS.md](../ci/AGENTS.md) |
| `~/venvs/gq-max` (CPython 3.14), compute workstation | the exploratory environment of "Defaults" | [gq-max.lock.txt](notes/gq-max.lock.txt) |
| the runner image, `sh ci/runner_image.sh` (CPython 3.14.7, Ubuntu 26.04) | new IQM case bytes on the repository pins | [iqm/README.md](notes/iqm/README.md) |
| `QI_PYTHON` (Python 3.13) | Quantum Inspire SDK, qxelarator, cQASM, OpenSquirrel; locked by [requirements-qi.txt](notes/quantum_inspire/requirements-qi.txt) | [quantum_inspire/README.md](notes/quantum_inspire/README.md) |
| `OQ_PYTHON` | Open Quantum SDK | [open_quantum/README.md](notes/open_quantum/README.md) |
| `QD_PYTHON` | the Quandela MCP server; Perceval itself runs on `$PYTHON` | [quandela/README.md](notes/quandela/README.md) |
| `iqm-python` | IQM Resonance client stack | [iqm/README.md](notes/iqm/README.md) |
| `kaggle-environments-python` (Python 3.13), `kaggle-benchmarks-python` (Python 3.14) | Kaggle's simulation environments and benchmark authoring, isolated from the system protobuf | [kaggle/libraries.md](notes/kaggle/libraries.md#installed-as-isolated-stacks) |
| `qi-stack-python`, `qi-stack` (Python 3.13) | the hash-locked Quantum Inspire stack: SDK, Qiskit provider and PennyLane plugin on qiskit 2.3.0 | [quantum-inspire-family.md](notes/qiskit-packages/quantum-inspire-family.md) |
| `qiskit-debugger-python` (Python 3.11) | qiskit-debugger on its pinned Qiskit 0.43.2 | [qiskit-debugger.md](notes/qiskit-packages/qiskit-debugger.md) |
| `quantum-pipeline-python`, `quantum-pipeline` (Python 3.13) | quantum-pipeline VQE runs on Aer 0.17.2 | [quantum-pipeline.md](notes/qiskit-packages/quantum-pipeline.md) |
| `QB_PYTHON` (Python 3.13) | qBraid SDK (`qbraid`, `qbraid-core`). The guide's venv is the portable default; the build host sets `QB_PYTHON` to `qbraid-python` from the `qbraid-stack` package | [qbraid/README.md](notes/qbraid/README.md) |
| Kaggle kernel | simulations of 14 qubits or fewer | [kaggle/README.md](notes/kaggle/README.md) |

Every interpreter starts with
`GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096`, which the Qiskit Rust
and Aer OpenMP extensions need. Each gate's flags are the ones its command
in [ci/gates.json](../ci/gates.json) spells out; most pass `-B -W error` and
many also run under `-O`, so a check raises explicitly instead of using
`assert`.


## TESS execution profiles

The [signed search measurements](evidence/tess-tglc-star-model/background-box-size/velocity/SIGNED.md)
separate projection, frame reads and device scoring. Set the process
limit before importing NumPy. Start with three workers for these
three detector files and one OpenMP and OpenBLAS thread per worker.
Keep the native SIMD and BLAS dispatch. Measure a serial control on
the same files and compare the complete outputs. Use a single device
owner for fused scoring. Its gathers and reductions do not call Qiskit.

For the CCD 4 orbit fit, import the external REBOUND package before
adding the repository module directory. A spawned process inherits
the parent search path and can resolve the local `rebound.py` first.
Check for `rebound.Simulation` in each worker before starting a fit.

## Inventory reconciliation

Source: package metadata and imports read on the compute workstation and the build host on 2026-11-28 (single reads), and PyPI `Requires-Dist` and `Requires-Python` fields read the same day. Versions stay in the manifests; this section names packages and the conflicts between manifests.

**Present and previously undocumented here.** `gq-max` holds qiskit-addon-utils, -cutting, -sqd, -mpf, -obp and -aqc-tensor, mthree, stim, pymatching, mitiq, qiskit-experiments, iqm-client and iqm-station-control-client. Their role is exploratory. The register of [state/hypercomplex-libraries/libraries.md](state/hypercomplex-libraries/libraries.md) keeps each one's admission status, and the presence of qiskit-addon-mpf in `gq-max` does not reverse its declined workflow above. The build host carries pari, gap and flint as system packages without a row in "Libraries by job".

**Documented and present.** `gq-max` imports `hypercomplex_engine`, `hypercomplex`, `pyoctonion` and `Octonion_Sedenion` (case-sensitive module names, checked 2026-11-28), and the build host carries the same libraries as Arch packages ([hypercomplex-libraries.md](notes/hypercomplex-libraries.md) lists each library's hosts). The witness-set solvers Bertini 1.7 and HomotopyContinuation 2.24.1 run on the compute workstation only.

**Version drift.**
- [setup.md](notes/quantum_inspire/setup.md#environment) named qiskit 2.5.2 as the repository pin; `requirements.txt` pins 2.6.2 and 2.5.2 is the replay pin. The lock `requirements-qi.txt` (qiskit 2.3.1) governs the Quantum Inspire interpreter.
- The Arch `quantuminspire-qiskit-stack` (`qi-stack-python`) carries quantuminspire 4.2.0, qiskit-quantuminspire 0.18.6 and qiskit 2.3.0, against the replay lock's 4.1.0, 0.18.5 and 2.3.1; the two stacks differ in all three versions.
- iqm-client is 34 in `gq-max`, 36 in the iqm-resonance-stack and 37 on PyPI.
- hypercomplex-engine is 0.5.0 in the digest-bound [tables.json](evidence/algebra_packages/tables.json) and 0.7.2 in `gq-max`. The 0.5.0 record holds exhaustive standard tables at D = 8 and 16 and 3000 sampled pairs per dimension from D = 32 to 4096, each pair evaluated by the fast and the holographic engine and compared with `cd_core`. [test_hypercomplex_library_maps.py](../tests/gororoba_quantum/test_hypercomplex_library_maps.py) compares every basis pair at D = 4, 8, 16, 32 and 64 for whichever release imports (0.7.2 on `gq-max`); no retained record covers 0.7.2.

**Conflicts that fix the interpreter split.**
- IQM against runtime: iqm-client 37.0.0 requires `pydantic<2.13.0,>=2.12.4`; qiskit-ibm-runtime 0.51.0 requires `pydantic>=2.13.0` (PyPI metadata). The two never share an interpreter. Its `qiskit` extra also caps qiskit below 2.2 and Aer below 0.18, which the repository pins exceed.
- Quantum Inspire against Python 3.14: quantuminspire 4.2.0 declares `Requires-Python <3.14,>=3.10` (PyPI metadata); the 4.1.0 lock declares the same ([setup.md](notes/quantum_inspire/setup.md#environment)). The SDK needs the 3.13 interpreter.

## Dependency manifests and inventory verification

| Manifest / Register | Scope and purpose | Verification gate |
| --- | --- | --- |
| [requirements.txt](../requirements.txt) | Primary runtime dependencies (Qiskit 2.6.2, Aer 0.18.2, runtime 0.51.0, FLINT, SymPy, SciPy, NumPy, astropy) | `sh ci/pr_checks.sh tests` |
| [ci/requirements-ci.txt](../ci/requirements-ci.txt) | CI gate tools, testing plugins, Quandela adapters, CVXPY/Clarabel solvers, MCP | `sh ci/pr_checks.sh lint\|types\|tests` |
| [ci/requirements-ci.in](../ci/requirements-ci.in) | The minimum version, or the exact one with its reason, of each line of the lock above | `"$PYTHON" ci/pins.py lock`, in the lint lane |
| [notes/gq-max.lock.txt](notes/gq-max.lock.txt) | The exploratory `gq-max` environment, unpinned in use and frozen as a record of what it holds | none; no gate reads it |
| [ci/requirements-browser.txt](../ci/requirements-browser.txt) | Headless Playwright browser automation for measured explorer verification | `scripts/validate_measured_explorer.py` |
| [ci/requirements-replay.txt](../ci/requirements-replay.txt) | Pinned Qiskit 2.5.2 compiler stack for bit-for-bit historical replay | `ci/run_gates.py --replay-python` |
| [packaging/qiskit-aer-cuda/build-requirements.txt](../packaging/qiskit-aer-cuda/build-requirements.txt) | Build tools (`build`, `scikit-build`, `pybind11`, `wheel`) for native Aer CUDA package | [notes/build_host/custatevec.md](notes/build_host/custatevec.md) |
| [state/hypercomplex-libraries/libraries.md](state/hypercomplex-libraries/libraries.md) | Exhaustive distribution register of roles, host presence, and citations | `"$PYTHON" scripts/hypercomplex_libraries.py --out docs/state/hypercomplex-libraries --check` |
| [state/hypercomplex-libraries/libraries.json](state/hypercomplex-libraries/libraries.json) | Machine-readable declared pins, roles and import-root mapping; importers computed at check time | `test_retained_inventory_*` in behavioral suite |


## Libraries by job

| Job | Library | Use it when | Rule and evidence |
| --- | --- | --- | --- |
| Cayley-Dickson products and signs | `cd_core` (in tree) | always: it is the specification | [algebra_circuit_rules.md](notes/algebra_circuit_rules.md) |
| Arrays, batched linear algebra | numpy | any float work; vectorize before pooling | [numerics_best_practice.md](notes/topics/numerics_best_practice.md) |
| Least squares, decompositions, statistics, sparse | scipy | `lstsq` or pivoted QR, never normal equations; `scipy.sparse` for structured systems | [numerics_best_practice.md](notes/topics/numerics_best_practice.md) |
| Exact ranks over F_p and Q(i); null spaces over F_p, Q and Q(i) | python-flint through `scripts/exact_rank.py` | every rank or nullity certificate | [numerics_best_practice.md](notes/topics/numerics_best_practice.md) |
| Groebner bases, eliminations, primary decomposition | Singular 4.4 (`Singular -q`, driven by generated scripts); msolve 0.11 (F4 over a prime field, `-e N` eliminates the first N variables in a two-block grevlex order, `-t` threads) | Singular in global orderings (`dp`, `lp`) for every exact replay, with `sat` returning an ideal; msolve for a modular elimination that exhausts Singular, over a prime `p = 1 mod 4` when the coefficients lie in `Q(i)` (`i` becomes `sqrt(-1) mod p`), with the characteristic-zero result still from Singular or rational reconstruction | [AGENTS.md](../AGENTS.md) "Computer algebra"; [a5-kernel-attachments](evidence/a5-kernel-attachments/README.md) |
| Symbolic algebra, exact matrices | sympy, as `DomainMatrix` for integer products; its ground types are FLINT on the pinned stack | polynomial identities and charts | [numerics_best_practice.md](notes/topics/numerics_best_practice.md) |
| Arbitrary precision | mpmath; python-flint `arb_mat` and `acb_mat` for ball arithmetic | refining a float estimate past float64 rounding. FLINT's `eig` returns rigorous enclosures, and a cluster of near-equal eigenvalues widens its balls | [numerics_best_practice.md](notes/topics/numerics_best_practice.md) |
| p-adic and finite-field arithmetic | pyadic, galois | rational reconstruction, F_p linear algebra beyond FLINT, exact Hensel lifts whose valuation reads the order of an obstruction ([pyadic.md](notes/packages/manual/pyadic.md#hensel-lifting)) | [numerics_best_practice.md](notes/topics/numerics_best_practice.md) |
| Gate-model circuits and transpilation | qiskit | IBM and other Qiskit-compatible circuits; the live Target is the timing authority. Provider-native circuits (Perceval, cQASM) follow their provider guides | [ibm_heron_platform.md](notes/ibm_heron_platform.md) |
| Noise simulation | qiskit-aer, CPU or the host's CUDA build | 14 qubits or fewer on Kaggle; 15 qubits only through an approved case naming the substrate; 16 or more go to IBM hardware through an approved case | [AGENTS.md](../AGENTS.md) "QPU time and calibration", [substrates.md](notes/kaggle/substrates.md) |
| IBM hardware | qiskit-ibm-runtime, client-side `executor_sampler` | `--submit` only after an approved case; `--collect`, `--preserve-raw`, calibration reads and transpilation need no approval | [qpu-submission.md](notes/ibm_quantum/qpu-submission.md) |
| Convex modeling and tomography SDPs | cvxpy, clarabel, scs, osqp | PSD-constrained state/process tomography and classical teleportation benchmarks; inspect residuals and solver status | [quandela/python-stack.md](notes/quandela/python-stack.md), [solver-role-grounding.json](state/hypercomplex-libraries/solver-role-grounding.json) |
| Layout and graph search | rustworkx | replica placement (`vf2_mapping`) | `gororoba_quantum/` |
| Batched density-matrix sweeps | jax | error-scale sweeps in `jax_bridge` on CPU | [jax-bridge-structure-report.md](notes/kaggle/jax-bridge-structure-report.md) |
| Tensor networks, contraction order | quimb, cotengra, opt_einsum | networks beyond a few tensors | [numerics_best_practice.md](notes/topics/numerics_best_practice.md) |
| Photonic circuits | perceval, exqalibur | Quandela runs and their simulations | [quandela/README.md](notes/quandela/README.md) |
| qBraid sessions and device calls | qbraid, qbraid-core | a call through the qBraid SDK. The credit snapshot uses the default interpreter's HTTP client and does not import these packages. Pins stay in the qBraid requirements file; the library register marks both distributions separate | [qbraid/README.md](notes/qbraid/README.md), [requirements-qbraid.txt](notes/qbraid/requirements-qbraid.txt), [libraries.md](state/hypercomplex-libraries/libraries.md) |
| Cayley-Dickson cross-checks | hypercomplex (recursive products, `Fraction` witnesses); hyprat (exact rational coefficients, annihilators, regular representations); hypercomplex-engine (fast basis signs above dimension 16; hypercomplex-algebra wraps it and is not independent); cayley-dickson (recursive products), cayley-calculator, octonion-sedenion, pyoctonion, octonion (PyTorch batches) | an independent witness for a `cd_core` result, through a declared map checked on every basis pair; splitoct serves as the split-signature negative control | [packages/README.md](notes/packages/README.md), `scripts/algebra_package_tables.py` |
| Quaternions | numpy-quaternion (vectorized fields), quaternionic (Numba arrays), pyquaternion (scalar rotations) | quaternion subalgebra checks and rotation bookkeeping | [packages/README.md](notes/packages/README.md) |
| Clifford and geometric algebra | clifford, galgebra (symbolic), kingdon (generated operators) | associative envelopes and rotor controls; they never supply an octonion or sedenion product | [packages/README.md](notes/packages/README.md) |
| Audits that need SageMath | sage | build-host audits whose retained output a pinned gate checks | [rank_locus_rotation_composite](evidence/rank_locus_rotation_composite/README.md#symmetry) |
| Plots | matplotlib | measured figures, and exact or prospective model figures labeled as such; mock outcomes never enter either | [AGENTS.md](../AGENTS.md) "Layout and gates" |
| Tests | pytest, pytest-xdist | the behavioral suite | [ci/AGENTS.md](../ci/AGENTS.md) |
| Thread accounting | threadpoolctl | recording the BLAS and OpenMP runtimes a gate used | [numerics_best_practice.md](notes/topics/numerics_best_practice.md) |
| Provider MCP servers | mcp | `scripts/*_mcp_server.py` | provider guides |
| Kaggle control, browser checks | kaggle, kagglesdk, requests; playwright, selenium | kernel push and status; rendered-viewer and session checks | [kaggle/README.md](notes/kaggle/README.md), [ci/requirements-browser.txt](../ci/requirements-browser.txt) |
| AWS service calls and local stand-ins | host AWS packages | a build-host client, a console script, or a local stand-in named in the package note | [python-packages.md](notes/aws/python-packages.md), [aws/README.md](notes/aws/README.md) |
| Process pools | `gororoba_quantum/parallel.py` | every CPU-bound loop over independent items, except one recorded under the 100 ms floor of `ci/AGENTS.md`; dask and joblib stay unused | below |

A gate that needs a library outside the pin files retains its output with
`--out` and checks that output with the pinned stack, as core-489 does for
pyadic.


## Qiskit-adjacent packages and stacks

The build host carries these distributions beyond the pinned core of
requirements.txt, each built from a recipe in gororoba-infrastructure `packaging/` or from its AUR recipe. This
table registers them. Each linked note in
[notes/qiskit-packages/](notes/qiskit-packages/README.md) gives the package's
usage, commands, flags, hazards and connections, and that directory's README
maps how the packages connect. `"$PYTHON"
docs/notes/qiskit-packages/probe_packages.py --stacks` reruns the offline
probes after any upgrade.

| Surface | Interpreter | Core it carries | Packages |
|---|---|---|---|
| system, `$PYTHON` | Python 3.14 | qiskit 2.6.2, runtime 0.51.0, Aer 0.18.2 (CUDA build) | [qiskit-aer](notes/qiskit-packages/qiskit-aer.md), [ibm-quantum-schemas](notes/qiskit-packages/ibm-quantum-schemas.md), [qiskit-noise-learning](notes/qiskit-packages/qiskit-noise-learning.md), [pauli-prop and qiskit-addon-slc](notes/qiskit-packages/qiskit-addon-slc.md), [qiskit-serverless and qiskit-ibm-catalog](notes/qiskit-packages/qiskit-functions.md), [qiskit-connector](notes/qiskit-packages/qiskit-connector.md), [qiskit-resume](notes/qiskit-packages/qiskit-resume.md), [qiskit-waveform-sim](notes/qiskit-packages/qiskit-waveform-sim.md), [qcog](notes/qiskit-packages/qcog.md), [qubasic](notes/qiskit-packages/qubasic.md), [eigenkit](notes/qiskit-packages/eigenkit.md), [quantum-al](notes/qiskit-packages/quantum-al.md), [perceval-quandela and perceval-interop](notes/qiskit-packages/perceval-interop.md) |
| `quantuminspire-qiskit-stack` | `qi-stack-python`, Python 3.13 | qiskit 2.3.0, Aer 0.17.2 | [quantuminspire, qiskit-quantuminspire, pennylane-quantuminspire](notes/qiskit-packages/quantum-inspire-family.md) |
| `qiskit-debugger-stack` | `qiskit-debugger-python`, Python 3.11 | qiskit 0.43.2 (terra 0.24.1), Aer 0.12.1 | [qiskit-debugger](notes/qiskit-packages/qiskit-debugger.md) |
| `quantum-pipeline-stack` | `quantum-pipeline-python`, Python 3.13 | qiskit 2.6.1, runtime 0.51.0, Aer 0.17.2 | [quantum-pipeline](notes/qiskit-packages/quantum-pipeline.md) |

Each package's placement follows from one requirement:

- The Quantum Inspire family requires Python below 3.14, and pennylane-qiskit
  caps qiskit at 2.3.0.
- qiskit-debugger pins `qiskit==0.43.2` and imports `qiskit.Aer` and
  `qiskit.execute`, both of which Qiskit 1.0 removed.
- quantum-pipeline caps qiskit-aer below 0.18.
- qiskit-serverless caps qiskit-ibm-runtime below 0.51, and its system
  package relaxes that cap.

Four packages carry host hazards that their notes spell out:
- qiskit-connector loads `.env` files on import and overwrites the default
  IBM account.
- qiskit-resume unpickles checkpoint files.
- qubasic's `SHELL` statement runs shell commands.
- qiskit-waveform-sim takes only timing from the Target; its pulse shapes
  and amplitudes are placeholders.

The environments, caches and build trees that these surfaces leave on the
host, and the rules for cleaning them, are in
[runbooks/cache-locations.md](runbooks/cache-locations.md).


## Optimization ladder

See [Kingston circuit archives and IBM imports](runbooks/python-style-and-libraries.md#kingston-circuit-archives-and-ibm-imports) for the measured per-module startup costs, the replay configuration and the byte comparison.

The [sequential Kingston client](runbooks/python-style-and-libraries.md#sequential-kingston-client) lists the module import boundaries for Runtime, Qiskit, SciPy and NumPy, thread limits and paired offline preparation timings. Source [the client configuration](../packaging/kingston-client.conf) before Python starts.

[Template scans, count files and moving-source maps](runbooks/python-style-and-libraries.md#template-scans-count-files-and-moving-source-maps) covers repeated FFTs, image gathers, FITS files and slow archives, with the cases where a faster form changes the last bits.

Climb in this order and stop at the first rung that meets the budget.

1. **Measure.** `py-spy record` for Python stacks, `perf` for native code,
   `hyperfine` for whole commands. A long run writes its full log to a file.
2. **Vectorize.** Broadcasting, batched `@` and stacked `np.linalg` replace
   Python loops over elements; preallocate and keep dtypes concrete.
3. **Batch replicates.** A null calibration or bootstrap runs across
   replicates as arrays, with a gate proving the batched path returns the
   scalar reference's bits ([vectorized-fits.md](runbooks/vectorized-fits.md)).
4. **Pool independent items.** `parallel.ordered_map(function, items)` with a
   module-level `function` and picklable items. Items that share a seeded
   generator draw every input first, in the generator's order, and then map,
   so pooled and serial runs write the same bytes. The pool spawns, so an
   entry script calls it only under `if __name__ == "__main__":` and runs
   from a file rather than stdin. The pool sets each unset BLAS and OpenMP
   thread variable to one for its workers and keeps a value the caller
   exported, which can oversubscribe native threads.
5. **Move exact work to FLINT.** `scripts/exact_rank.py` gives
   `rank_mod` (FLINT `nmod_mat`, a rank modulo a word-size prime, which
   bounds the rational rank from below), `kernel_mod` (the null space modulo
   the same prime) and `rational_kernel` (FLINT `fmpq_mat` reduced row
   echelon form, the rational null space of an integer matrix).
   `gaussian_rref`, `gaussian_rank` and `gaussian_kernel` work over Q(i)
   through the rational realification. A script whose bytes another record
   pins keeps its own elimination;
   `tests/scripts/test_exact_rank_copies.py` compares seven such scripts with
   the helper on retained matrices. A finite-field
   null space certifies nothing over the rationals; the certifying caller,
   such as `d_locus_nullity.nullity`, checks each rational kernel vector in
   Python integers.
6. **Use an accelerator only where a run qualified it.** The host's CUDA Aer
   build and Kaggle GPUs serve the circuits their notes measured; small
   dynamic circuits stay on CPU ([substrates.md](notes/kaggle/substrates.md)).
7. **Shard.** A pooled, batched run that still exceeds one host's budget
   shards to Kaggle CPU sessions by item range, once the user has approved
   the written case every simulator job and notebook session needs
   ([AGENTS.md](../AGENTS.md) "Hardware services"). The successor null also
   shards to the public repository's hosted runners
   ([null-shards.md](runbooks/null-shards.md)).


## Emulating another CPU with Intel SDE

numpy's dispatched loops, OpenBLAS's `DYNAMIC_ARCH` kernel choice and glibc's
libm ifuncs all pick their code path from CPUID, so one float64 computation can
round differently on an AVX-512 runner than on the build host, an AMD Ryzen 5
5600X3D (Zen 3, AVX2, no AVX-512). The Intel Software Development Emulator
runs an unmodified process under a chosen Intel CPU's CPUID and instruction
set, AVX-512 included, so the host reproduces an AVX-512 machine's natural code
path without capping the dispatch (`OPENBLAS_CORETYPE`,
`NPY_DISABLE_CPU_FEATURES`; [ci/AGENTS.md](../ci/AGENTS.md)).

The host carries `intel-sde` 10.13.1 (chaotic-aur), installed at
`/opt/intel-sde/sde64`. A run names the chip and passes the command after `--`:

```sh
/opt/intel-sde/sde64 -icx -- "$PYTHON" -B scripts/n21_dose_decisions.py RUN_DIR --out OUT.json
```

- `-icx` is an Ice Lake server and `-skx` a Skylake server; `-clx`, `-cpx`,
  `-spr` and `-gnr` name other AVX-512 server chips, `-hsw` an AVX2-only
  Haswell, and `/opt/intel-sde/sde64 -help` lists every chip. Emulate the
  model the runner reports: `ci/run_gates.py` prints a `numeric stack:` line
  with the CPU model, numpy's enabled dispatch targets and each loaded
  OpenBLAS core before the first gate. SDE emulates Intel chips only, so an
  AMD runner has no emulated counterpart.
- The process sees the emulated CPUID, so numpy reports `AVX512F` and
  `X86_V4` and dispatches its AVX-512 loops, and OpenBLAS selects its kernel
  for that chip. Exported caps still apply, so one emulated run can take the
  capped path and another the uncapped one.
- The emulator executes each instruction with the hardware's IEEE semantics,
  so the bits match a real chip of that generation wherever the result
  depends only on the instruction path. Cache sizes, core counts and timing
  are the host's, so a library that sizes its blocking from the cache or
  threads by core count can still diverge from real hardware. Pin
  `OPENBLAS_NUM_THREADS=1` and compare against a real run before treating an
  emulated replay as that chip's result.
- A C library built for a later x86-64 level stops under an older emulated
  chip. With glibc built for x86-64-v4, `-hsw` stops at the loader's first
  AVX-512 instruction, and under `-chip_check_exe_only` glibc itself ends
  with `CPU does not support x86-64-v4`. On such a machine
  the emulator runs inside a container whose userland carries a baseline C
  library, with the interpreter, the virtual environment, the checkout and
  the SDE kit mounted at their host paths. `podman run` takes
  `--sig-proxy=false` when the launching session can close before the run
  ends, since a forwarded hang-up ends the emulated process (measured on
  podman 6.2.1 with SDE 10.13.1).
- Cost: importing numpy and threadpoolctl took 12.8 s, and the n21 dose
  decisions run (about 5 s native) took 147 s, about 30 times native.

Measured on the n21 dose-decisions record
`results/live/2026-10-27T014354.701394Z/dose-decisions.json` (written in the
runner image, `scripts/n21_dose_decisions.py`, whose replica covariance is
`psi.T @ psi`, an OpenBLAS product):

| Emulated chip | `OPENBLAS_CORETYPE=Haswell` | numpy cap | Fields that differ from the record |
|---|---|---|---|
| `-icx` | set | set | 0 |
| `-icx` | set | unset | 0 |
| `-icx` | unset | set | 85 |
| `-icx` | unset | unset | 85 |
| `-skx` | unset | unset | 85 |

OpenBLAS's AVX-512 kernel alone moves the record under emulation, and
numpy's dispatch leaves it unchanged. On the hosted runners of audit run
40824932629, every shard reports numpy dispatching `X86_V3` and both
OpenBLAS copies on the `Haswell` core, so both pins apply. The Intel Xeon
Platinum 8573C shard (AVX-512) replays the record exactly. The AMD EPYC 9V74
and 9V45 shards (Zen 4 and Zen 5, AVX-512) differ in 95 fields. Their
`.arms.n21_orbit_window_dose_d7000_feedback_contrast.sigma` equals the
emulated value of the unpinned Intel AVX-512 kernel, and their d10500 arm's
sigma moves in no emulated run. So on those AMD CPUs a CPU-dependent path
outside the reported numpy dispatch and OpenBLAS core still changes the
rounding, and SDE cannot reproduce it. A record that depends on BLAS rounding
replays on the host under emulation only after a real-hardware comparison
has shown the two agree.

## Correctness rules

- Seed every generator and record the seed. Byte replay also needs the
  pinned generator algorithm and dependency versions and a gate that
  compares bytes: NumPy's seeded `Generator.binomial` changed between
  releases (`scripts/atlas_fringe_amplitudes.py`).
- float64 suffices wherever sampling sets the error. An exact claim uses
  exact arithmetic, and extended precision only refines a float estimate.
  A ball enclosure that excludes zero proves a minor nonzero and so bounds a
  rank from below; no precision proves a value zero, so rank deficiency and
  membership in a rank locus need exact arithmetic.
- Float tolerances decide nothing about rank, nullity or local dimension.
  A floating projection stops once a residual falls under its tolerance, so
  a direction along which the residual vanishes to high order passes
  uncorrected; such a test needs a scale where that order exceeds the
  tolerance, or extended precision.
- Run ruff and mypy through `ci/pinned_tool.py` on every touched Python file, and mypy over the `types` lane's scope (`sh ci/pr_checks.sh types`) when a change alters a signature another module imports.
- Record the versions a result depends on inside the result.
- Mock outcomes (`--native-dry-run`) never enter an analysis or a figure.

## Native SDK tools

Each tool below compares a native vendor feature with the repository's own submission path: it sends no job and
changes no default of the submitters, and its note names the interpreter it runs on. Every mode runs offline except
`--backend live:NAME` of the dynamical-decoupling and resilience tools, which reads a free live calibration of the
saved account.

- IBM (qiskit, qiskit-ibm-runtime): dynamical decoupling, fractional gates, EstimatorV2 resilience and stretch
  support, in [ibm_quantum/native-sdk-opt-ins.md](notes/ibm_quantum/native-sdk-opt-ins.md).
- IQM (iqm-client and its Qiskit bridge): native compilation of a retained case, offline readout inversion and the
  request-byte comparison, in [iqm/native-sdk-comparison.md](notes/iqm/native-sdk-comparison.md). An IQM receipt
  names the posted bytes by `wire_sha256` and retains them as `submitted-body.json`.
- Quandela (Perceval): noise simulation of retained Belenos runs, mesh and gate cross-checks, and offline
  mitigations, in [quandela/perceval-native-integration.md](notes/quandela/perceval-native-integration.md).

## Rust extension surreal_algebra_py

`surreal_algebra_py` is the PyO3 binding of the gororoba-open crate `surreal_algebra` (`crates/surreal_algebra_py`): the
`HahnSeries` type, `hahn_cd_multiply` and `valuation_jump`. It is a compiled extension outside every manifest
here, and [valuation_jump_crosscheck.py](evidence/a5-zero-product-jets/valuation_jump_crosscheck.py) is its only
consumer.

The workspace pins pyo3 with `extension-module` and without `abi3`. The library therefore binds the CPython minor
version of the interpreter named at build time, and it loads only in that interpreter. Build and install it on the
compute workstation without maturin, from a gororoba-open checkout:

    PYO3_PYTHON="$PYTHON" CARGO_TARGET_DIR="$(pwd)/.cache/gate-target" cargo build --release -p surreal_algebra_py
    SUFFIX=$("$PYTHON" -c 'import sysconfig; print(sysconfig.get_config_var("EXT_SUFFIX"))')
    mkdir -p "$DIR" && cp .cache/gate-target/release/libsurreal_algebra_py.so "$DIR/surreal_algebra_py$SUFFIX"

`DIR` is a directory outside every checkout, such as `~/opt/surreal_algebra_py/COMMIT` named by the gororoba-open
commit it was built from. A script finds the module through `SURREAL_ALGEBRA_PY_DIR=DIR`. Without it, the cross-check
prints a `skipped:` line and exits 77, and no hosted check imports it.

## Trajectory replay and offline circuit construction

Source [trajectory-support.conf](../packaging/trajectory-support.conf) in
a replay subshell. The process pool owns the CPU budget. Three workers
are the tested setting on a 32-CPU Linux allocation, subject to the
affinity and quota limits in parallel.py. Start with one on a small or
busy allocation. Pin each native pool to one before import. Two loaded
OpenBLAS libraries each reported one thread. Keep the distribution
mapping in the [library register](state/hypercomplex-libraries/libraries.md).
The following register covers the measured code paths.

| Surface | Imports and cost | Optimization and check |
|---|---|---|
| tess/trajectory_support.py | argparse, pathlib, json, sys, hashlib, itertools and functools handle input checks, product order, output and worker arguments. NumPy handles the dense arrays. | Precompute ordered contiguous bin slices once per site. Reject gaps. Compare bytes to Boolean gather even with masked pixels. |
| Image reads | moving_plants loads Astropy FITS and WCS. phase_transfer excludes earlier patches. pixel_localization projects motions. position_transfer injects into calibrated frames. | Read 16 sites per batch. Preserve per-batch input digests. Changing the vector length can change inverse WCS stopping at the last few millionths of a pixel. |
| Filter and fit | guarded_velocity, velocity_refinement and velocity_coverage supply comparators and flux. scipy.ndimage.correlate measures support. scipy.optimize.least_squares uses a six-column analytic derivative. | Map sites, support-matched control images and injections through parallel.ordered_map. Spawned workers have one inner slot. Each site reuses its images and calibration. Keep the array and solver precision. Central differences check every derivative. |
| tests/test_tess_trajectory_support.py | json, itertools, collections and math recount the records. NumPy, SciPy and pytest check numerical fixtures. | Keep the independent reference formula and direct rank count. Avoid reading image files in these tests. |
| background-box-size/velocity_mask.py and tests/test_tess_velocity_controls.py | csv and pathlib read 16-row tables. The test reuses pytest's patch fixture and Path. | Count reverse and forward blank alarms in one traversal. Positive flux has an undefined reverse rank. |
| Offline Qiskit | QuantumCircuit and Parameter build a template. Statevector checks amplitudes outside the timed loop. | Bind numeric parameters for a fixed topology. Rebuild if topology or gate order changes. Keep this import outside the TESS workers. |

On the pinned interpreter, a fresh process with NumPy already loaded
reported 593 ms cumulative import time for tess.trajectory_support.
Nested cumulative reads included 115 ms for scipy.ndimage, 65 ms for
scipy.optimize, 72 ms for astropy.io.fits and 100 ms for astropy.wcs.
Qiskit took 175 ms in a separate process. These times overlap within the
import tree. Repeat with `-X importtime` after warming the file cache
and again under representative load before choosing a pool size.

During concurrent image work the six alternating rounds on one
335-exposure patch took median 0.925 and 0.669 ms of CPU for gather
and slice binning. Four whole records (transfer, repeat, population,
blanks) reproduce byte for byte. Wall time on the 1,536-trial grid
changed from 185 s with two workers to 128 s with three. Both load and
implementation changed. This pair cannot isolate a scaling factor.

The separate Qiskit probe takes median 2.82 ms CPU to build 64 circuits
and 0.647 ms to bind the same angles. Template construction is outside
the latter time. Each of eight qubits gets an RY rotation of the same
angle followed by a CX to its cyclic successor. Angles are i/64 radians
for i from 0 to 63. All 256 complex amplitudes per circuit agree at
absolute tolerance 1e-13. This measures construction only. The probe
uses neither a backend nor a random seed. No GPU timing enters the
comparison. On a new CPU or notebook, record cold import, warm wall
and process time, native pool counts, memory ceiling, simultaneous load
and the byte comparison before adopting any setting.

### Cross-sector scoring and profile calibration

The [profile and control experiments](evidence/tess-tglc-star-model/survey-response/trajectory-support/RESULT.md#what-costs-precision-at-fixed-detection)
reuse the same process settings. NumPy 2.5.4, SciPy 1.18.1 and Astropy
8.0.3 run on pinned CPython 3.14.7 on x86-64 Linux. The package
register already covers their import roots.

| Module | Cost and retained check |
|---|---|
| tess/blind_search.py | An absolute deviation often equals positive zero. NumPy partitions complete series including these zeros. Keep nanmedian for negative zero and irregular missingness. Test input bytes and output signs. |
| blind_s19_ccd3_cross_score.py | Stamp widths need residual and variance alone. Call strip_background directly and skip the discarded SciPy correlations and clipped image. |
| test_tess_blind_s19_ccd3_cross_score.py | Generate the same 20 seed values once. Map two groups through parallel.ordered_map. Pytest sets one inner slot. Check all 19 finite nulls per draw. Compare every rank with full classification and retain the separate injected-source test. |
| tess/profile_transfer.py and tess/control_transfer.py | argparse, pathlib, hashlib and json check the archived inputs. NumPy handles exposure support. Reuse the geometry per patch and map patches in order. Refit only newly admitted paths in the omission test. |
| tess/trajectory_support.py and test_tess_trajectory_support.py | A second Gaussian shares the six parameters. Check all Jacobian columns by finite differences and integrate the independent squared derivative on a grid. |

A single cProfile trace of the first pure-noise trial on 5d7ff1bee
attributes 10.37 s of 21.51 s to temporal medians. Five paired full
trials alternate order using draw 2026-12-21T200802Z indices 5 and 6
as in ScoreTest. All score fields and null array bytes match. Median
CPU changes from 20.66 (20.20–29.74) to 17.23 (17.01–19.39) seconds,
wall from 24.90 (20.48–34.34) to 21.08 (18.40–21.48). Concurrent
load varies. The full rank audit retains stamp classification on all
20 draws. It checks each rank against a separate inclusive count.

For an optional circuit comparison use the worker settings file before
import and keep QISKIT_PARALLEL false in the replay subshell. Qiskit
2.6.2 reports serial execution for two requested processes. On the
same 64 circuits, ten alternating warm batches give median CPU 0.515
ms (0.504–4.139) for positional binding and 0.643 ms (0.549–1.451)
for a parameter dictionary with flat_input enabled. All state vectors
agree within 1e-13. Keep positional binding for that single parameter.
This measures neither hardware nor a search acceleration.

### Reproducing the accelerator coverage

The 91 TESS files need a pinned Python environment plus optional
packages. A child interpreter must resolve astronomy REBOUND before
any local module of the same name. Put a directory containing only
sitecustomize.py on PYTHONPATH. In that file append the directories
of the optional distributions to sys.path after the pins, including
SEP, REBOUND 4.6.0, ASSIST 1.2.3, PyTorch 2.16.0 with CUDA and Triton
3.9.0. Use the same Python ABI. Compatible distribution packages
can supply those directories without a system install. Verify their
digests before extraction. Keep the package source tree off PYTHONPATH.

For a WSL run set DRIVER_DIR to the directory containing libcuda.so.1,
ASSEMBLER to the CUDA toolkit ptxas executable and CACHE to an empty
private cache directory. Use a shell with an eight GiB memory cap.

```sh
set -eu
PYTHON=${PYTHON:-python3}
. ./packaging/trajectory-support.conf
export PYTHONPATH="${OPTIONAL_BOOTSTRAP:?}"
export TRITON_LIBCUDA_PATH="${DRIVER_DIR:?}" TRITON_PTXAS_PATH="${ASSEMBLER:?}"
export TRITON_CACHE_DIR="${CACHE:?}" CUDA_VISIBLE_DEVICES=0 GOROROBA_GPU_GIB=2
export PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
"$PYTHON" -W error -c 'import torch, triton, rebound, assist, sep
if not torch.cuda.is_available():
    raise SystemExit("CUDA unavailable")
print(torch.cuda.get_device_name(), torch.__version__, triton.__version__)'
"$PYTHON" -W error -m pytest -n 3 --dist loadfile -q --durations=12 tests/test_tess*.py
```

On a laptop RTX 4090 with CUDA 13.5 the seven device checks cover
fused shell scoring, casting, partial sums, launch geometry and
three window median cases. Without Triton all seven skip. Check
the skip count and the device name before comparing runtimes.
This suite checks numerical behavior. Its wall time includes CPU
tests and gives no estimate of GPU speedup on a survey.

### Exact transfer on retained TESS scores

[The rank calculation](evidence/tess-tglc-star-model/survey-response/trajectory-support/RESULT.md#how-much-does-a-quiet-evaluation-batch-tell-us)
uses standard-library integer arithmetic. In tess/control_transfer.py,
math.comb counts label choices, fractions.Fraction preserves exact
level boundaries, dataclasses keeps one immutable result and
itertools.combinations visits each unordered footprint pair once.
The trajectory support test enumerates labels independently with
itertools and compares direct empirical distributions. It keeps the
continuous reference separate from the tied-score detection rule.

On x86-64 Linux with pinned Python 3.14.7 and trajectory-support.conf,
five batches of ten warm replays take 3.43 to 3.44 ms per replay.
Each replay checks the 183 retained training and 80 reserved locations,
scans the 183 and 55 scores, and computes the two distributions and
both zero-flag budgets at a 5% probability limit. Input decoding and
imports precede timing. A single row of n+1 integer path counts serves
the m by n scan. Its left and upper dependencies serialize updates.
Keep the small calculation on one CPU thread. Measure again for larger
batches as both the grid and the integer widths grow.

A repeat under concurrent test load gives 3.62 to 3.64 ms. An untimed
call counter confirms 34,453 disjointness checks per replay. The
benchmark uses the spread, repeat and blank lists and the common control
array from test_shared_background_control. Time five batches with
timeit.repeat, number=10. Within each call rebuild the training set
using disjoint_scores, run rank_scan once and run rank_transfer and
zero_flag_budget for each of the two levels. Multiply each batch time
in seconds by 100 to report milliseconds per replay.

The separate exhaustive test dispatches 25 independent sample-size
pairs through parallel.ordered_map. Each worker enumerates every label
order at one pair of sizes. The returned counts must match C(m+n,m)
in input order. The warm benchmark above excludes that test.
