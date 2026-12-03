# Review record: A_5 ledger recount and all-2026 five-provider QPU provenance audit (PR #1148)

Three local reviewers audited PR #1148 (`scripts/a5_qpu_granular_audit.py`,
`tests/scripts/test_a5_qpu_granular_audit.py`, `docs/notes/topics/a5-qpu-granular-data-audit.md`,
and topic cross-links) at fixed head `502622cf4` under the burgundy-team brief:
`vibe` (`mistral-medium-3.5`), `opencode` (`opencode-go/glm-5.3`), and `agy`
(`gemini-4-neon-xhigh`).

## Brief summary

Claims under review:

1. Provider-scoped `(provider, job_id)`, exact POSIX path-component containment,
   and output-only SHA-256 joins eliminate false-join loopholes across all five
   2026 provider trees.
2. Live recount numbers, `research_state.json` unclaimed-acquisition
   reconciliation, and row-by-row census tables match the pinned tree without
   overclaiming census closure.
3. Both epistemic gates (`A5-242` at `boundary` and the Tuna-17 50 Hz
   exploratory timing gate) fail closed on adversarial payloads.
4. Parallel scanning (`parallel.ordered_map`), zero QPU spend, zero private path
   leaks, and repository gates hold.

## Findings and dispositions

1. **Kaggle `SHA256("")`, boilerplate worker logs, and inventory-census dump
   false joins (Blocking — `agy`).** Upheld. `v3` hashed 0-byte
   `output/{stderr,stdout,pip}.txt` (`e3b0c442...`) and scanned the simulator
   inventory dump `docs/evidence/provider-counter-audit/simulator_counter_census.json`,
   masking 90 Kaggle compute/simulation runs inside `joined_evidence_or_claim`.
   Fixed in `v4` by excluding `EMPTY_SHA256`, excluding boilerplate worker logs
   (`stderr.txt`, `stdout.txt`, `pip.txt`, `exit.json`, `environment.json`),
   excluding non-evidence usage/census dumps by path and by schema prefix
   (`simulator-counter-census`, `provider-usage`, `account-usage`, `usage-dump`),
   adding a regression test, and updating `a5-qpu-granular-data-audit.md` with
   the live `v4` breakdown (0 unlinked completed QPU jobs across IBM/IQM/
   Quandela/QI; 15 linked and 90 unlinked Kaggle compute/simulation kernels).
2. **IBM `source_files` leaked `isa.qpy` input circuit digests (Blocking —
   `opencode`, `agy`).** Upheld. Fixed by allow-listing IBM `source_files`
   strictly to output files (`collect.json`, `preserved.json`, and
   `raw/<job_id>/{index,job_metrics,result_metadata,pub_*}.json`), rejecting
   `*.qpy` and `record.json`, with a dedicated regression test.
3. **Silent exception swallowing and 3 `.json` directories counted as files
   (Blocking — `opencode`, `agy`, `vibe`).** Upheld. Filtered `p.is_file()` on
   `docs/evidence/**/*.json` (excluding 3 `.json` directories), separated the 10
   empty 0-byte `.json` files explicitly (`evidence_empty_json_count: 10`,
   3,668 non-empty scientific JSON files scanned), tracked `parse_error_count`
   across all three stages, required `== 0` in `validate()`, and added corrupt
   JSON regression tests.
4. **Tautological `A5-242` check and unguarded 2026 totals in `validate()`
   (Blocking/Boundary — `agy`, `opencode`).** Upheld. Enforced
   `a5_242_gate.ledger_status == "boundary"`, `all_2026_total == total_provider_jobs`,
   and absence of `"unknown"` month in `validate()`, with a mutant test.
5. **Path normalization, boolean ID guard, word-bounded tokens, and structured
   ledger integer matching (Reachable — `vibe`, `opencode`, `agy`).** Upheld.
   Normalized paths via `posixpath.normpath` while rejecting `..` components,
   excluded `bool` in JSON `job_id` extraction, applied word-bounded backend
   tokens with a fast substring pre-filter and O(1) path-prefix index (4.6 s full
   live run), required `len(jid) >= 6` and structured `job`/`id`/`#` context for
   pure numeric IDs in ledger prose, and surfaced duplicate job directories
   consistently across all providers.
6. **Tightened Tuna-17 timing gate (Reachable — `opencode`, `agy`, `vibe`).**
   Upheld. Required non-negative numeric or timezone-qualified ISO timestamps,
   monotonic non-decreasing order with strictly positive span, matching
   `shots_seq` length `>= 2` for parallel arrays and cadence, non-placeholder
   cadence provenance (rejecting `"guess"`, `"unknown"`, etc.), and recursion
   into standard nested result/metadata containers, with full regression tests.
7. **Per-job terminal status parsing from `results.json` and prose alignment
   (Reachable/Style — `agy`, `opencode`).** Upheld. Parsed per-job status from
   QI (`jobs[].job.status`), IQM (`status`), and Quandela (`status`), listed all
   6 open `real_arcs` incidences and all 6 non-scanned `results/` trees in
   `a5-qpu-granular-data-audit.md`, and added a CLI `--out`/`--check` test.

## Post-fix verification

- `scripts/a5_qpu_granular_audit.py --self-test` and live `--out`/`--check`: PASS (4.56 s, 0 parse errors).
- `sh ci/pr_checks.sh lint`, `types`, `tests`: PASS.
- `scripts/check_markdown_links.py`, `scripts/local_path_guard.py`, `scripts/research_state.py --check`,
  `scripts/ledger.py --check`: PASS.
