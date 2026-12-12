# Brief: further read of gororoba-quantum pull request 1251, the Cataldo throat-response record (E5 stiffness on the slope closure, E6 matched shells)

Read first: the workspace guide (`AGENTS.md` at the workspace root), then AGENTS.md and ci/AGENTS.md.

Work read-only. Change no file and write your whole report as your reply. Never commit, push, stash, submit to a provider or start a cloud resource, and spawn no subagents. This host takes no computation: run only `ls`, `cat`, `rg`, `sed -n`, `git log`, `git diff`, `git show`, `wc` and `command -v`. Run no Python, no test and no build. Where a computation would settle a point, state it as a request with its exact command and expected cost; the orchestrator runs it on the compute workstation. Hand algebra is welcome.

You are a further reader after two local reviewers (codex and agy, at high). Their findings and dispositions are in the reconciliation named below. Read it so you spend your effort on what they missed: a finding already listed counts only when you show its disposition is wrong, with the file and line that show it.

## Material

- Worktree the worktree, branch cataldo-throat-response-probes, head 2187e2257. The whole change is `git diff origin/main...HEAD` (eight commits; `git log --format=fuller origin/main..HEAD`).
- Prior review: docs/local/reviews/cataldo-throat-response/reconciliation.md (29 findings and 4 interim Advisor items, each with a disposition), and the first brief docs/local/briefs/cataldo-throat-response.md with its eight claims.
- Files: docs/evidence/cataldo-throat-response/prediction.md (commit f90394021, made before the script existed; its bytes stay), scripts/cataldo_throat_response.py, docs/evidence/cataldo-throat-response/response.json, docs/evidence/cataldo-throat-response/README.md, tests/scripts/test_cataldo_throat_response.py, ci/gates.json, docs/notes/topics/casimir-wormhole-engineering-materials.md, docs/notes/topics/flagship-derivations.md, docs/README.md, docs/state/plans/casimir-like-wormholes.json, docs/archive/reviews/cataldo-throat-response/.
- Reused, unchanged: scripts/cataldo_wormhole_stability.py (pinned, sha256 5677bc2f...), scripts/cataldo_stability_continuation.py, gororoba_quantum/parallel.py.
- Measured on the workstation: `--check` PASS at 4fef9fac3 in 320 s (response.json sha256 8c849873...); self-test PASS under -W error and -O; the throat tests, tests/ci 231, plan tracker 150 records and links pass.

## Claims (status, support, falsifier)

1. **Each repair the reconciliation marks fixed is complete.** Support: rows 3 to 27 and A1 to A4. Falsifier: a counterexample of a fixed row that still passes at the head (for example a NaN, a negative variant or a truncated branch that reaches the record).
2. **S1 = false is supported by the record as scoped.** Support: no neutral root on the tracked branch at integer C in [0, 10], every real root above s^2 = 1.66, W(0; C) recorded at outer radius 400, and `validate_e5` requiring W(0; 3) and W(0; 6) to share a sign when no neutral C is found. Falsifier: a C where the record's evidence for "no neutral root" rests on a complex W(0) from the negative robin discriminant (sign change near C = 1.89), or a sign test that a complex value passes.
3. **The E6 matched-shell algebra is right.** Support: family B P = 1/(16 pi a^3 sqrt(1 - b(a)/a)); family A M_r = -2 sqrt((3a+1)(a-1)/3) - 4/(3a); the Poisson-Visser control; closed forms T1 to T5. Falsifier: a sign, a factor of 4 pi or 8 pi, a one-sided integral counted wrongly, a shell counted in p_r.
4. **The exploratory spectrum probe (`--explore-spectrum`, `spectrum_probe`) is labelled exploratory everywhere and decides no verdict.** Falsifier: a verdict, plan receipt or note sentence that reads the probe as evidence.
5. **Every sentence of the README, the note rows E5 and E6, the plan receipt and the review record states no more than response.json supports, and every number matches it.** Falsifier: a stronger sentence or a differing number.
6. **Repository rules hold.** CPU-bound loops over independent items use parallel.ordered_map; the pinned producer keeps its bytes; tests use no assert; no local path, host name or private-repository text enters a tracked file (the review record under docs/archive/reviews is redacted). Falsifier: a serial heavy loop, a changed pinned byte, a leaked path or private fact.

Report: one section per claim with a verdict (holds, fails, unsettled) and file:line evidence, the smallest fix for each failure, then any other defect, severity first. Name a private fact by category and location, never its value.
