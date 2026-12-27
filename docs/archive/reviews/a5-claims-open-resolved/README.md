# Review: the A5 claims registry in two files (pull request 1488)

Pull request 1488 splits the generated `claims.json` of `docs/evidence/a5-exceptional-fibers/` into the degrees without
a rank certificate (`claims.json`, 22) and the certified ones (`claims_resolved.json`, 90). Tier T3, by the size of the
generated files.

Readers at 4afb2b560: `agy` on gemini-helium-medium and again on gemini-4-neon-high,
`opencode-go/iceman-contributor-free`, and the hosted Codex round. Last: the Advisor. Every reader confirms the six
claims of the brief, and none reports a finding on the change.

| Finding | Source | Disposition |
|---|---|---|
| `full.yml` fails in `tests/ci/test_sources_gate_partition.py` | hosted run 51866620148 | on main since pull request 1479; fixed in pull request 1491, which this branch contains |
| `full.yml` fails in `tests/ci/test_runner_image_records.py` | hosted run 51883736233 | on main since pull request 1480: a record without its runner-image binding; left to the session that owns the record |
| A digest scan of whole files misses plan receipts that bind one section or one record | Advisor | checked: `plan_tracker.py check` (151 records) and `research_state.py --check` pass on the branch |
| `replay/manifest.json` holds 33 of the 50 entries a fresh plan writes | self-check | older than this change (2026-11-04) and left alone; it has a row in the work ledger |

Evidence: each of the 112 degrees, with the header of its fiber, is equal to that of the old file. `--check` fails for a
certified degree in `claims.json`, and for a missing or a stale file of the pair. `fiber_replay.py plan` writes the same
bytes before and after.
