# Tuna-17 case inventory: built cases, their run state and owed retention

This inventory answers pool row FC-037. It covers every Quantum Inspire case directory under `results/quantum_inspire/cases/` and `results/quantum_inspire/proposals/` on main at 9f13e44c4 whose backend is tuna_17, and the fourteen `origin/archive/*` branches (two of them touch `results/quantum_inspire/`).

## How a run names its case

- A run's `submission.json` `cases_sha256` is the sha256 of the run's own `cases.json`, which is byte-identical to the case's batch manifest (`cases/CASE/batch-NN/cases.json`).
  - Of the 324 top-level run directories with a `submission.json`, 314 carry `cases_sha256`, and the equality holds in all 314 (0 mismatches, recomputed with `git show` at 9f13e44c4).
  - Ten receipts carry no digest; this inventory binds them by run-directory name (not checked receipt by receipt).
  - Fourteen further receipts sit in nested directories; their digest equality was not checked.
  - `qi_records.validate_run` checks the equality where the field exists.
- Hashing the series-level `cases/CASE/cases.json` matches nothing, which is why a series-level join reports every case as unrun.
- Run directories are named `UTC-STAMP-CASE-batch-NN`, or `-SERIES-batch-NN` and `-rep-NN`.
- Campaign runs have no top-level `submission.json`. They bind through `campaign.json`: its `plan_sha256` is the sha256 of the proposal's `campaign.json`, and the per-batch digests sit beside it.
- A join on circuit-file digests is rejected, because circuit text recurs across series. The bracketed case imports its predecessor's circuits, and the replicated reps share texts.

## Cases that ran in full

All batches of these cases ran, and their runs are on main. None owes retention.

- bdsc_pauli_tuna_17 (9)
- box_kite_tuna_follow (7), box_kite_tuna_ladder (7), box_kite_tuna_pre (1), box_kite_tuna_t0 (3)
- characterization_interleaved_tuna_17 (30), characterization_tuna_17 (6)
- kernel_cancellation_tuna_17 (6)
- pathion_coset_coin_tuna_17 (4), pathion_null_phase_scan_tuna_17 (29), pathion_null_rotation_scan_tuna_17 (21), pathion_one_cz_null_tuna_17 (19; findings row A5-186)
- readout_ringdown_tuna_17_P (9), readout_ringdown_tuna_17_Q (9)
- walsh_exemplar_tuna_17 (4), zero_divisor_tuna_17 (3)
- the proposals tuna-readout-destination-sequential and tuna-readout-destination-one, bound through their campaign digests, and tuna-projector-geometry, whose Tuna run has a top-level `submission.json` and whose run `cases.json` equals the proposal's manifest (git blob ca0d0451...)

`tuna_17` (the crosstalk teleport case) ran as one batch of five jobs under qi-submission-v1, which records no `cases_sha256`. It binds by name only.

## Cases that ran under another layout (owed binding)

| Case | What ran | Owed |
|---|---|---|
| coupler_zz_tuna_17 | The runs `2026-10-16T224924Z-...-batch-00..03` hold 4 batches of 3, 3, 3 and 1 circuits. The case manifest holds 5 batches of 2. All 10 circuit digests appear in the runs, but no run's `cases_sha256` matches a case file. | The runs are the authority. The case manifest is a later repackaging, so a note binding the runs to the circuits is owed. |
| demarrais_tuna17_8192d | Batches 01 and 02 match by digest. Batch 00 ran as `2026-10-30T015009Z-...-batch-00`, after which the case was regenerated: 3 circuit digests and a `dmz_scaling_8192d_*` field differ. | A by-name binding of batch 00 to its run. The case bytes are not what ran. |

## Cases with batches not run or not retained on main

| Case | State | Retention |
|---|---|---|
| pathion_coset_block_tuna_17 batches 04 to 07 | stopped after batch 03 on purpose ([case note](tuna17-pathion-coset-block-case.md)); the analysis reads `stopped: true` | kept as the drift record; the series gate pins the files |
| pathion_one_cz_null_bracketed_tuna_17 (35 batches) | never submitted; CASE.md: "awaits its own approval and has not been submitted"; the QX twin ran on 2026-11-15 | on main with CASE.md and prediction.json |
| zz_map_tuna_17 and six zz-map-tuna17-* variants (139 batches each) | `plan.json` reads `proposed_not_submitted` | on main, design only |
| zz-map-tuna17-pause-ladder-floor (proposal) | `proposed_not_submitted` (qi-zz-map-plan-v2) | on main, design only |
| tuna17-zero-divisor-matched-response and its ordered-map-cancel, region2-selector-q11 and token-recovery variants (3 batches each) | never submitted; FC-008 found the 9-job design unable to decide and replaced it with the replicated design | on main as the design record |
| tuna17-zero-divisor-matched-response-replicated-q11 (attempted, incomplete) | rep-00 was attempted three times (2026-11-24 0630Z and 0700Z failed 3 of 3, 0850Z completed 2 of 3, provider disk full, FC-010 and FC-012); rep-01 to rep-59 were never submitted; FC-019 waits on the provider | the launches are retained by PR 1078 (FC-042); the raw copies on the lab host's `tuna17-successor` worktree remain until FC-044 |
| tuna-destination-slot-alternatives | catalogue only: `working-unapproved`, `provider_execution_authorized: false` | on main |
| tuna-readout-destination-invariance | not submitted as specified; its prepared-one circuits equal those of the executed one-response run, and its manifests match no campaign batch | hypothesis: superseded by the sequential and one campaigns; the proposal's text decides |

## Archive branches

Fourteen `origin/archive/*` branches exist; two of them touch Tuna-17 Quantum Inspire paths, and neither holds a case file outside main's history.

- `archive/alienware-20261117/z46-pr944` is an ancestor of main. Its `circuits/` layout is reachable from history.
- `qi-null-phase-scan-case` and `qi-null-rotation-scan-phase-refit` carry edits that main already holds: an empty diff and an identical blob.

Each "never submitted" row reads absent from the retained runs of main and from the lab host's run directories; the
other locations below were read for any change under `results/quantum_inspire/`.

## Remaining locations (read 2026-11-30, main at 221bb8c4f)

These reads close the scope that the first pass left open. All were read-only.

- **The lab host.** Its Tuna-17 successor worktree is detached at 39836a6c3, a commit on main, and holds nine untracked
  entries under `results/quantum_inspire/runs/`.
  - Six are the run directories of the three 2026-11-24 rep-00 launches of the replicated q11 design and the three
    2026-11-24T0710Z provider probes. Every one of their files is on main with the same sha256, and main also holds each
    run's `results.json` and either its `provider-failure.json` (the 0630Z and 0700Z launches) or its `raw/` files.
  - The other three are provider collection logs, which main does not retain; they are not case files.
  - The host's other two gororoba-quantum worktrees hold no change under `results/quantum_inspire/`, and their commits are
    on main.
  - Its run-script directory holds no `cases.json`, `campaign.json` or `submission.json`.
  - Its primary gororoba-quantum checkout, detached at ed55e4dbc, holds 12 untracked run directories: the six
    2026-11-16T0355Z characterization_qx batches and the six 2026-11-16T0401Z characterization_tuna_17 batches. All 104
    of their files are on main with the same sha256.
- **Remote branches.** None of the 13 non-archive branches of origin (`a5-complex-kernel-garnet-replicate`,
  `a5-complex-map-coherent-record`, `a5-slice-map-sign-parity`, `a5-successor-routing-review`,
  `a5-twist-moment-identifiability`, `a5-w8-unit-cell-modulo-colon`, `kaggle-run-entry-kernel-docs`,
  `live-run-twirl-targets`, `pathion-evidence-table-group-scope`, `qd-belenos-offcone-packets`,
  `right-map-orientation-degree`, `run-audits-cover-new-retentions` and `tuna17-inventory-remaining-reads`) changes a
  path under `results/quantum_inspire/` against main.
- **The build host and the compute workstation.** None of their gororoba-quantum checkouts (13 and 22, primary
  checkouts included) has a changed or untracked path under `results/quantum_inspire/`, and the compute workstation's
  two unpushed local branches touch none.

The host set is the one the infrastructure chart names with a gororoba-quantum checkout: the build host, the compute
workstation and the lab host. The AWS instance was terminated on 2026-11-09, and the Azure proof-build VMs are
deallocated and held the A5 fiber computations, so they are outside this read.

The reads, per host and checkout:

    git -C CHECKOUT status --porcelain --untracked-files=normal -- results/quantum_inspire
    git diff --name-only origin/main...origin/BRANCH -- results/quantum_inspire
    git log --name-only --format= BRANCH --not --remotes -- results/quantum_inspire

So no built-but-unrun Tuna-17 case exists outside the tables above, and FC-037 closes on this inventory. Apart from three
collection logs, the lab host's successor worktree holds nothing that main lacks, which leaves FC-044's deletion
free once its own dependencies clear.

## Scope

- Out of scope: `cases/tuna_5` and `cases/tuna_9` (their own backends, no runs) and `deprecated_cases/`.
- FC-010, FC-012 and FC-042 are read from the infrastructure handoff pool, a secondary record.
- The lab host's worktree, the non-archive remote branches and the compute-host worktrees were read in a second pass ("Remaining locations" above).
- The run `tuna17-quaternion-order-noise` has no case or proposal directory in scope.

Method: run-side joins on `submission.json` and `campaign.json` at 9f13e44c4, read-only, 2026-11-29. The join of the first section was spot-checked on `2026-10-22T104158Z-bdsc_pauli_tuna_17-batch-00`: `cases_sha256` and the sha256 of the run's `cases.json` are both bda225af...

Review: [review record](../../archive/reviews/qi-tuna17-case-inventory/README.md).
