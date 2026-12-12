# Brief: identity-stable record of the Cataldo stability search (gororoba-quantum, branch cataldo-stability-verdict-record)

Read first: the workspace guide (`AGENTS.md` at the workspace root), then in the workspace reference (`workspace/reference.md` in gororoba-infrastructure) the sections "Reviews and merges detail" and "Comments, commits and pull-request detail", then AGENTS.md and ci/AGENTS.md. The user-level voice rules are in the user-level guide ("Voice").

Work read-only. Change no file except your report. Never commit, push, stash, submit to a provider or start a cloud resource, and spawn no subagents. This host takes no computation: run only `ls`, `cat`, `rg`, `sed -n`, `git log`, `git diff`, `git show`, `wc` and `command -v`. Run no Python, no test and no build. Where a computation would settle a point, state it as a request with its exact command and expected cost; the orchestrator runs it on the compute workstation. Hand algebra in the report is welcome.

## Material

- Worktree the worktree, branch cataldo-stability-verdict-record, head f7be55137, four commits over origin/main: `git diff origin/main...HEAD`, `git log --format=fuller origin/main..HEAD`.
- New: scripts/cataldo_stability_verdicts.py, docs/evidence/cataldo-wormhole/stability-verdicts.json, docs/evidence/cataldo-wormhole/prediction-stability-verdicts.md (commit 63072ce89, made before the held-out run; its bytes must stay), tests/scripts/test_cataldo_stability_verdicts.py.
- Changed: docs/evidence/cataldo-wormhole/README.md, ci/gates.json, tests/test_cli_record_checks.py, tests/test_cli_self_tests.py.
- Pinned producer, which keeps its bytes (sha256 5677bc2f, pinned by a plan receipt): scripts/cataldo_wormhole_stability.py. Its `_search_row`, `_converged`, `_growing`, `_complex_pairs`, `_overstable`, `_bronnikov_item`, `_control_item`, `chebyshev_cross_check` and `validate` are the reference.
- Measured on the compute workstation (x86-64 Zen 4, CPython 3.14.7, NumPy 2.5.4, SciPy 1.18.1):
  - native OpenBLAS core SkylakeX, `OPENBLAS_CORETYPE=Haswell`, and Intel SDE 10.13.1 `-hsw` in podman (numpy dispatch up to X86_V3, OpenBLAS Haswell) all wrote sha256 8fa49bae91270835ebb06eff8952d57ac60b6cab81fab0de5c2d7fadb8c6eac9;
  - `--check` passes in the runner image (`ci/runner_image.sh`, X86_V4, SkylakeX);
  - self-test PASS, under `-O` too; group 12 in 39 s, group 11 in 40 s; tests/ci 231 passed; `ci/runner_image_records.py check` exit 0.
- The pool row this answers asks for a record that holds the verdicts and the converged eigenvalues to a stated tolerance, leaves out or bounds the rounding-level maxima and the candidate counts, replays byte for byte natively and under SDE `-hsw`, is bound in the runner-image ledger, and has a replay gate.

## Claims (status, support, falsifier)

1. **classify() transcribes the pinned decision.** Support: `agree()` requires equality with the pinned verdict on every row. Falsifier: an input on which classify and `_search_row` disagree, or a branch order that differs (ill-posed first, growing agreement, positive Re, pair match, count, none, disagree).
2. **The verdict margin makes a verdict identity-stable.** Support: each of seven thresholds is multiplied and divided by 1.1 alone. Falsifier: a threshold that decides a verdict and is not perturbed (for example the imaginary-part test inside the growing branch, `_converged` used in two places, the 2*tol factor), or a combined perturbation that one-at-a-time misses on a recorded row.
3. **figures() is identity-stable.** Support: the adaptive figure count is guarded at every count from 1 to 4. Falsifier: a pair of identities whose values pass the guard yet give different strings. Also check the edge computation with Decimal quantize, and whether exponent handling (`adjusted()`) is right for values near powers of ten and for negative values.
4. **The record carries the pinned claims.** Support: `validate` mirrors the pinned `validate` on strings. Falsifier: a pinned claim dropped without a stated reason (shooting is out of scope by design), or a validate check that compares a value with itself.
5. **The runner-image clause is met by the float-free rule.** Support: ci/runner_image_records.py admits float-free JSON. Falsifier: a reading of that module or of ci/AGENTS.md that still requires binding.
6. **The prediction precedes the test, and the deviations are stated.** Support: commit 63072ce89 precedes the SDE run, and the README names the glibc 2.43 userland against the predicted 2.39. Falsifier: a prediction element written after its result, or a deviation left out.
7. **Repository rules.** CPU-bound independent loops go through parallel.py, tests use no `assert`, no local paths or hosts appear in tracked files, and the bronnikov_item parity loop and its perturbation loop are allowed or not.
8. **Self-test mutants can fail.** Falsifier: a mutant that passes for the wrong reason, or a positive control that cannot fail.

Report: a verdict table (holds, fails, unsettled) per claim, evidence with file:line, the smallest fix for each failure, and other defects by severity. Spend your effort on 2, 3 and 1.
