# Brief: gororoba-quantum PR 1106, change files that keep pinned run audits whole across retentions (head f2f5182de)

Read first: the workspace AGENTS.md (gororoba-infrastructure workspace/AGENTS.md), then AGENTS.md and ci/AGENTS.md of this repository. Work read-only: change no file except your report; never commit, push, stash, submit to a provider, contact IBM Quantum or start a cloud resource; spawn no subagents. This host runs no builds, Python batches or test suites (owner rule): read and reason; where a check needs computation, write the exact command (run from the repository root with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096) and the output that would confirm or refute the claim, and the orchestrator runs it on the compute host.

You are the red team. Look for a way the design lets a pinned byte change, lets a wrong or partial record pass a check, or breaks the next retention.

Material: this worktree, branch run-audits-cover-new-retentions; `git diff origin/main...HEAD`. Key files:
- gororoba_quantum/record_chain.py (new) and tests/gororoba_quantum/test_record_chain.py.
- scripts/ghost_run.py: read_base, read_result, report(base_only), merge, check_provenance, check.
- scripts/local_idle_falsifier.py: read_base, serialize, read_result, --merge.
- scripts/ghost_error_scale.py: check() population.
- scripts/retain_run.sh, tests/scripts/test_retain_run.py, tests/scripts/test_run_audit_chains.py.
- ci/gates.json (core-287, core-614), ci/runner_image_records.json, ci/runner_image_rebind.sh.
- docs/evidence/ghost_runs/result.chain/0001.json, 0001-report.json; docs/evidence/local_idle_padding/result.chain/0001.json; both README files.
- The pins: git grep the sha256 of docs/evidence/ghost_runs/result.json, report.json and docs/evidence/local_idle_padding/result.json.gz.
- Issue #1082 (gh issue view 1082) states the failure this answers.

## Claims under review (each is a claim; justify or falsify it)

1. Every pinned file keeps its bytes on this branch (result.json, report.json, result.json.gz equal origin/main). Falsifier: a diff in any of them, or a pin elsewhere that this branch changes.
2. fold(base, chain) reproduces the record the earlier in-place merge wrote, byte for byte, and fold refuses a forked chain, an edited change file and a numbering gap. Falsifier: an apply() path that accepts a change written over another record, a header key dropped or reordered silently, or a run duplicated by order/runs.
3. Every reader that needs the full run set folds the chain, and every reader that must stay on the pinned base reads only the base (ghost_error_scale's (1, 1) comparison and population, ghost_idle_budget, the --base-only report). Falsifier: a reader of these paths left on the wrong side (git grep the three paths and read_result/read_base).
4. retain_run.sh writes exactly one change file per retention and a report bound in the runner ledger, and the pull-request test catches a retention that skips the merge. Falsifier: a sequence (two retentions in one change, a retention whose merge adds nothing, a retention of a non-default instance) that leaves a red on-demand gate with green pull-request checks.
5. Restricting ghost_error_scale --check to the population of the pinned ghost base keeps the check meaningful. Falsifier: a way a part file could omit a run of that population, or carry an extra run, and still pass.

## Questions to answer

- What else in the #1082 failure family (about 50 on-demand gates) this does not cover, by name, with the evidence.
- Defects: code, records and docs, with file:line.

Report ranked by consequence, every item tied to a file:line, a command with its output, or a record path, each marked proved, computed, measured or hypothesis. Print it as your answer, under 150 lines.
