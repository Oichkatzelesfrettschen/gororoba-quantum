# IBM account access and the job inventory

The repository reaches IBM Quantum through qiskit-ibm-runtime 0.51.0 only.
No IBM MCP server is registered, so every IBM read is a script call under the
repository's Python. The MCP servers that are registered are recorded in the private gororoba-infrastructure repository.

## Accounts

`QiskitRuntimeService.saved_accounts()` lists the saved accounts. One Open Plan account, the default, runs every Open
Plan case (`AGENTS.md`, "QPU time and calibration"), and no second Open Plan account is used.
`gororoba_quantum/ibm_account.py`
(`open_service`) selects one through `GOROROBA_IBM_ACCOUNT`; unset or empty
opens the default. Each saved account resolves an IBM Cloud instance (two names can resolve to one), each instance has
its own inventory file, and the Open Plan account carries the 600 s rolling quota (the `--self-test` of gate `core-self-test-05` (`tests/test_cli_self_tests.py`)).

Under IBM Quantum's free rules as the owner states them (2026-11-06), the 180-minute quantum-time program opens only
after the account is drained, so its remaining seconds are spent on preregistered cases rather than held: a
case that drains the account sets `--reserve-seconds` and `--min-remaining-seconds` low enough to use the balance, and
the retention audit records a below-reserve balance as `account_reserve_met: false`
(`scripts/reconcile_qpu_inventory.py`) instead of refusing the job.

## Read surfaces

Every surface below is read-only and spends no quota. A probe of each, on
both accounts, read the following on 2026-10-19 (qiskit 2.5.2):

| Surface | Call | Result |
|---|---|---|
| Service | `ibm_account.open_service(QiskitRuntimeService)` | opens in 1.6 to 2.8 s |
| Quota | `service.usage()` | primary 402 s consumed, 198 s remaining; backup 0 s consumed |
| Backends | `service.backends()` | ibm_fez, ibm_kingston, ibm_marrakesh on both accounts |
| Status | `backend.status()` | operational, pending-job counts per backend |
| Target | `backend.target` | 156 qubits on each backend |
| Calibration | `backend.properties()` | each backend's `last_update_date` |
| Configuration | `backend.configuration()` | `processor_type` Heron r2, `rep_delay_range` [0, 0.002] s |
| Jobs | `service.jobs(limit=N)`, `job.status()`, `job.metrics()`, `job.inputs`, `job.result()` | primary lists every job; backup holds none |

The table records the probe of 2026-10-19. A shell reproduces it from `gororoba_quantum/` on the
default account, with `GOROROBA_IBM_ACCOUNT` unset. The output names no instance CRN,
account identifier or token, and none enters a record (`AGENTS.md`, Records).

## Failed jobs and settlement

A job the service cancels at its `max_execution_time` ends in `ERROR`
(error code 1305), returns no result and bills the QPU lock time it
consumed. The four Kingston state-prep control jobs of 2026-10-18 that ended
this way carry `qpu_charge_time_seconds` of 2, 2, 5 and 5 in
`job.metrics()["usage"]`. Their usage status still read `pending` nine hours
after they ended, while the account's consumed seconds already include the
14 s: the primary's consumption rose from 382 s to 402 s between the
inventory observation and the probe, which equals the two completed jobs'
3 s each plus the four failed charges. The usage period's start moved
from 2026-09-20T09:20Z to 2026-09-21T05:13Z between the two readings, and
`reconcile_qpu_inventory.window_charge` over the inventory's jobs reads
382 s in either period, so no job left the window. A later collection
read all four settled, `final` in collect.json, which is the service's
`complete` in the inventory, at the same 2, 2, 5 and 5 s; the refreshed
inventory records them and the reconciliation binds each to its run.

`scripts/observe_qpu_job_inventory.py` records DONE, ERROR and CANCELLED
jobs and refuses while any job is unfinished or its usage status differs
from `complete`, so an observation waits for settlement.
`scripts/reconcile_qpu_inventory.py` binds a failed job's settled charge to
the run whose collect.json records `result_unavailable` and counts it in the
usage-window sum. A job cancelled before it ran has no running timestamp and
bills zero; both scripts record it as an unexecuted cancellation that needs
no archive or collection and adds nothing to the window, while a CANCELLED
job with a running timestamp or a charge follows the failed-job rule.

`results/live/qpu-job-retention-audit.f59f9992321c.json` retains four such
jobs on `ibm_kingston`, all of 2026-10-29, each with status CANCELLED,
`final_qpu_charge_seconds` 0 and a null running timestamp; three of them
stayed queued 17 h 13 min before the operator cancelled them. Their usage
never settles to `final`: three carry no usage status in the audit, since
`job.metrics()` reported no usage and `live_run.py` records that as
`missing`, and the fourth (`dbhkprlep8hs73amc680`) still reads `pending`. A
poll loop that exits only when every job's usage reads `final` therefore
never ends for such a job. A watcher treats a CANCELLED job with a null
running timestamp and no charge as settled whatever its usage status reads,
the shape `inventory_retained_runs.unexecuted_cancellations` accepts.

A completed job's charge tracks the modeled seconds, and its wall time does
not. Measured on `ibm_fez` on 2026-10-29
(`results/live/2026-10-29T191606.826758Z`): three jobs modeled at
3.128005632, 3.783365632 and 4.084241408 s in
[readout-information-context-and-budget.md](../../design/readout-information-context-and-budget.md)
were charged 3, 4 and 4 QPU seconds, each the modeled value rounded to the
nearest integer, while their running intervals in the retention audit lasted
6.2, 7.8 and 14.3 s. Three jobs on one backend fix the rounding rule only
coarsely.

## Inventory freshness

The inventory is an observation at its `observed_at`. A run whose
`record.json` submission started at or after that instant names jobs the
observation cannot hold: `inventory_retained_runs.py` (core-264) lists them
under `awaiting_observation_job_ids` and `reconcile_qpu_inventory.py`
(core-196) lists their raw archives under `awaiting_observation`, so a
retained run lands without a live refresh. Every job of a run submitted
earlier must appear in the inventory. The next observation, once every
charge settles, moves the awaiting jobs into coverage:

```sh
"$PYTHON" scripts/observe_qpu_job_inventory.py --out results/live/qpu-job-inventory.json
"$PYTHON" scripts/reconcile_qpu_inventory.py --snapshot results/live/qpu-job-inventory.json \
    --out results/live/qpu-job-retention-audit.json
"$PYTHON" scripts/inventory_retained_runs.py
```

`reconcile_qpu_inventory.py` writes its audit with exclusive creation, so the
previous audit moves out of the way first. A failed job's run needs a fresh
`live_run.py --collect` after settlement, so its collect.json records the
final charge the reconciliation compares.
