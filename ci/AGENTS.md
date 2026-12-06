# CI and gate guide

This file applies to the pull-request workflow, the gate machinery under ci/,
and the replay and cost rules of the gates. The repository's root
AGENTS.md carries the short form of the code-style commands and the merge
flow; CLAUDE.md loads this file.

## Layout and gates

Every `pr.yml` checkout is blob-filtered and sparse. The jobs that run pytest leave out the A5 bulk files no check
reads, about 3.3 GB under `docs/evidence/a5-exceptional-fibers/`, by these exact name patterns: `sq.txt`,
`nf-d[0-9].txt` and `nf[0-9].txt` with the `.part*` pieces of each, `s[0-9]_nf[0-9].txt`, the W8 N = 16 export
tables `working/exports/*/q[BM]*.txt` with their `.part*` pieces and `working/exports/*/s.txt`, and the Azure archive
parts `working/azure-results/**/*.tgz.part*`. A bulk file outside these patterns (a two-digit `nf-d10.txt`, say) is
fetched until a pattern names it; the relation files, receipts and `.sha256` digests stay, since the A5 tests and
findings ledger read those. `lint` and `types` fetch docs/ and results/ as their Python files
only. Checkout took about 200 s of every job before (pull request 1008). A check that starts reading an excluded file
adds it back to its job's pattern list.

The modules run as scripts from gororoba_quantum/ and form no installable
package; requirements.txt pins the tested runtime and pyproject.toml carries
lint and type-check configuration only.

**Pull requests.** [.github/workflows/pr.yml](../.github/workflows/pr.yml)
runs on every pull-request push, on every push to main (so the merged result is
checked once) and on `workflow_dispatch`, cancels the run a newer pull-request
push replaces, and holds five jobs that call
[ci/pr_checks.sh](pr_checks.sh) with its environment (loader TLS, one thread
per native library, `GOROROBA_PINS_REQUIRED=1`):
- `lint` installs the Ruff pin of ci/requirements-ci.txt and runs `ruff check`
  and `ruff format --check` over ci/, tests/, gororoba_quantum/, scripts/ and
  kaggle_kernel/;
- `types` runs mypy over the same directories from gororoba_quantum/;
- `tests` runs `pytest -n auto --dist loadgroup -m "not audit"` over tests/
  under an 8-minute step timeout and writes the 25 slowest tests to the job
  summary, leaving out tests/gororoba_quantum/test_contract_suites.py; in
  pr.yml it runs as two shards, tests/scripts and the rest (`TEST_SHARD`),
  each after ci/runner_profile.py and a bytecode precompile, and the `tests`
  check passes when both shards pass;
- `contracts` runs that file the same way in parallel with `tests` under a
  5-minute step timeout, so neither pytest step approaches its timeout;
- `arm` runs the `tests` and `contracts` lanes on `ubuntu-26.04-arm`, and
  `arm-macos-shard` runs them on `macos-26` as the two shards of `tests`
  (`TEST_SHARD`, the contract suites in the core shard), each after a bytecode
  precompile, with a 10-minute pytest step and a 6-minute contract-suites step;
  the `arm (macos-26)` check passes when both macOS shards pass.

Pull-request CI answers one question: does the change break the repository's
own Python. Each test it runs builds its input or reads a small fixture and
mocks every provider service. A check of data rather than code (a retained-record
replay, a `sha256sum -c` of committed files, a source-registry or reading-copy
check against the gororoba-documents repositories, a research script run end to
end) is an on-demand gate of [ci/gates.json](gates.json) (On-demand gates
below), since it fails on state the pull request did not change.
tests/providers/ holds the provider-library regressions, run in `tests` like
any other test, so a pull request that bumps a pin in requirements.txt or
ci/requirements-ci.txt runs them under the new versions. ci/provider_surface.py
scans gororoba_quantum/, scripts/ and ci/ at run time through parallel.py, and
test_surface.py resolves every name the code imports from a pinned provider
library (Qiskit, Aer, qiskit-ibm-runtime, samplomatic, Perceval, exqalibur,
mcp); the `FOREIGN` map of ci/provider_surface.py lists each file that
runs under another provider's interpreter and imports a name the pins cannot
resolve, with the reason. One file per library
exercises the calls the code makes against answers fixed by construction (a Bell
pair's support, the Hong-Ou-Mandel zero, a certain readout flip), locally and
without credentials.
The job timeouts are 8 minutes for `lint`, 10 for `types` (its mypy step 4), 12 for `tests` and
`contracts`, 25 for `arm` and each `arm-macos-shard` job, and 2 for the `arm (macos-26)` check.
`types`, `tests`, `contracts` and `arm` restore the pinned venv through
.github/actions/pins-venv, under a cache key that hashes the venv's inputs, and
build it with ci/install_pins.sh on a miss; a push to main saves it where later
pull requests restore it. Branch protection on main requires `lint`, `types`, `tests`, `contracts` and
both `arm` legs (`arm (ubuntu-26.04-arm)`, `arm (macos-26)`) green on the
head, for administrators too, without requiring the branch to
be current with main. A pull request that `GITHUB_TOKEN` opened starts no
`pull_request` workflow, so its author dispatches pr.yml on the branch
(scripts/qd_schedule_tick.sh does so when a schedule finishes); a branch whose
pr.yml predates `workflow_dispatch` gets its checks from merging main into it
and pushing. With the Codex
review loop the checks admit a merge
([Merging](../AGENTS.md#reviews-and-merges)); a local gate run or a premerge
check is never a merge requirement, and no workflow compiles Rocq. Locally,
`sh ci/pr_checks.sh tests tests/path/test_x.py` runs one module under the
hosted environment, and `sh ci/pr_checks.sh tests -m audit tests/path/test_x.py`
runs its audit-marked tests (pytest keeps the last `-m`). Each lane first
resolves its interpreter through `ci/pins.py lane LANE`: an explicit `PYTHON`
runs only when it holds the lane's pins (ruff for lint, every current pin for
types and tests), an unset one takes the host environment, and a drifted one
exits 2 naming the differing pins and the command that runs the lane under
the host environment.

No workflow runs a schedule. The two crons that remain, quandela-schedule.yml
and quandela-record-watch.yml, operate provider jobs and check no gate.
`ci/premerge_gates.py` runs the fast gates of ci/gates.json on the merge of a
branch into main, locally, to catch two branches that merge without a textual
conflict and break a record derived from the whole tree.

The numerical-model gates `core-600`, `core-603`, `core-605`, `core-612`,
`core-616`, `core-619` and `core-620` each select a distinct synthetic pytest
regression in `tests/scripts/test_n21_model_regressions.py`. Gate `core-615`
includes the same tests in the behavioral suite. These tests exercise model
laws, endpoint decisions and prospective geometry using synthetic counts and
parameters. The tests neither read historical run reports nor refit historical
acquisitions; their research-state role is regression rather than replay.

**Code style.** Every Python file a change touches passes, before each push:
- `ruff format --target-version py313` (formatting: 120-column lines from
  pyproject.toml, with the Python 3.13 target the shared modules keep for the
  Quantum Inspire interpreter);
- `ruff check` (lint: pycodestyle, pyflakes, import order, bugbear,
  pyupgrade, and S101, so checks raise explicitly instead of asserting);
- `mypy` (static type checking against the configuration in pyproject.toml):
  on the touched files, and over gororoba_quantum/, scripts/, ci/, tests/ and
  kaggle_kernel/ (from gororoba_quantum/: `mypy . ../scripts ../ci ../tests
  ../kaggle_kernel`) when a change alters a function, class or type
  signature another module imports, since a per-file run never reads the
  unchanged callers.
Run them through `"$PYTHON" ci/pinned_tool.py TOOL ARGS`, which uses the
versions ci/requirements-ci.txt pins. Formatting is only ruff format; mypy
checks types and ruff check catches defects, and neither rewrites code.

[ci/gates.json](gates.json) lists each on-demand gate as one command with its
working directory; [ci/run_gates.py](run_gates.py) runs them on
a thread pool sized to the CPUs and keeps going past failures, so a
red run lists every failing gate. No workflow runs them. A gate's `seconds` is the
estimate that `ci/run_gates.py --max-seconds` and `ci/premerge_gates.py` filter by.
Gate concurrency follows the detected allocation.
Disposable
build trees, task virtual environments, package caches and probes belong in
the system temporary directory, normally `/tmp`, so temporary-file cleanup
can reclaim them. Keep durable code, evidence and documentation in the
repository. Never create task repositories or scratch stores in
`~/.local/share`. Preserve existing shared provider environments and credentials.
[CI runtime analysis](../docs/runbooks/ci-runtime.md) records the timing
denominators and bottlenecks of the CI that preceded this one. Runner-spec logs
record the allocation; the retained runs measured four affinity CPUs and
about 16 GB on ubuntu-latest. CI uses Ubuntu 26.04 and pins
Node 24 action commits. Jobs use Python 3.14.7
with the pins in requirements.txt and ci/requirements-ci.txt (mypy, ruff and
the plotting-only `matplotlib==3.11.2`). A gate that ci/gates.json
tags `"requires": ["qi"]` replays its retained record unless the caller exports
`GOROROBA_QI_REQUIRED=1` with `QI_PYTHON` naming the Quantum Inspire interpreter, which
makes it take its live path or fail
([Quantum Inspire](../docs/notes/quantum_inspire/README.md#binding-rules)). A gate tagged
`"requires": ["gororoba-math"]` reads the Rocq sources of gororoba-math that retained records cite: `ci/run_gates.py`
skips it (exit 77, a `skipped:` line) while `GOROROBA_MATH` is unset and fails it under `GOROROBA_MATH_REQUIRED=1`,
fails it when the checkout is not at the commit of [ci/gororoba_math.pin](gororoba_math.pin) or a cited source differs
from the digest the retained ledgers hold, and runs its command from a shadow root whose `proofs/` holds the cited
sources, so a ledger row `proofs/NAME.v` resolves without a change to the ledger (`gororoba_quantum/math_sources.py`);
a source no record cites is not read. A gate tagged
`"requires": ["singular"]` skips unless Singular 4.4.1 is on PATH (the `passagemath-singular==10.8.13` wheel
installs it into a separate virtual environment; Singular reads stdin even for `--version`, so run it with stdin
from `/dev/null`); `GOROROBA_SINGULAR_REQUIRED=1` turns the skip into a failure. A gate that skips ends its output with a
`skipped:` line and exits 77; `ci/run_gates.py` prints `SKIP`, counts it apart from the passes and lists the
skipped names, and status 77 from a gate without `requires`, without that line, or under the caller's `REQUIRED`
variable is a failure. A run that passes no gate and skips at least one exits 77 itself. `verify.py` checks the
gororoba-open commit named in [ci/open_gororoba.pin](open_gororoba.pin) by hand:
`ci/fetch_open_gororoba.sh` sparse-checks out the paths it is given, and
`scripts/materialize_gororoba_csv.py` rewrites the git-ignored `data/csv`
files from the registry records, whose sha256 pins `verify.py` rechecks. A
pin bump is a reviewed commit. A new contract lands as a test function
under tests/ (Behavioral suite below); a new evidence replay joins the gate
list in ci/gates.json in the same change.
The `lint` and `types` jobs of pr.yml (`sh ci/pr_checks.sh lint|types`) cover
gororoba_quantum/, scripts/, ci/, tests/ and kaggle_kernel/ whole, so a module
there is linted and type-checked without a list edit; a checked file elsewhere
in the tree, such as an evidence replay under results/ or docs/, is named in
that lane's command. They run ruff and mypy through
`ci/pinned_tool.py TOOL ARGS`, which uses the installed tool when it reports
the ci/requirements-ci.txt pin and otherwise runs the pinned release through
uv: ruff through `uv tool run`, mypy layered over `"$PYTHON"`'s
site-packages, so a host mypy run type-checks against that host's packages,
which can hold other releases than CI's pins.

Gate commands invoke `"$PYTHON"`. ci/run_gates.py sets it to its own
interpreter when the environment leaves it unset, and assigns
`GOROROBA_WORKERS=1` to ordinary gates when the caller leaves the cap unset.
An explicit worker cap also bounds gates that request the full allocation. A gate command run outside run_gates.py
needs `PYTHON` exported (`export PYTHON="${PYTHON:-python3}"`): a variable
assigned without `export` expands empty in the child shell, and every gate
then exits 127 in 0.0 s with `/bin/sh: line 1: : command not found`, which
reads as a gate failure.


The runner expands `runtime_contracts.CONTRACT_CASES` into independently sharded
cases. CPU slots cover outer gates and inner process pools together: ordinary
gates reserve one slot, while manifest `"workers": "all"` gates reserve the
detected allocation. Native BLAS, OpenMP, Rayon and Qiskit subprocess defaults
stay at one inside each slot. A producer computes on its platform's native
path, AVX-512 included, and records that path (CPU model, numpy dispatch
targets, OpenBLAS cores, any cap set); a result computed on an Intel chip
replays on the build host under Intel SDE emulating that chip
([docs/PYTHON.md](../docs/PYTHON.md#emulating-another-cpu-with-intel-sde)), and
one computed on an AMD Zen 4 or Zen 5 runner replays on such a CPU. Every
lane, gate, workflow and record writer computes on its CPU's native numeric
path: no script, workflow or ledger sets `OPENBLAS_CORETYPE` or
`NPY_DISABLE_CPU_FEATURES`, and `tests/ci/test_native_numeric_path.py` fails
when one does (owner ruling 2026-11-06,
[native-numeric-replay.md](../docs/design/native-numeric-replay.md)). A
record names the path it was written on, and its byte replay holds on a CPU
that takes the same path; the build host and the AMD EPYC 7763 (Zen 3)
runners select the OpenBLAS Haswell core natively. A runner-image ledger
record is written in the runner's userland through
`"$PYTHON" ci/runner_image_records.py write sh -c '"$PYTHON" PRODUCER ...'`:
it runs `ci/runner_image.sh` (podman) over a snapshot of the tree, which no
host process writes, then copies back and receipts each file the command
wrote there. `ci/runner_image_records.json` binds the record to that
image and its arithmetic pins (`ARITHMETIC_PINS`: numpy, scipy, sympy,
python-flint, the Qiskit and Perceval stacks and the other packages a replayed
producer imports; a lint, type or test tool pin leaves the digest in place)
through `ci/runner_image_records.py add`, which refuses bytes without a
receipt, and gate core-635 checks the ledger. A gate whose record has a written derivation
names it in an optional `"derivation"` field, `PATH.md#anchor`; the pr test `tests/ci/test_gate_derivations.py`
requires the section to exist and the index `docs/notes/topics/flagship-derivations.md` to list the gates that point
at it. A gate that
byte-compares a retained record lists it under `"replays"` in its entry of ci/gates.json,
and the unmarked pr test `test_every_replayed_record_is_declared_bound_float_free_or_exempt`
requires each listed record (each file of a listed directory) to be bound in
the ledger, float-free JSON, or covered by a reason under the ledger's
`exempt` map, and each bound record to be listed by some gate;
`ci/replay_check.py`, `| cmp -` and `--out` beside `--check` or `--replay`
must be listed.
`ci/replay_check.py` compares such a record with a fresh run bit for bit,
skipping only the paths that name the analyzer (core-613, core-617).
Only an AVX-512 CPU exercises the dispatch cap, and GitHub assigns runner CPUs
of both kinds, so a replay gate that differs in the last bit on an AVX-512
runner is re-run by hand on an `avx512f` CPU.
A gate whose command ends in `ci/replay_check.py RETAINED --skip .tools.singular`
compares a Singular producer's record without the version banner, whose build
date differs between the distribution binary and the wheel binary; the
gate's `GOROROBA_SINGULAR_REQUIRED=1` branch asserts the 4.4.1 version tuple.
The library inventory `docs/state/hypercomplex-libraries` (documented in
the central Python guide [docs/PYTHON.md](../docs/PYTHON.md)) retains authored
roles, declared pins, source digests and the host-observed import-root
mapping; the importing files and unresolved roots of each distribution are
computed from `git ls-files` and each file's AST at check time
(`current_imports`), so an import of an already mapped root regenerates
nothing. An import of a root the mapping lacks fails the unmarked test
`test_retained_inventory_maps_every_tracked_import_root` and core-630 until
`GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON"
scripts/hypercomplex_libraries.py --out docs/state/hypercomplex-libraries`
runs under the pinned CI venv extended with the new distribution (the
regeneration keeps every retained mapping and host version). A change to a
role, a declared pin or a hashed source regenerates it the same way.
`parallel.default_threads()` and `workers()`
share the affinity/quota-bounded `GOROROBA_WORKERS` cap. Spawned pool children
receive one slot through a child-only initializer, so nested maps and simulator
defaults stay within the outer allocation. Timings retain wall time, user/system CPU time,
peak RSS and allocated workers. Ruff formats shared code for Python 3.13.

Current contracts use Qiskit 2.6.1. Gates marked `"runtime": "qiskit-2.5"`
recompile retained historical evidence under an interpreter holding every pin
of `ci/requirements-replay.txt`: `ci/run_gates.py --replay-python PATH` (also
accepted by `ci/premerge_gates.py`), else `REPLAY_PYTHON`, verified against
those pins in a `-I` subprocess. With neither, the running interpreter serves
when it holds every pin, then the host environment below. Current-runtime
gates take an explicit `$PYTHON` as named, else the running interpreter when
it holds every pin of requirements.txt and ci/requirements-ci.txt, else the
host environment. Every premerge run refuses an
explicit `$PYTHON` that differs from those pins, since a verdict under another
runtime says nothing about the pinned one. The runner prints each
choice before the first gate, and a selection with an unresolved runtime runs
no gate and exits 2 naming the differing versions; premerge refuses the same
way with exit 2, since such gates fail on both trees and read as shared
failures that hide a gate the branch breaks. Premerge otherwise exits 0 when
every gate passes on the merge, 1 when the merge introduces a failure and 3
when every failure also fails on the base.

**Host environments.** A system interpreter drifts from the pins as the host
upgrades packages, so local runs use `sh ci/build_host_envs.sh`, which builds
`ci-py3.14.7` (requirements.txt and ci/requirements-ci.txt) and
`replay-py3.14.7` (ci/requirements-replay.txt) under
`${XDG_CACHE_HOME:-~/.cache}/gororoba-quantum/` on the Python of the pins-venv
action's setup-python step, through ci/install_pins.sh as CI does. `pins.HOST_ENVS`
names them, and a rerun repairs a venv whose packages drifted. A rebuild
holds `host-envs.lock` beside them exclusively, while `ci/pr_checks.sh` and
`ci/run_gates.py` hold it shared (`pins.hold_host_envs`), so a rebuild waits
for running checks and never swaps packages under a verdict.
`GOROROBA_PINS_REQUIRED=1`, which ci/pr_checks.sh sets, turns every version
fallback into a failure: the replay interpreter must be named, ruff and mypy
must be installed at their pins, and `ibm_runtime_options_inventory.py
--check` (core-533) must find the probe versions its inventory records.
Without it that check replays the retained inventory (canonical form,
backend schema, note blocks) and names the differing versions
(`ci/pins.py`, tests/ci/test_pins.py).
Before Python starts, CI and Kaggle reserve 4096 optional static TLS bytes with
`GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096`, required by the combined
Qiskit Rust and Aer OpenMP extensions. Local shells use the same startup setting.

Every CPU-bound loop over independent items (embedding scores in replica
placement, operator checks, registry parsing, exact certificates, synthesis
searches) runs through parallel.py, an order-preserving process pool started
with spawn on every platform, so a parallel run returns exactly what the
serial loop returns; a serial loop over such items is a defect review
rejects. Items that share a seeded generator draw every item's inputs first,
in the generator's order, and then map, so pooled and serial runs write the
same bytes. The worker count comes from the host the process runs on:
`parallel.available_cpus()` takes the scheduler affinity mask bounded by the
CPU quota of the process's cgroup and every ancestor, so the build host, a
CI runner and a Kaggle kernel each use every CPU they grant.
`GOROROBA_WORKERS=N` caps the worker count and `GOROROBA_WORKERS=1` runs
serially; the default (`parallel.default_threads()`) also sets
`--simulation-threads`. A search too long for one host shards by item range
across Kaggle CPU sessions (five run concurrently), each running the same
pool, and merges the shard records in index order. Aer runs batch
every replica of a choice in one call and parallelize experiments itself.
`ci/run_gates.py --device GPU` exports `GOROROBA_AER_DEVICE=GPU` to every
gate, so a local run computes the simulation replays on the GPU while CI's
runners keep the CPU; a gate that passes locally and fails on CI exposes a
device-dependent result. Contracts that compare seeded shot counts keep
Aer's CPU sampler, whose counts their records retain.

A classical estimator evaluated over many synthetic replicates (a null
calibration, a parametric or resampling bootstrap) is batched across
replicates with numpy before it is pooled or sharded: one call fits a block
of replicates, and parallel.py maps the blocks. The scalar form stays as the
reference that analyses call, and a gate proves that the batched path
returns the reference's bits on the record's own streams and on adversarial
inputs. The bits agree when the batched code keeps the scalar arithmetic
order, repeats builtin `sum()`'s Neumaier compensation, and sends every
replicate-dependent `exp` and `** 2` through `math.exp` and `math.pow`;
[vectorized-fits.md](../docs/runbooks/vectorized-fits.md) gives the
rules, the equivalence gates and the measured speedup.

A change to live_run.py or experiments.py also gets a dry run,
`"$PYTHON" live_run.py --out ../results/live`, whose audit record lands under
results/live/.

The matched diagnostic families and statistical design contracts are documented
in [QPU_OPTIMIZATION.md](../gororoba_quantum/QPU_OPTIMIZATION.md). Their local
gates exercise exact labeled laws, bounded inference, fake-backend layouts,
aggregate budgets, and negative dry-run records; hardware claims require
separately approved results.

The independently admitted packed ripple and rank-sector families are described
in [PACKED_ALGEBRA.md](../gororoba_quantum/PACKED_ALGEBRA.md). `--native-dry-run`
calls Runtime with `dry_run=True` and retains mock timing in a separate sidecar.
Mock outcomes never enter scientific analysis or measured visualizations.

The measured folded-job figure uses `results/ripple/folded-job-review.json`.
After changing its renderer, run `"$PYTHON" scripts/render_folded_job_review.py
--png results/ripple/folded-job-review.png --check` from the root. Independent
raw replay uses `"$PYTHON" scripts/review_folded_jobs.py --run-dir "$FOLDED_RUN"
--check`, with `FOLDED_RUN` pointing to the retained archive in hardware
[evidence PR #37](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/pull/37).
The raw archive remains owned by that evidence change.

The N=21 target-flip certificate and the other generated Rocq sources belong to gororoba-math: the generator of each
sits in its `ci/quantum-sources/`, and `GOROROBA_QUANTUM=PATH sh ci/check_quantum_sources.sh` there renders them from
this checkout again and compares the result with the tracked file. `gororoba_quantum/target_flip_certificate.py` keeps
its bytes here, which retained records bind. The certificate proves finite Boolean permutation action. Operator checks
in modular_arithmetic.py establish Qiskit phase and clean-workspace behavior.

The compile and kernel check of a retained bundle (`docs/evidence/formal_certificates/replay_rocq.sh` and the others)
run on demand through `sh ci/replay_quantum_bundles.sh` of gororoba-math, under the toolchain the bundle's
`toolchain.txt` pins, Rocq 9.3.0 on OCaml 5.5.1. A replay compiles in temporary storage, treats
warnings as errors, kernel-checks, and compares raw assumptions. The
[bundle](../docs/evidence/formal_certificates/README.md) distinguishes
real foundations, deterministic interval premises and unproved coverage.

The recovered wide-control acquisition uses
`scripts/review_wide_control_job.py --check` and `--self-test`.
`scripts/reconcile_qpu_inventory.py --check`
binds the complete recorded service inventory to every raw job archive,
each failed job's settled charge to the collection that records its
unavailable result (runs submitted after the observation are listed as
awaiting it, `docs/notes/ibm_quantum/account-access.md`), and
the account's consumed seconds to the final charges of the jobs that ran
inside its rolling usage period; its synthetic contract rejects
missing/duplicate jobs, altered denominators, off-window chronology and raw
corruption. `scripts/inventory_retained_runs.py` requires every job id a
runner record or retention file names to belong to that inventory, and
mock and local artifacts to declare no QPU execution. These replays and
measured extraction/render checks join `ci/gates.json`.

Changes to the C881 proof sources or receipts also run the pinned Rocq
procedure in `docs/evidence/c881_exhaustive/README.md`. The CI receipt
check verifies retained hashes. No workflow compiles Rocq: the retained bundles replay on demand through
`ci/replay_quantum_bundles.sh` of gororoba-math. `ci/gororoba_math.pin`, `ci/fetch_gororoba_math.sh` and
`gororoba_quantum/math_sources.py` verify the sources that the retained ledgers and the claim registry cite, each
against its recorded sha256; an unresolved checkout, a checkout off the pin and a differing digest fail the check. A
test that reads a gororoba-math source (`tests/gororoba_quantum/test_cd_tower_ring_witness.py` is the one that does)
carries `audit` and takes the `math_source` fixture of tests/conftest.py, since the pull-request suite reaches no other
repository.

**Behavioral suite.** tests/ holds one pytest suite with two selections.
`pr.yml` runs every test the `audit` marker (pyproject.toml) leaves
unmarked, so a new test needs no gate entry, timing entry or group and runs
on every pull request. The rules that keep that run small:
- A bug fix adds a focused unmarked test that fails before the fix.
- A pull-request test builds its input in the test or reads it from
  tests/**/data/ or a retained file it checks in at most 3 s of CPU on the
  build host (the hosted runner takes about twice that against the bound
  below). A test that replays a retained record end to end, reads a large
  retained bundle, runs the gate machinery over the whole manifest, or takes
  more than 3 s on the build host carries `audit`, on the function or on the
  module through `pytestmark = pytest.mark.audit`, and runs through the
  on-demand gate core-615. Provider clients are mocked; no pull-request
  test reaches the network.
- tests/conftest.py targets `CALL_BUDGET_SECONDS` (10 s) for the call phase
  of an unmarked test and fails it past `CALL_BUDGET_TOLERANCE` (1.5) times
  that target, so hosted-runner jitter around 10 s passes;
  `GOROROBA_TEST_CALL_SECONDS` replaces the target on a contended host and 0
  lifts the bound. In the x64 CI jobs (the test shards and `contracts`)
  the target scales by the runner's speed factor
  (ci/runner_profile.py: its calibration over the 0.55 s of the reference
  runner, never below 1), since runners of one label differ by up to twice;
  the factor multiplies whichever target applies, a
  `GOROROBA_TEST_CALL_SECONDS` one included. The profile step writes
  `GOROROBA_RUNNER_CALIBRATION_SECONDS`; a non-positive or malformed value
  stops collection, and a local run leaves it unset. The arm jobs run no
  profile: their cores do not slow under load as the x64 runners' SMT
  siblings do, so the x64 reference would loosen their bound unearned. An exhaustive or slow check carries `audit` and gets a small unmarked
  counterpart that tests the same rule on a small input.
- Setup that several tests share is a `scope="module"` or `"session"`
  fixture. Each xdist worker builds its own copy, and `--dist loadgroup`
  places tests in any order, so a shared fixture returns immutable data or a
  fresh copy per test.
- Cases that differ in kind are `pytest.mark.parametrize` rows of one test;
  a numeric sweep belongs in an audit test.
- The job summary lists the 25 slowest tests. Hosted pytest time at about
  2 minutes is the point to shrink or mark tests, well inside the 8-minute
  step timeout; the PR job adds no coverage or other plugin.
The behavioral-suite gates select by path and ignore the marker, so they run
every marked test they name; like every gate of ci/gates.json they run on demand.
Gate core-615 runs
`pytest -n auto --dist loadgroup` over tests/ in one process pool, so each worker
imports the repository modules once, and with no `-m` filter it is the one runner of
the audit-marked nodes that no other gate names; issue #291 carries the migration
plan and its falsifier, a planted mutant per moved contract. core-615 ignores the
paths its sibling gates `core-behavior-NN` run, each a list of test modules or
directories;
tests/ci/test_behavioral_gates.py requires every ignored path on exactly one
sibling and no module on two gates, so a new test module runs on core-615
until a measurement moves it. tests/test_cli_self_tests.py and
tests/test_cli_record_checks.py call scripts' `--self-test` and `--check`
modes in process through each script's `main`, in groups that gates
`core-self-test-NN` and `core-record-check-NN` run one each (tests/ci/test_self_test_gates.py); a check a research-state claim cites, or
whose gate name a script or retained file carries, or whose gate declares a
`runtime` or `requires`, keeps its own gate. tests/gororoba_quantum/test_contract_suites.py
runs the `gororoba_quantum/*_contracts.py` self-test suites in process, one case per independently runnable
check and per `runtime_contracts.CONTRACT_CASES` entry, each within the 3 s bound above (a hosted run measured
these cases at about 3.3 times the build host's time); a check function takes its
size as a keyword argument whose default is the gate's full size, and a part that fits no budget stays on its
gate, listed with its measured time in the file's `ON_DEMAND` tables. A test exercises a contract on a small
fixed input and fails by an explicit raise. Plugin autoload is off (pyproject.toml), so
only the pinned xdist plugin loads, and a run writes nothing inside the
checkout. tests/conftest.py sizes the pool by `parallel.workers()` and runs
each test process in one slot. A test module imports a ci/ module by bare
name; a moved `--self-test` body leaves the module's CLI. A unittest suite
that lives beside the code it checks joins `SUITES` in
tests/test_unittest_suites.py, which runs it in place with its own directory
on sys.path, and its single-script gate leaves ci/gates.json unless a claim in
docs/state/research_state.json cites that gate. The suite starts git
and child interpreters.
tests/test_evidence_ledgers.py checks each retained `SHA256SUMS`-style ledger a `sha256sum -c` gate once
checked, one test id per ledger, resolving names against the gate's working directory as sha256sum does; a
ledger whose gate a research-state claim cites keeps that gate and is also a row of the test, and
the test requires every remaining single-ledger `sha256sum -c` gate to be a row. Each
ledger row runs in the pull-request suite, and an unmarked counterpart checks the
ledger rule on a bundle it builds.

**Gate cost.**
- Measure a gate's cost in CPU seconds. The runner records user and system
  time beside wall time; wall time on a shared host grows with the host's
  load, and parallel code only divides the CPUs it is granted, so a gate
  that reads slow at a load above the CPU count is contended. Read its CPU
  seconds before tuning it.
- Spend CPU only on results that can change. `ci/premerge_gates.py` caches
  the base tree's passing gates under
  the system temporary directory's `gororoba-quantum/premerge`, keyed by the
  base commit, `--max-seconds`, each interpreter's real path, version and
  installed distributions, and every `GOROROBA_`, `QI_`, `OQ_`, `QD_`,
  `QISKIT_`, `PYTHON`, thread-count and `GLIBC_TUNABLES` variable. A flock
  serializes runs over one key, so concurrent sessions share one base run.
  Failures stay out of the cache: a merge failure absent from the cached
  passes reruns on the base through `ci/run_gates.py --gates`, so a failure
  under load never becomes a standing shared failure. `--no-cache` runs the
  base every time.
- Check with an explicit raise, never `assert`. `python -O` strips every
  assert, and ruff `S101` (pyproject.toml) rejects one at lint time, so each
  check holds in every interpreter mode and each gate runs its command once.
  The files whose bytes retained evidence pins keep their asserts under
  per-file ignores.

## On-demand gates

[ci/gates.json](gates.json) holds the checks of data rather than code: the
entries that reproduce a retained record byte for byte (the `ci/replay_check.py`,
`--check`, `--replay` and `cmp` gates), the `sha256sum -c` source and evidence
ledgers, the source-registry and reading-copy checks against the
gororoba-documents repositories, the research scripts' `--self-test` runs, the
pytest wrappers that batch them (`core-self-test-NN`, `core-record-check-NN`)
and the behavioral suite without its marker filter (`core-615`).
[ci/manifest.py](manifest.py) is the only reader of the file; a claim of
docs/state/research_state.json cites a gate by its id. No workflow runs
ci/gates.json. Run it after a numpy, qiskit, Singular or interpreter pin
changes, when a producer script or its input changes, and after a source or
the documents repositories move: `sh ci/pr_checks.sh gates [--gates NAME,...]`.
A replay of a record that the runner-image ledger binds runs inside the
runner image (`ci/runner_image.sh`, podman) for a record that the runner-image
ledger binds, because those records are tied to the image's libm and Python
build. A replay sets the thread counts its record names and runs on the
machine whose CPU the record's platform matches:
- a record with no AVX-512 dispatch whose OpenBLAS core is Haswell, which
  includes every record written before 2026-11-06 under the former CI caps and
  every record from an AMD EPYC 7763 (Zen 3) runner, replays on the AVX2 build
  host, the reference machine. A forced kernel is no remedy for another CPU:
  measured with numpy 2.5.4 (OpenBLAS 0.3.34), the forced Haswell kernel
  segfaults in dgemm on the AMD EPYC 9V74 (Zen 4) runners for a 576 x 256 or
  2000 x 300 product;
- a record from an AMD Zen 4 or Zen 5 runner with AVX-512 dispatch replays on
  a Zen 4 CPU (numpy's AVX-512 dispatch groups resolve the same on both) whose
  detected OpenBLAS core equals the record's; a CPU with another core is a
  different identity, which the design's bounded comparison covers;
- a record from an Intel server replays on a Zen 4 CPU when the record's
  dispatch groups are ones Zen 4 has, and under Intel SDE (`sde64 -icx` or `-spr
  -follow_subprocess`) otherwise and always for the FP16 group; SDE emulates the
  chip at about 3x slowdown, so it answers a single question and never the
  whole set.
A producer records the platform it computed on (CPU model, numpy dispatch
targets, OpenBLAS cores), and the routing keys on that record, not on the
vendor alone.

## Pre-commit hooks

`.pre-commit-config.yaml` lists the hooks. Install them once per clone with `pre-commit install --allow-missing-config`:
the hook lives in `.git/hooks` and every worktree shares it, including a branch cut before the config existed.
trufflehog finds credentials and never paths, so `ci/local_path_guard.py` carries the rule that personal home-directory
paths and the Claude scratch root stay out of commits. The unmarked test `tests/ci/test_local_path_guard.py` runs the
same guard over the tracked source text, so a clone without the hooks meets it at the pull request.

## Code style tools

Every Python file a change touches passes, before each push, through
`"$PYTHON" ci/pinned_tool.py TOOL ARGS` (the versions of
ci/requirements-ci.txt):
- `ruff format --target-version py313` (120-column lines from pyproject.toml;
  the Python 3.13 target is the Quantum Inspire interpreter's);
- `ruff check` (pycodestyle, pyflakes, import order, bugbear, pyupgrade, S101);
- `mypy` on the touched files, and over gororoba_quantum/, scripts/, ci/,
  tests/ and kaggle_kernel/ (from gororoba_quantum/: `mypy . ../scripts ../ci
  ../tests ../kaggle_kernel`) when a change alters a signature another module
  imports.

A gate command run outside ci/run_gates.py needs `PYTHON` exported
(`export PYTHON="${PYTHON:-python3}"`); an unexported assignment expands empty
and every gate exits 127 in 0.0 s.

## Seed ledger

`ci/seed_provenance.py` requires every integer seed
literal in the code directories and in every git-tracked Python file under
docs/ to be a row of ci/reproduction_seeds.json, which only shrinks against
main, or an entry of docs/evidence/qrng_seeds/allocations.json naming a
registered source's draw that no case manifest owns and the index holding that
value. A `range(...)` assigned to a seeds-named name, bare or wrapped in `tuple`,
`list`, `reversed` or `sorted` without keywords, counts each of its values when its arguments are
integers the scan resolves. So does a `for` loop or comprehension whose
seed-named target, bare, the second element of a tuple target over a
positional `enumerate`, or an element of a tuple target over a keyword-free
`zip` whose every argument is such a range (counted to the
shortest), takes one, and a `map`/`ordered_map` of one, as the second
positional argument, into a top-level function bound once whose first
parameter has a seed name. A bound resolves from an integer literal or a module
integer constant with one binding in the whole module. A range whose arguments
are literals and names, one of them a name an integer literal binds (by
assignment, by unpacking a literal tuple or by a walrus) that is not such a
constant (bound again anywhere, by a parameter, a branch or a
`match` capture included, or bound inside a function), fails the scan; a bound
computed at run time, a bare parameter's included, stays outside it. A unit-step
`range(start, NAME)` whose `NAME` is such a constant is keyed in
ci/reproduction_seeds.json by one constant row with exactly the fields
`path`, `name`, `constant` (`NAME`, equal to `stop`), `start`, `stop` and
`count` (its occurrences), one row per (`path`, `name`, `constant`); a stepped
range keeps one row per value, and a constant row's values never move to value
rows. A tracked file
that takes a draw value the literal scan cannot key (a helper alias, a mapping) gets a `reserved` row there instead. A seed a CLI takes
at run time goes through `qrng_seeds.add_seed_argument`, which accepts
`qrng:<draw>#<index>`, the flag's default or `repro:<integer>` and refuses any
other integer; the run record's `seed_source` names the spelling, and the
change that retains a qrng-seeded run adds its ledger row with
`"$PYTHON" ci/seed_provenance.py --add-runtime`. The seed sources and their
draw rules are in [docs/notes/qrng/README.md](../docs/notes/qrng/README.md).
The `tests` check accounts the literals over eight shards and admits the
allocation, owned and reserved rows on every pull request. The checks that read
the retained tree under results/ (5.27 GB) carry `audit` and run in gate
`core-behavior-01` and through `"$PYTHON" ci/seed_provenance.py --check` and
`--runtime`: that no case manifest owns a ledger row's draw, and that the
runtime ledger matches the retained qrng references. A change that retains a
qrng-seeded run without its `--add-runtime` row therefore passes the `tests`
check and fails that gate.
