# Adversarial review brief: the stated scope of the docs type gate

You are reviewing a change to a public research repository. Read it to break it. Report findings ranked by
consequence, each with file, line, the input or state that triggers it, and the class of your evidence (computed,
read in source, or hypothesis). Do not report style.

## Rules

- Work in the repository root (a detached git worktree of the reviewed commit). Edit no tracked file, start no subagent,
  open no credential file, make no network request.
- You may run: `git diff origin/main...HEAD`, `git log`, `git ls-files`, `rg`, `cat`, and
  `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 python3 -m pytest -q -p no:cacheprovider tests/ci/test_sources_gate_partition.py`,
  and small read-only Python snippets with that interpreter.

## Dispositions of the first reader's findings (do not repeat a resolved finding unless its fix is wrong)

1. The scope sentence was false for 73 evidence scripts read by neither command: survives, fixed. The scope names
   the gate's two excluded directories, the analysis directory it reads, the scripts read by neither command, and
   that no workflow runs the gate.
2. A script dropped from the gate and absent from the list escaped the tests: survives, fixed.
   `test_the_gate_reads_every_evidence_script_outside_the_two_stated_directories` compares every tracked evidence
   script with the gate's sources.
3. The helpers diverged from mypy and from sh under other command forms: survives in part. The tests refuse an
   equals-form exclude, a short module flag, a configured mypy exclude, an overwritten list, a nested case, a
   single-quoted value and a lane that hands mypy no list. Boundary: dot-directories, stub files and an exclude on
   an explicit file target are not modeled; the tree holds none under docs/evidence.
4. Loose thresholds and no negative controls: survives, fixed. Counts became set comparisons, each stated root
   must hold a script, and `test_the_lane_reader_refuses_forms_it_cannot_read` feeds the reader bad lanes.
5. The scope understated the risk and no document named the key: survives, fixed in the scope text and in
   `ci/layout-and-gates.md`. Boundary: this test file runs nightly and by hand, not in the pull-request jobs.
6. The new test read `ci/gates.json` directly: survives, fixed; `gate_scope` reads through `manifest.gates`.

## Target

`git diff origin/main...HEAD` (two commits): `ci/gates.json` (a `scope` field on the gate `sources-122`) and
`tests/ci/test_sources_gate_partition.py` (helpers `gate_sources`, `types_lane_docs_scripts`, four tests).

## Background

The pull-request check `sh ci/pr_checks.sh types` runs mypy over the code directories and a named list of scripts
under docs/. The gate `sources-122` of `ci/gates.json` runs mypy over every Python file under docs/evidence that its
excludes leave in, with two verifier scripts; it runs on demand and not on a pull request. A script under
docs/evidence that the named list omits is therefore type-checked only when someone runs the gate. The change
states that scope in the gate's own record and adds tests that hold the statement to the two commands.

## Claims, each with its support and what would refute it

1. Every sentence of the `scope` text is true of the two commands as they are in this commit. Support: measured
   805 tracked evidence scripts, 721 read by the gate, 84 outside it (63 under working/, 21 under scratch-runs/
   outside analysis/), 73 read by neither command; 113 listed docs scripts, 15 of them outside the gate. Refuted by a sentence of the scope that the commands contradict, or by a listed script outside
   the gate under a root the scope does not name.
2. `gate_sources()` and `types_lane_docs_scripts()` read the same file sets the two commands read. Refuted by a
   parsing shortcut that diverges from the command (an exclude pattern mypy applies and the helper does not, a
   continuation line, a second list in `ci/pr_checks.sh`, a quoting form).
3. Each of the four tests can fail for the reason its name gives. For each, name a wrong repository state it
   accepts. In particular: would the tests notice a docs/evidence script that the gate's excludes newly drop
   and the lane does not list, so that neither command reads it?
4. The `scope` field is admitted by whatever reads `ci/gates.json` (schema, loader, other tests): no reader
   rejects or silently drops an unknown key.

## Questions

- Does the scope statement name the actual risk plainly (a docs/evidence script outside the list has no type
  check on a pull request), or does it understate it?
- What is missing: a control not run, a statement wider than its evidence?
