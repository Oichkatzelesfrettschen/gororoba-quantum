# Brief: further read of gororoba-quantum pull request 1252, the identity-stable Cataldo stability verdicts record

Read first: the workspace guide (`AGENTS.md` at the workspace root), then AGENTS.md and ci/AGENTS.md.

Work read-only. Change no file and write your whole report as your reply. Never commit, push, stash, submit to a provider or start a cloud resource, and spawn no subagents. This host takes no computation: run only `ls`, `cat`, `rg`, `sed -n`, `git log`, `git diff`, `git show`, `wc` and `command -v`. Run no Python, no test and no build. Where a computation would settle a point, state it as a request with its exact command and expected cost; the orchestrator runs it on the compute workstation. Hand algebra is welcome.

You are a further reader after two local reviewers (codex and agy, at high). Their findings and dispositions are in the reconciliation named below. Read it so you spend your effort on what they missed: a finding already listed counts only when you show its disposition is wrong, with the file and line that show it.

## Material

- Worktree the worktree, branch cataldo-stability-verdict-record, head 48f4f42f8. The whole change is `git diff origin/main...HEAD` (eleven commits); the last repair is `git diff 773822819..5b9d60231`.
- Prior review: docs/local/reviews/cataldo-stability-verdicts/reconciliation.md (round 1 F1 to F24, round 2 G1 to G15).
- New: scripts/cataldo_stability_verdicts.py, docs/evidence/cataldo-wormhole/stability-verdicts.json, three predictions docs/evidence/cataldo-wormhole/prediction-stability-verdicts*.md (each committed before its held-out run; their bytes stay), tests/scripts/test_cataldo_stability_verdicts.py, docs/archive/reviews/cataldo-stability-verdicts/. Changed: docs/evidence/cataldo-wormhole/README.md, ci/gates.json, docs/notes/topics/flagship-derivations.md, docs/README.md, tests/test_cli_record_checks.py, tests/test_cli_self_tests.py.
- Pinned reference, unchanged: scripts/cataldo_wormhole_stability.py (`_search_row`, `_converged`, `_growing`, `_complex_pairs`, `_overstable`, `_bronnikov_item`).
- Measured on the workstation at f1555e485 and 5b9d60231: native Zen 4, `OPENBLAS_CORETYPE=Haswell`, Intel SDE `-hsw` in podman on Ubuntu 26.04 (glibc 2.43) and 24.04 (glibc 2.39) each wrote sha256 4d968411a0b53bdc00bcbbaf1e6b619510af6bb1b8a971448c515f05b002e8f9; the runner image passes `--check`; ci/run_gates.py passes core-record-check-12 (43.6 s) and core-self-test-11 (45.3 s); 20 unit tests, tests/ci 231 and the links pass.

## Claims (status, support, falsifier)

1. **The record's bytes are a function of the spectra only through decisions that have headroom.** Support: `margin_verdict` runs the 3^8 grid with the verdict and deciding eigenvalue fixed, then `headroom()` requires every compared quantity outside [t/1.1 - drift, 1.1 t + drift] with DRIFT = 1e-9 relative, and every ordering (fastest growing value, pair order by Re sqrt(s^2), `nearest()`) separated by more than 4 * DRIFT * max(1, |target|). Falsifier: a comparison the verdict or a written value depends on that `headroom()` does not check, or a check that reads a quantity the decision never reads and so refuses a stable row.
2. **The decision-aware short-circuit matches classify.** Support: ILL rows stop early; candidate checks run only when classify reads candidates. Falsifier: a branch of `classify` whose inputs `headroom()` skips.
3. **The exact-real treatment is sound.** Support: LAPACK returns exact reals or exact conjugate pairs; collisions are checked only for |Re| > the imag cut 1e-6 and Re at or below the floor; the near-zero real cluster (|s^2| about 1e-9) is left to measurement (G14). Falsifier: a real eigenvalue a decision reads that sits in the unchecked set; a README sentence that claims more than the measured identities for that cluster.
4. **figures() and rounded() publish a string only when every value within EDGE = 1e-8 relative rounds to it.** Falsifier: a value at a power of ten, a negative value or a half-even tie whose neighbour rounds differently yet passes.
5. **Each self-test mutant fails for its named reason, and the unmutated input passes.** Falsifier: a mutant refused for another reason.
6. **The README (Stability verdicts section, tables V, R, H and the identity table), the review record and the gate rows state no more than the record and the measurements support.** Falsifier: a stronger sentence or a differing number.

Report: one section per claim with a verdict (holds, fails, unsettled) and file:line evidence, the smallest fix for each failure, then any other defect, severity first. Name a private fact by category and location, never its value.
