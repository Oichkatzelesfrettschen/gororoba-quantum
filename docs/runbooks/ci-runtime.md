# CI runtime and affected replay selection

Status: the sharded audit, the affected-replay selection (`ci/gate_inputs.py`, `ci/full_gate_inputs.json`), the gate
ledger and its read tracer, and the timing merge (`ci/merge_gate_timings.py`, `ci/analyze_timings.py`) described below
no longer exist. `pr.yml` runs lint and types on each pull request and push to main and spelling on each pull request, `full.yml` runs the test and contract suites
nightly, and every entry
of `ci/gates.json` runs on demand ([ci/AGENTS.md](../../ci/AGENTS.md)). The measurements and commands that follow
record the CI of the period they were taken in.

The CI runner spent most of its time computing replays, with an uneven
critical path. Rewriting the small shell setup scripts would address a
minor share of the measured cost. The Python runner now selects long replays
by their inputs, constrains native-library threads, and retains machine-readable
per-gate timing artifacts.

## Measured baseline

The sampled ubuntu-latest runners exposed four logical/affinity CPUs and
roughly 16 GB of memory. CPU models varied among AMD EPYC 7763, 9V45 and
9V74. The reports retain each job's runner-spec lines; the worker count
follows the allocation rather than the guide's earlier two-CPU assumption.

The retained analyses name successful GitHub runs and derive elapsed seconds
from the jobs API and each gate's printed duration. Both runs used Python
3.14.7; the Quantum Inspire job used its separate 3.13 interpreter.

| Measurement | Main run 39081984593 | PR run 39084161537 |
|---|---:|---:|
| Workflow-created to final job-completed interval | 2,885 s | 674 s |
| Workflow-created to first job-created delay | 1,040 s | 0 s |
| First job-created to final job-completed interval | 1,845 s | 674 s |
| Sum of runner job intervals | 8,262 s | 2,678 s |
| Sum of dependency-install steps | 446 s | 253 s |
| Sum of primary gate-shard steps | 6,959 s | 2,133 s |
| Sum of gate subprocess elapsed times, including QI lane | 18,091.8 s | 8,277.2 s |

Subprocess elapsed times overlap. They include contention and are neither
CPU seconds nor billable runner seconds. The main run spent 17 minutes 20 seconds before its jobs were created.
The workflow concurrency policy serialized main runs, so a new tree waited
behind an exhaustive run. The API samples establish these two runs, rather
than a distribution of queue delays. The main shards ranged from 174 to
1,780 seconds; the PR shards ranged from 165 to 612 seconds. Static gate
estimates understated several PR gates by factors of five to seven.
The repaired manifest uses the median observed primary-lane duration from
these two samples where a sample exists. Native-thread limits and code
changes require fresh hosted samples before claiming a workflow speedup.

[Main timing records](../evidence/ci_runtime/main.json) and
[PR timing records](../evidence/ci_runtime/pr.json) retain job/step totals
and every parsed gate sample. The reports keep the QI lane distinct.

## Compiler construction cost

The critical main gate, core-379, recompiles six circuits at eight seeds on
three snapshot Targets in normal and optimized Python: 288 compile jobs.
Each job called `calibration_snapshot.noise_model`, discarded the resulting
Aer channels, and used only the Target. `n21_conjugation_noise._backend` now
calls `build_target` directly, through the same SnapshotBackend constructor.
Every seed still runs through the same pass manager and retained comparisons.

`scripts/check_n21_conjugation_target.py` compares instruction durations and
errors, qubit properties, dt, operation names and backend names against the
noise-model construction for all three snapshots. Its patched noise-model
constructor raises if the compilation-only path attempts channel creation.
The contract runs in normal and optimized Python. The full all-seeds replay
checks retained routed gates, layout, feedback stages, selected seeds, depth,
duration and count-derived summaries separately.

[Target construction timings](../evidence/ci_runtime/target_build.json)
measure one retained snapshot on the build host. The measurement isolates
construction cost; the end-to-end hosted comparison remains a separate check.
The normal-mode all-seeds replay reproduced all 144 compilations and
derived fields in 102.33 seconds on the build host; optimized Python
reproduced the same denominator in 82.07 seconds.
[Local replay records](../evidence/ci_runtime/local_replay.json) bind the
commands and results to the script digest and tool versions. The historical hosted
gate took 1,779.9 seconds for both Python modes on a different machine;
those two measurements establish different execution boundaries.

Exact symbolic/rational certificates retain their arithmetic. Float NumPy
arrays cannot replace those certificates' exact domains. Large statistical
replicate loops follow the existing batched NumPy and scalar-equivalence
contracts; transpilation uses Qiskit's compiler rather than a numerical fit.

## Pinned runner infrastructure

The primary workflow pins Ubuntu 26.04 and runs a separate Ubuntu 24.04
compatibility job over native imports, Target equivalence and scheduling contracts.
The official runner-image announcement confirms Ubuntu 26.04 GA and the
October 19 to November 19 ubuntu-latest migration
([runner-images #14748](https://github.com/actions/runner-images/issues/14748)).
The setup-python manifest supplies Python 3.14.7 and 3.13.15 for that image. Official action manifests
verified Node 24 for checkout v7.0.1, setup-python v7.0.0, cache v6.1.0,
upload-artifact v7.0.2 and download-artifact v8.0.2. The workflow pins each
release by its resolved commit SHA, avoiding the deprecated Node 20 actions
reported by the initial hosted run.

The macOS leg of the `arm` job once failed in its "Fetch main" step with `git: 'remote-https' is not a git
command` and `fatal: remote helper 'https' aborted session` (exit 128, 0.2 s after `brew install flock coreutils`
returned; run 43661745421, job 132652376957, image `macos-15-arm64/20261104.0514`, `/opt/homebrew/bin/git`
2.56.0; no test ran). The Homebrew step poured only the flock 0.4.0 and coreutils 9.12_1 bottles and touched no
git formula, and the next run of the same workflow (43662577177, ten minutes later) passed that step on the same
image, the same git, the same two bottles and the same step order, which has stood since 2026-11-09. The failure is
unreproduced and the workflow keeps its order. `hypothesis:` a transient state of the runner's Homebrew prefix
hid `git-remote-https` from git's exec path; a second occurrence with `git --exec-path` and a listing of that
directory in the step's log would test it.

## Selection and resource boundaries

- PRs always run the behavioral `pr` tier and add affected `full` gates.
  Main pushes apply that selection to their before/after diff. Nightly and
  manual events execute the entire manifest.
- `git diff --no-renames --name-only -z` retains both sides of renames,
  deleted paths and filenames containing whitespace. A missing base triggers
  exhaustive selection. Fetch/diff failures select exhaustive verification.
- `ci/gate_inputs.py` follows nested local imports and Python source literals.
  `ci/full_gate_inputs.json` owns reviewed dynamic data and source scopes.
  Broad scopes protect source manifests and raw-job censuses; they can select
  extra gates. The graph is conservative, rather than an exact read trace.
  New dynamic reads require an updated scope in the same change. Dependency
  and workflow changes select every full gate.
- The gate pool uses affinity bounded by ancestor cgroup quotas. Native BLAS,
  OpenMP and NumExpr each receive one thread in CI. Local explicit thread
  settings remain available. Independent gate processes supply parallelism.
- New pushes cancel stale checks for the same event and ref. Nightly and
  manual runs have separate concurrency groups so pushes preserve their
  exhaustive coverage.
- Each shard uploads actual durations, estimates, exit codes, user/system CPU
  time, peak RSS, allocated workers and wall time
  even when a gate fails. Completion lines appear immediately. A failed
  gate keeps the remaining gates running.

The behavioral contracts exercise import closure, added/deleted inputs,
source digests, manifest coverage, toolchain selection, thread settings,
keep-going execution, JSON timings and timing denominators in both Python
modes. Existing Rocq routing and pin contracts continue to bind proof replay.

## Reproduce the decomposition

From the repository root, export the intended interpreter as `PYTHON`.

```sh
export PYTHON="${PYTHON:-python3}"
run_id=39081984593
gh api "repos/Oichkatzelesfrettschen/gororoba-quantum/actions/runs/$run_id" > /tmp/ci-run.json
gh api "repos/Oichkatzelesfrettschen/gororoba-quantum/actions/runs/$run_id/jobs" \
    --paginate > /tmp/ci-jobs.json
gh run view "$run_id" --log > /tmp/ci-run.log
commit=$(gh run view "$run_id" --json headSha --jq .headSha)
git show "$commit:ci/gates.json" > /tmp/ci-manifest.json
"$PYTHON" ci/analyze_timings.py --jobs /tmp/ci-jobs.json --log /tmp/ci-run.log --run /tmp/ci-run.json \
    --run-id "$run_id" --manifest /tmp/ci-manifest.json --out /tmp/ci-analysis.json
# Add --refresh-estimates to update ci/gates.json from successful primary-lane samples.

git diff --no-renames --name-only -z origin/main HEAD > /tmp/ci-changed.bin
"$PYTHON" ci/run_gates.py --changed-files /tmp/ci-changed.bin --list
"$PYTHON" -B -W error -m pytest -n auto tests/ci/test_gate_inputs.py
```

The remaining optimization frontier is measured per gate: split long,
independently checkable compile inventories across shards; profile exact
symbolic replays before changing algorithms; and refresh timings after
hosted resource limits apply. A reduced behavioral fixture complements the
exhaustive replay rather than establishing the full corpus's scientific claim.

## CPU scheduling and independent contracts

`parallel.available_cpus()` intersects scheduler affinity with the CPU quotas
of the process and its cgroup ancestors. The runner maintains that many CPU
slots across all active gates. Ordinary gates consume one slot; twenty gates
with independent inner work reserve the whole allocation using `workers: all`.
A reserved gate receives the slot count through `GOROROBA_WORKERS`. Other gates
wait until enough slots return. BLAS, OpenMP, NumExpr, Rayon and Qiskit process
counts default to one so nested native pools share the same finite allocation.
Explicit local native overrides remain visible in runner-spec output.

The [spawn budget probe](../evidence/ci_runtime/cpu_budget.json) reproduced
an allocation leak on a 12-CPU host: a two-slot parent gave its pool children
another two-worker budget and 12 default simulator threads. `workers()` and
`default_threads()` now share the affinity/quota-bounded `GOROROBA_WORKERS` cap.
A child-only pool initializer assigns one slot to each child; nested maps stay
in their owning process and simulator defaults use one thread. The parent
retains its two-slot budget. The retained before/after probe records process
IDs, item order and budgets, and the self-test also runs on one-CPU affinity.
Three source-bound mathematical replays pass before their source checksums are
refreshed, with identical retained result bytes.

The runtime suite exposes 45 named cases in a static registry. CI expands the
registry before longest-first shard assignment, so independent cases can occupy
different runners. Default script execution retains every case in original
order through the spawn pool; case workers cap their own nested pools at one.
Rocq bundle replay similarly maps independent isolated bundle processes through
the detected pool and returns bundle records in request order.

An isolated POSIX Python collector measures user/system CPU seconds and maximum
resident set size through `resource.getrusage(RUSAGE_CHILDREN)` for one gate
process tree. Separate collectors prevent parallel gates from mixing counters
and remove the external GNU time dependency. macOS RSS bytes convert to KiB. Peak RSS is a process maximum, rather than a
sum of simultaneous child memory. These resource fields complement overlapping
elapsed times; elapsed totals remain distinct from billed runner intervals.

The call budget of tests/conftest.py (`GOROROBA_TEST_CALL_SECONDS`, ci/AGENTS.md) reads wall time, so contention
alone can fail a unit. Local runs of tests/gororoba_quantum/test_contract_suites.py on a loaded host failed three units
with the call-budget text "over 1.5 times the 10 s pull-request budget": `runtime_contracts:schema_discrimination`
(24.27, 23.03 and 19.04 s), `kernel_limit_contracts:_four_support_paths` (18.13 s) and
`correction_collection_contracts:verify` (22.31 and 16.73 s). On a 4-vCPU cloud VM with the pinned Python 3.14.7
environment (2026-11-15) `correction_collection_contracts:verify` took 3.12 s serially and 19.55 s under `-n 8`
beside four CPU-bound loops, failing with the same text; the same load with the variable at 0 passed all 83 units,
and an unloaded run with the variable at 1 failed that unit with the same text. A local run on a loaded host sets
the variable to 0. A unit that fails there is classified only after a rerun on an unloaded host, or with the variable
at 0: the rerun's result and its unloaded call time, compared with the unit's earlier unloaded time, decide between
contention and a regression, since a slower unit can cross the budget only under load and give the same text.

## Exact arithmetic and dependency qualification

[Rank-sector benchmark samples and program](../evidence/ci_runtime/rank_sector.json)
retain the exact method and measured environment. Rank-sector success probabilities now accumulate 16 sparse rational products
into the full 32-coordinate image instead of constructing a dense SymPy matrix
per call. A 256-case contract compares exact Fractions with the independent full
symbolic matrix, including the adversarial rational `1 - 2^-60`. The local
224-evaluation benchmark measured median 4.1601 s before and 0.03065 s after;
the containing repetition-delay check measured median 1.4091 s and 0.5988 s.
These measurements describe the build host. Both Python modes passed the full
rank-sector circuit and exact-arithmetic contracts.

The [dependency audit](../evidence/ci_runtime/dependencies.json) checks 78
packages against release metadata. Current pins advance Qiskit to 2.6.0,
Pydantic to 2.14.1, IBM schemas to 0.13.20261016, Ruff to 0.17.1, mypy to 2.4.0
and Playwright to 1.64.0; threadpoolctl 3.7.0 reports actual loaded native pools.
The Quantum Inspire lock retains upstream-required versions under Python
3.13.15. Ruff uses Python 3.13 formatting and a Python 3.13 lint target for
shared `qi_*.py` scripts.

Qiskit 2.6 changes seeded routing relative to the retained Qiskit 2.5 receipts.
Current behavioral and operator contracts run on 2.6. Source-recompilation gates
that compare historical costs or simulated responses declare the producer
runtime in the manifest. The GitHub shard planner requests `ci/requirements-replay.txt` only
when a shard contains those gates; dispatch requires `REPLAY_PYTHON` and reports
the runtime in timing records. Historical raw costs and version labels retain
their recorded values.

The upgraded Rust extension needs more static TLS alongside Aer's libgomp.
CI and Kaggle configure `glibc.rtld.optional_static_tls=4096` before interpreter
startup. The glibc default is 512 bytes, so the explicit capacity reserves an
additional 3584 bytes per thread, plus loader alignment. The setting follows
[glibc's dynamic-linker documentation](https://sourceware.org/glibc/manual/latest/html_node/Dynamic-Linking-Tunables.html).
Fresh normal and optimized imports and SDK options inventories passed under
warnings-as-errors. Kaggle tests verify startup propagation offline; GPU
execution remains a separate measurement.

Rocq 9.3.0, OCaml 5.5.1 and independently versioned Stdlib 9.2.0 replace the
older toolchain. Fresh compilation, kernel checking and raw-assumption receipts
cover formal certificates, C881, folding, TargetFlipN21 and Stiefel. The four
short bundles passed concurrent replay; Stiefel passed separately in 331.6 s.
Raw kernel diagnostics include the additional Rocq 9.3 informational output.

The walk-scaffold replay separates two SDK contracts. The producer gate requires
byte-identical format-17 QPY and JSON extraction under Qiskit 2.5.2. The current
SDK gate requires the same JSON bytes, all 56 loaded circuits equal, and the
existing numerical law, likelihood, optimum and scientific decision checks.
Qiskit 2.6 writes format 18 with a changed binary representation; the original
extract and its source ledgers retain their recorded bytes.

## Optimizer coordinates and reproducible scientific results

Hosted run 39086132104 reproduced the orbit-window fit with control phase
-0.4676820606691535 instead of -0.4676843006565198 and second-round excess
0.17288122760296823 instead of 0.17287973432964707. The old replay compared
coordinates at 1e-6, so the gate failed. The coordinate shift changes total
G-squared by 2.66e-10 and the largest arm probability by 1.17e-7, equivalent
to 0.00048 expected counts at 4096 shots. The retained point's law Jacobian
has singular values 0.493, 0.122 and 0.0497: local rank is full. Statistical
non-significance therefore cannot justify calling the coordinates unidentified.

SciPy L-BFGS-B uses finite differences with default eps 1e-8, gtol 1e-5 and
ftol 2.220446049250313e-9. At retained G-squared 5.5921, the objective stopping
scale is about 1.24e-8. The measured objective shift lies below that stopping
scale; the fitter specifies less coordinate precision than the old assertion.

The replay now compares complete induced laws and likelihoods at the unchanged
1e-6 scientific replay tolerance. A separate check requires every pair-model
coordinate to stay inside its declared domain and reproduce its own stored laws
within 64 float64 epsilons. Parameter names, scientific decisions, structural
fields and measured counts retain their exact comparisons. Regression cases
accept the measured stopping drift and equivalent phase branches and reject
changed laws, corrupted coordinate/law bindings and out-of-domain coordinates.
Raw reports retain their original coordinates.

## Short PR contracts and stable shard plans

Fourteen expensive gates originally labeled PR checks now declare full-tier
input scopes: exhaustive geometry, archive-derived crosschecks, calibrated
channel replays and retained QX conformance. The full corpus still runs whenever
its code or declared evidence changes. Small atlas channel, JAX program and QX
emitter/parser contracts run on every PR in both Python modes. A regression
wraps file access and rejects any attempt by those contracts to read `results/`
or `docs/evidence/`, including reads during import. Hardware exclusion metadata
continues to come from the actual visibility analysis, loaded and cached on
first hardware use; importing pure emitters leaves the archives unopened.

Shard assignment balances estimated occupied CPU-slot seconds. A gate reserving
four slots for ten seconds contributes forty slot-seconds. The stable planning
profile defaults to the measured hosted four-CPU allocation (`--shard-cpus 4`);
every shard in a run uses the same profile, so heterogeneous host CPU limits
cannot change shard membership. Actual execution still uses every detected CPU
and respects the caller's worker cap. Plans and timing records retain the
planning profile alongside actual allocated resources.

Qiskit 2.6 emits elementary KG24 gates where 2.5 emitted named RCCX/CCX gates.
Order-finding resource checks lower both representations to the common declared
elementary basis and compare the same independent CX/T/T-dagger budgets. The
native shared-predicate probe recognizes only complete, exactly matched RCCX
endpoint spans and verifies full operators. Its current-SDK contract keeps the
original 1e-12 scientific bound and records current costs separately from the
producer's historical receipt. Historical QPY digest receipts and version-stamped
wide-control reports use their producer interpreter; raw reports remain intact.

The first broad upgraded PR replay completed 411 gates: 397 passed and 14
failed. The failures exposed historical serialization/synthesis comparisons,
renewed proof-receipt hashes and derived source identities. Focused qualification
renews only derived hashes after unchanged mathematical and hardware-statistic
results are verified. The rank-endpoint regeneration changed only its producer
source-hash map. Formal registry claims bind the freshly checked Rocq 9.3
receipts. Original raw archives, native probe result and archived probe retain
their recorded bytes.

All 45 current-SDK runtime cases passed together (323.14 s wall, 377.04 s user
CPU, 5.21 s system CPU, maximum process RSS 990824 KiB on the shared build host).
The fragmented-layout case triggers a native Sabre capacity-overflow panic on
a valid Target restricted to qubits 0-4. Existing compile isolation converts the
panic and successfully compiles the explicit layout [0,1,2]; an isolated replay
passed. The measurement qualifies the recovery boundary, rather than asserting
that the upstream router accepts every admission Target directly.

The planted-detuning contract draws all 20 random streams before dispatching
independent fits through the spawn pool. The fitter arithmetic remains identical.
[The retained benchmark](../evidence/ci_runtime/patch_window.json) measured
83.956804 s serially and 29.859811 s with four workers, including spawn, on a
shared host. All result dictionaries and random streams match byte for byte.
The observed 2.81-fold speedup is one local sample.

The QI emitter contract checks availability through `qi_stack.live()` and runs
the synthetic emitter under both installed interpreters. A direct qxelarator
0.10.0 import with `-W error` reproduced exit 139 during interpreter shutdown;
the ordinary import and the existing isolated probe both exit successfully.
The probe applies the repository's narrowly scoped SWIG `__module__` warning
filter and checks the installed versions against the QI lock. The emitter
contract exercises serialization and parsing; live simulator conformance remains
a separate gate.

Upstream main removed the Kaggle CI-shard replica during integration. The merge
retains that removal and the native TLS setup used by ordinary Kaggle entries;
historical-compiler provisioning remains in the GitHub shard planner.

The coherent-family and fringe full replays also reserve the detected CPU
allocation for their existing edge, bootstrap and resimulation pools. Their
[local four-worker qualification](../evidence/ci_runtime/atlas_pool.json)
reproduces both lane-4 backends in normal and optimized Python at unchanged
tolerances. The one-worker hosted samples were 905.0 s and 757.7 s; the local
four-worker samples use a different machine and establish qualification rather
than a controlled speedup.

The QI job's first qualified artifact exposed another single-slot pool: the
box-kite binding replay used 426.84 user CPU seconds over 428.32 elapsed seconds
with four CPUs available. Both box-kite emulator gates and the N21 conformance
gate now reserve the allocation for their existing ordered pools. The
[local four-worker replay](../evidence/ci_runtime/qi_pool.json) passes all
three commands with `GOROROBA_QI_REQUIRED=1`, including exact retained seeded
counts and the original reset-law and mutation checks. Local walls are 155.64 s for the binding replay,
34.30 s for N21 conformance and 12.71 s for the short box-kite replay; hosted measurements remain separate.

## Complete Ubuntu 26.04 qualification and refreshed estimates

[Run 39089695277](../evidence/ci_runtime/ubuntu26-qualified.json) passed all
491 primary cases and five QI-required gates, Ubuntu 24.04 compatibility,
external ground truth and Rocq replay. The receipt includes the per-gate CPU,
RSS and worker artifacts. The six primary shard walls were 210.54, 624.94,
859.71, 788.04, 1135.42 and 588.67 seconds. Old one-worker estimates overvalued
the newly pooled atlas gates and left the last shard with the long planning
contract and several archival replays. The manifest now uses successful
primary-lane samples from the detected four-CPU allocation. The three newly
pooled QI gates retain their prior estimates until their own hosted sample,
since their worker allocation changed after that run. The final scheduling
commit receives a fresh hosted run. These runs cover different selections from
the earlier PR baseline; their walls do not establish a controlled workflow
speedup. The repetition-delay planning contract remains the longest single-slot
case at 635.81 seconds in that qualification.

The final main merge adds eight Quandela gates, including three full-tier static
mesh checks. Their reviewed scopes cover the exact retained S3 mesh runs and the Q1
transmission receipt used by the synthetic decision rule. Transitive
Python imports add their implementation inputs. The long retained-analysis
gate reserves the allocation for its existing independent mesh-scan pool; the
static optimizer checks keep one slot per process.

The final long-case profile qualifies the broad planning and repetition-delay
contracts with four workers. Their existing placement/process and simulation
paths use multiple CPUs and preserve the original assertions. The
[local receipt](../evidence/ci_runtime/planning_pool.json) records walls
123.83 s and 121.34 s, with 209.33 s and 258.94 s of user CPU. Both gates now
reserve the allocation. Their provisional manifest estimates explicitly carry
`timing_origin: local-four-worker-qualification`; the timing refresher removes
that label when a successful hosted primary sample replaces it. The older
635.81-second single-slot sample identifies the original bottleneck and remains
in the qualification receipt rather than representing the new allocation.

## Premerge base cache and the optimized-Python pass

`ci/premerge_gates.py` runs the pr-tier gates measured at 5 s or less, 260
gates at origin/main 5ea77f5, in two trees: the merge of the branch into
main and main itself. Main's half depends only on its commit, the
interpreters and their installed distributions, the PATH tools the gates
run and the environment they read, so its passing gates are cached under
the system temporary directory's `gororoba-quantum/premerge` by a sha256 over
those inputs (`cache_key`). Every later premerge against the same main
commit under the same key runs the merge tree alone plus a `--gates` rerun
of each merge failure the cached passes do not cover. Environment values
enter the key as digests, so a credential in `QISKIT_IBM_TOKEN` never
reaches the cache file. The first premerge against a new main commit pays
for both trees.

Wall time on the build host measures contention as well as work. At a load
average of 65 on 12 CPUs, `import qiskit_ibm_runtime` took 17.6 s of wall
time and 2.2 s of user plus system CPU; the CPU figure is the cost a gate
pays per interpreter it starts.

Each gate runs its command once in normal Python. A second pass under
`python -O` cost as much CPU as the first: on six normal/`-O` pairs
(core-454, core-388, core-268, core-270, core-274, core-275 (a gate since
removed), `GOROROBA_WORKERS=1`) the `-O` half took 26.8 of 53.5 CPU seconds. ruff
`S101` with explicit raises carries the guarantee that pass checked, that no
check depends on `assert`, at lint time.

## Shared bytecode prefix

`-B` stops a gate from writing `.pyc` files and still reads valid ones, so a
`PYTHONPYCACHEPREFIX` filled once by `compileall` over the checkout and the
interpreter's site-packages lets every gate read compiled bytecode. Sixty
pr-tier gates measured at 5 s or less, run through `ci/run_gates.py
--timings` under `taskset -c 0-3` in the CI-pinned Python 3.14.7
environment, summed these gate CPU seconds (user plus system), the warm
prefix's compile cost excluded:

| Order | Without prefix | With warm prefix |
|---|---|---|
| base first | 52.8 | 55.0 |
| prefix first | 59.3 | 82.0 |

The host carried a load average of 14 to 21 during the second pair, so its
magnitudes are noisy, but the prefix raised CPU seconds in both orders. The
prefix moves the cache of every module, site-packages included, away from
the distribution's own `__pycache__`; which cost outweighs the saved
compilation is unmeasured. The gate commands keep
`-B` without a prefix. A CI shard whose summed CPU seconds fall with a warm
prefix, measured against the same shard without one, reopens the change.

## Pull-request workflow

`.github/workflows/pr.yml` runs `sh ci/pr_checks.sh lint|types|tests`; the
audit marker of pyproject.toml separates its pytest selection from the
nightly audit. Measured on PR #414's head (`7f06448`, ubuntu-26.04,
pinned-venv cache hit): `lint` 27 s end to end, Ruff about 1 s; `tests` 59 s
end to end, pytest 555 passed and 2 skipped in 25.3 s, slowest test 4.97 s.
On the build host under `taskset -c 0-3` with the same environment, the same
selection took 12.8 s and the 295 audit-marked tests 648.7 s; mypy over the
five code directories took 35.3 s; a cold `ci/install_pins.sh` into a fresh
Python 3.14.7 venv with `PIP_NO_CACHE_DIR=1` took 31.9 s on the build host's
network. The hosted cold install, and the `types` job, are measured by the
first pr.yml run that misses the cache or carries the job.

## Runner speed, shards and bytecode

Issue 1006 recorded the pytest step taking 3.9 to 8.2 minutes on one label.
Pull request 1007 measured why: four runs of the same suite with the
per-test budget lifted, each beside ci/runner_profile.py, landed on EPYC
9V45 (three) and 9V74 (one) runners, and its slim-checkout run on an EPYC
7763. Summed test time follows the profile's single-copy calibration (the
median of five runs of one fixed workload):

| CPU | Calibration (s) | Summed test time (s) | Pytest wall (s) |
|---|---|---|---|
| AMD EPYC 9V45 | 0.50 to 0.55 | 875 to 1,014 | 242 to 282 |
| AMD EPYC 9V74 | 0.79 | 1,262 | 346 |
| AMD EPYC 7763 | 1.09 | 1,620 | 444 |

The 7763 row comes from the run on a slimmer checkout described below, with
85 tests failing early, so its time is a lower bound. Steal time read 0 on
every runner, so the spread is per-core speed, not a contended host. The
ordinary `tests` job of the same pull request, on a runner it did not
profile, took 483 s and failed one test at 15.7 s against the 15 s bound.
The per-test budget therefore scales by the calibration over 0.55 s, and the
suite runs as two shards, each about half of a run that reached the
8-minute step limit.

Checkout took 193 to 284 s of every job, more than ruff, mypy, the
contract suites or either shard's pytest step on the x64 runners; only the
two arm jobs spent longer in pytest.
Leaving out whole directories (the A5 working tree, the raw live records)
failed 85 tests, since the A5 tests and findings ledger read the relation
files, receipts and `.sha256` digests beside the bulk tables and the
evidence-ledger tests read every live record their SHA256SUMS list. Leaving
out only the bulk file families by name (about 3.3 GB; ci/AGENTS.md,
"Layout and gates") passes the suite, and `lint` and `types` fetch
docs/ and results/ as their Python files alone (93 MB of the 10.3 GB tree).
On pull request 1008 checkout then took (before: run 45528880900 at
e2e4fa954; after: run 45533290585 at 4b9557d, whose macOS leg the next push
cancelled after its checkout; the final head passed every job in run
45534428488):

| Job | Before (s) | After (s) |
|---|---|---|
| lint | 209 | 5 |
| types | 208 | 8 |
| tests (core), tests (scripts) | 260 to 272 | 75 to 78 |
| contracts | 212 | 77 |
| arm (ubuntu-26.04-arm) | 193 | 64 |
| arm (macos-26) | 284 | 93 |

With the shards, the slowest pytest step was 256 s, on an EPYC 7763
(calibration 1.06 s, budget factor 1.92), against the 8-minute limit.

By 2026-12-29 the core shard outgrew that limit on the same processor
model, with 6952 tests in the run that timed out: it took 219 s on an EPYC 9V45 (calibration
0.49 s) and 312 s on an EPYC 9V74 (0.80 s), and on an EPYC 7763 (1.04 s)
it reached 99 percent of its tests 467 s after its workers started, where
the step limit ended it. Progress was linear, with a largest gap of 50 s
between two progress lines. The step limit of the two shards is 12
minutes and the job limit 16. A core shard that nears 10 minutes on that
model is the point to add a third shard.

On the x64 runners one copy per CPU runs 1.6 to 1.9 times slower than a
single copy (four vCPUs on SMT siblings), and the single-copy calibration
still tracks the suite. The arm runners do not slow under load (1.10 s and
1.13 s on ubuntu-26.04-arm, 0.94 s and 0.92 s on macos-26), and their suite
runs as fast as the fastest x64 runner's, so the x64 reference would have
doubled their bound unearned; the arm jobs run no profile and keep their
fixed targets. The profiles, step times and bytecode readings are kept in
[runner_speed_2026-11.json](../evidence/ci_runtime/runner_speed_2026-11.json).

Precompiled bytecode reopens the question of the section above for one
shard: in one job on one runner, tests/scripts took 231.8 s without
repository bytecode, 225.5 s after a 2.1 s `compileall`, and 231.7 s again
with the bytecode removed, so the shard jobs precompile.
