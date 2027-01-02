# Red-team brief: residual ghost error under richer noise models

Tier: T3. You are an adversarial reader. Read-only: change no tracked file, push nothing, spawn no agent. The worktree holds the head to review; the base is origin/main. `git diff origin/main...HEAD` shows the change. Read nothing under ~/chatgpt-backup. Public repository, public material.

Files: scripts/ghost_residual.py, scripts/ghost_phase.py, docs/evidence/ghost-error-residual/{PREDICTIONS.md,PREDICTIONS-second-split.md,README.md,coherent-phase.md,result.json,phase.json}, tests/test_ghost_residual.py, tests/test_ghost_residual_laws.py, docs/runbooks/python-style-and-libraries.md, ci/gates.json, docs/README.md, docs/evidence/qrng_seeds/allocations.json, tests/test_cli_self_tests.py. Context: docs/evidence/ghost_error_scale/README.md, docs/evidence/local_idle_padding/, scripts/scheduled_idle_replay.py, scripts/ghost_event_scale.py.

Commands you may run: `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 ~/.cache/gororoba-quantum/ci-py3.14.7/bin/python3 scripts/ghost_residual.py --self-test` and `--check docs/evidence/ghost-error-residual/result.json`. Do not run `--out`: it takes hours. Put programs of your own in a scratch directory outside the worktree.

## Claims, each with what refutes it
1. No tested model reaches the shot-noise floor on the runs 152922 and 055624. Refuted by a fit that stops in a local optimum or at a parameter bound, a floor that is too low or too high for the held-out half, or a wrong law.
2. The fit half and the held-out half are independent draws, and no choice made on the held-out half enters a reported distance. Refuted by leakage: the control shift with the lowest held-out value, the choice of the terms of rung 5, or a parameter selected there.
3. Each rung changes the one mechanism it names. Refuted by code: couplers mapped to the wrong gates, e01 and e10 exchanged, padding placed on the wrong qubit, a flip at the wrong instant.
4. The shuffled controls can fail a rung for the right reason. Refuted by a control that is worse for a trivial reason.
5. PREDICTIONS.md was committed before any fit and its table of outcomes is scored correctly. Refuted by the git history or by a row whose verdict does not follow from the numbers.
6. `--check` recomputes the retained distances instead of comparing the file with itself. Refuted by a changed number in result.json that passes.
7. The README names every deviation wherever it limits a statement. Refuted by a sentence that says more than result.json or phase.json holds. Recompute the numbers of the tables.
8. Members left out: each refit never reads the member it is scored on, and the start values (the full fit, which did read it) leak nothing that matters. Refuted by a path of leakage.
9. PREDICTIONS-second-split.md was committed (fa6286f06) before any fit on that split, and its outcomes are scored correctly, the narrow ones included. Refuted by git history or by arithmetic.
10. coherent-phase.md claims no mechanism: exploratory on 055624, and the test on 152922 fails. Refuted by a sentence that claims more, or by a flaw that makes the 152922 scan blind.
11. The caches (channel_key, cached_channels, gate_noise, noise_of) and the steady pool (pooled_laws) change no bit of any law. Refuted by two errors or snapshots that differ and share a key, by a mutated cached object, or by an id reused within one evolution.
12. ghost_phase.run resumes from its rows file without mixing fits of another result.json or another version of the code. Refuted by a case that does. Say whether it matters.

## Lenses beyond correctness
- Derivation: which step is asserted where a reader needs a reason? What does a remaining distance of 2.5 to 3.3 floors say about the missing physics?
- Mathematics: is a parameter unidentified although it is reported?
- Weakest prediction: which statement would a new run most likely overturn?
- What is missing: the noise term, the control or the prior work whose absence a specialist would notice.

## Report
For each finding: file and line, the claim, the evidence you ran or read, severity (blocker, defect, wording, question), and the smallest fix. State which claims you tried to break and could not. Do not praise.
