# CI and gate guide

This file applies to the pull-request workflow, the gate machinery under ci/,
and the replay and cost rules of the gates. The repository's root
AGENTS.md carries the short form of the code-style commands and the merge
flow; CLAUDE.md loads this file.

## Layout and gates

Read [`layout-and-gates.md`](layout-and-gates.md#layout-and-gates) before changing a workflow, a CI job, a gate, a pin, the sparse checkout or the behavioral suite.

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
