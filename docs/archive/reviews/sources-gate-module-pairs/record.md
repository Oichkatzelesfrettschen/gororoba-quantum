# Sources gate module pairs and the REBOUND skip

The T3 brief challenges five claims about two repairs of tests that
fail in the scheduled run. The partition test of the sources gate fails
on three module names and passes after the change. Every source of the
gate stays checked exactly once. The change adds no mypy error. No pin
reads the command of the gate. The orbit state test skips where
astronomy REBOUND is absent and runs where it is installed.

## First independent pass

Gemini Neon high reads 898732d51, which moves two TESS directories into
a process of their own. Its worktree remains clean. It confirms the
three collisions on `origin/main`, the partition, and that no tracked
file pins the command or its digest. Under the pinned CI environment
the gate passes whole; under a host interpreter with other stubs the
main process reports 20 errors in 4 files, none in a moved file, which
the duplicate-module stop had hidden. The disposition refers to
8198e2097.

| Finding | Disposition and evidence |
|---|---|
| F1, the probe `import rebound` can import the `rebound.py` of `gororoba_quantum` when that directory is on `PYTHONPATH`, and a package that fails to load reads as absent | Fixed. The probe drops that directory from its path, exits 77 on an absent package or one without `Simulation`, and the test fails on any other status. Five cases measured: absent (skip), absent with the directory on the path (skip), installed 4.6.0 (pass), installed with the directory on the path (pass), a package that raises on import (fail). |

## Second independent pass

DeepSeek V4.1 Flash high reads 8198e2097 and confirms claims 1, 2, 4
and 5. The disposition refers to 9f66315ea.

| Finding | Disposition and evidence |
|---|---|
| S1, the moved directories import modules of other directories (`sky`, `detector`, `blind_s19_ccd4_astrometry`), and `survey-transfer/bench.py` imports `signs` from a moved one; across processes mypy reads such an import as `Any`, so the split removed checking | Fixed. The change moves three single files in place of two directories: `pathion-kernel-map/census.py`, `cawagas-2004-checks/check.py` and `tess-tglc-star-model/sky-anchors/imports.py`. An import scan of the tracked evidence scripts shows that each imports no evidence module, and that no source of the main process imports one of them. |

## Advisor ruling

The Advisor rules last, on 9f66315ea, and accepts the three-file split
and the probe. It asks that the record name each test of `tests/ci`
that fails on `origin/main`, and that the pinned run be repeated on the
final head. Three fail there and on this head alike, and none reads a
changed file: the runner-image declaration of 14 replayed records, and
shards 2 and 6 of the seed-provenance test, where shard 2 names one
seed literal of a TESS test that entered after the last scheduled run.
No outside reader reads the three-file split before the hosted round.

## Validation

- `tests/ci/test_sources_gate_partition.py`: 17 passed; on
  `origin/main` the module-name test fails on census, check and
  imports.
- `sh ci/pr_checks.sh gates --gates sources-122`: 1 passed.
- `python3 scripts/plan_tracker.py check`: exit 0.
- `tests/test_tess_po175_sector.py`: 17 passed, 1 skipped without
  REBOUND; the state test passes with REBOUND 4.6.0.
- `sh ci/pr_checks.sh tests tests/ci`: 241 passed, 3 failed, the three
  named above.
- The whole suite: not run locally.
