# Dispatch plan archive review

The T2 brief challenges five claims. No tracked script, test, workflow
or gate reads `plans/QUANTUM_DISPATCH.md` by path. The plan inventory
compares the digest of its own retained copy. `plans/quantum_dispatch.json`
stays because `scripts/plan_inventory.py` reads it.
`docs/archive/handoffs` is the directory of retired handoff ledgers.
Every Markdown link follows the move.

## First independent pass

Gemini Helium medium reads 9dda47d2f and returns `proceed`. Its
worktree remains clean. The dispositions refer to 74b4bafa6.

| Finding | Disposition and evidence |
|---|---|
| F1, a provenance snapshot records the old path and digest | Boundary. `results/live/local-audit-provenance/central-reviewed-sync/verification.json` describes a historical head, its `SHA256SUMS` covers the snapshot files alone, and no gate compares the digest with the live tree. |
| F2, map row under the design section | Fixed. The row sits under Archive in `docs/README.md`. |
| F3, banner links the plan root | Fixed. The banner links `docs/state/plans/open/`, which holds the open records. |

## Second independent pass

Nemotron 3.5 Lightning and Flint 1.1 read 74b4bafa6. The first returns
`proceed` with no finding. The second returns `fix first` with four.

| Finding | Disposition and evidence |
|---|---|
| D1, retirement date | Refuted. The retiring commit carries 2026-12-29 04:02 UTC, and durable text uses UTC. |
| D2, old path strings in records | Boundary. The plan-reconciliation inventories and scans, the retained source copies and the provenance snapshot record the path as it stood. The inventories bind those files by digest. |
| D3, a plan belongs in `docs/design/` | Refuted. The same sentence of `docs/README.md` assigns handoffs to `docs/archive/`, and the file is a retired coordination ledger. |
| D4, `plans/quantum_dispatch.json` lists the old path | Boundary. Four plan-reconciliation files bind that JSON by sha256, so it keeps its bytes. No code reads the `coordination_files` list. |

## Last review

The last reviewer requires a disposition for each of D1 to D4 and a
pull-request body that names the snapshot of F1. Both hold.

One commit body of the branch exceeds 72 columns. No gate reads the
width, and a rewrite of pushed commits needs a forced push.

## Validation

- `scripts/check_markdown_links.py`: exit 0 at 74b4bafa6.
- `scripts/plan_tracker.py check --base origin/main docs/state/plans`,
  the command of gate core-plan-tracker: exit 0 at 74b4bafa6.
- `sh ci/pr_checks.sh tests tests/scripts/test_check_markdown_links.py
  tests/scripts/test_plan_tracker.py -n 2`: 58 passed.
- `tests/test_run_ledgers.py` and the full suite: not run.
