# Brief: a repository producer for the QPU-80 bit-4 idle-phase sweeps, with a CZ conditional-phase competitor fit

## Outcome
Replace the five scratch scripts on ALIENWARE (~/scratch/qpu80-sweep/: qpu80_retained.py, qpu80_core.py, qpu80_lib.py,
qpu80_extend.py, qpu80_wires.py, qpu80_oos.py) with one producer that follows the repository's record rules, add the
competitor model the parent named, and commit the producer, its records, its gate and its README on branch bit4-idle-phase-producer
(worktree ~/worktrees/gororoba-quantum/bit4-idle-phase-producer on the build host, already created from origin/main). Done means:
- `docs/evidence/pathion-kernel-map/bit4-idle-phase/bit4_idle_phase.py` with modes `--out DIR`, `--check DIR` (rebuild and
  compare bytes) and `--self-test` (the controls below, each raising on failure);
- records in that directory written by `--out` on ALIENWARE, float-free JSON (numbers as fixed-decimal strings, as
  docs/archive/reviews/a5-242-redesign/g16_dd_reading.py does), so gate replay needs no runner-image binding;
- a gate entry in ci/gates.json (`--check`, listing the records under "replays"), and the producer named in ci/pr_checks.sh
  checked_files and typed_files (see how g16_dd_reading.py is listed);
- `"$PYTHON" ci/pinned_tool.py ruff format`, `ruff check` and `mypy` clean on the producer; `python3 -m pytest -q
  tests/ci/test_runner_image_records.py` and `python3 ci/seed_provenance.py --check` pass; `scripts/check_markdown_links.py` passes;
- a README.md in that directory: method, controls, every table, the competitor verdict, and limits; link it from
  docs/archive/reviews/a5-242-redesign/noise-sweep/README.md (one sentence: the producer that supersedes the scratch scripts);
- commits pushed to origin bit4-idle-phase-producer. Do not open a pull request; the parent does.

## Science to reproduce and add
Inputs (repository-relative, read from the checkout): results/live/2026-11-30T013833.990255Z/isa.qpy and collect.json (PR 1088
baseline, 8 replica regions), and the group ideals from gororoba_quantum/pathion_complex_kernel_map.py. G16 = lambda_16 - lambda_0
by the Walsh estimator of docs/evidence/pathion-kernel-map/nhat-bias/nhat_spectral.py.
Modes of the records (reproduce the retained values within rounding, read them from
docs/archive/reviews/a5-242-redesign/noise-sweep/out_*/result.json):
1. per-wire quasi-static detuning (Gauss-Hermite) and per-edge static ZZ on the retained compile, with and without XX
   (PadDynamicalDecoupling on all qubits) - the out_wires numbers (q1 -0.217, q3 -0.191, q4 -0.004 at 20 kHz);
2. the extended families D to G (out_extend);
3. the out-of-sample fit: per region, M1 (six wire detunings + edge ZZ + V) and M0 (V only) fitted on ckmap_e1pe26, predicting
   ckmap_e1pie26, ckmap_e1mie26, ckmap_e1pe3, ckmap_e1pie3 (out_oos: twins 8/8, e1pe3 7/8, e1pie3 6/8);
4. NEW, the competitor: M2 = a CZ conditional phase per coupled edge (cp applied at each CZ of that edge) + V, fitted and scored
   exactly as M1, and M3 = M1 + M2 jointly. Report per held-out unit the regions where M2 beats M0, where M1 beats M2, and G16 of
   M2 against hardware. Prediction (parent, written now, before the run): M2 fits e1pe26 as well as M1 but predicts the complex
   twins worse than M1 on at least 5 of 8 regions, because a CZ phase is not refocused by XX and the hardware DD arm reads +0.004.
   Report whether it holds; a refutation is a result.
Drop the fresh-compile path (it used transpiler seed 64202, which no retained record pins); the retained-compile path draws no seed.
Every loop over independent regions or parameter points goes through gororoba_quantum/parallel.py ordered_map, with the work
function at module level and the call under `if __name__ == "__main__":` (spawn start method). No absolute paths in code or records.

## Constraints (owner rules)
- Compute (`--out`, fits) runs on ALIENWARE only ("No jobs on the build host"): push the branch, then on ALIENWARE
  `cd ~/Projects/gororoba-workspace/gororoba-quantum && git fetch origin bit4-idle-phase-producer && git worktree add ~/worktrees/gororoba-quantum/bit4-idle-phase-producer FETCH_HEAD`,
  run there with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 and ~/venvs/gq-max/bin/python, copy the records back (scp) or
  commit them there and push. Lint, type, link and pytest checks are light and may run on the build host. `--check` must pass
  on ALIENWARE.
- No provider job or API read; no new random seed; no force-push; never commit to main; commit only files in the directory above,
  ci/gates.json, ci/pr_checks.sh and the one README link. Delete scratch with trash-put, never rm -rf.
- Spawn no subagents. Budget: two hours of wall time and three distinct approaches; then a stop report with what is committed.

## Report (final message, under 400 words)
First line STATUS: done | blocked. Commits (sha, subject), `--check` and `--self-test` output, lint/type/test results, the
competitor table and verdict against the prediction, and anything not reproduced from the retained records.
