# IQM job limits after the Emerald increase

IQM Resonance raised the job limits of the Emerald QPU after the account
snapshot of 2026-10-22T20:48Z ([docs/evidence/iqm/](../iqm/)). This directory
retains the `limits` answer and the station-control version of each quantum
computer and the server's `about` answer, byte for byte: 13 files of a
`scripts/iqm_platform.py snapshot` run of 2026-12-25T18:00:35Z. `index.json`
holds the request path, status, size and sha256 of each file. The whole run passed `scripts/iqm_platform.py check`; this
subset does not, since that check expects every file of a run.

| QC | shots per circuit | circuits per job | instructions per circuit | executions per job | queued jobs per user |
|---|---|---|---|---|---|
| emerald, 2026-10-22 | 20,000 | 100 | 30,000 | 2,000,000 | 200 |
| emerald, 2026-12-25 | 200,000 | 1,000 | 100,000 | 5,000,000 | 200 |
| garnet | 20,000 | 100 | 10,000 | 2,000,000 | 200 |
| sirius | 20,000 | 100 | 75,000 | 2,000,000 | 200 |
| emerald:mock | 200,000 | 1,000 | 10,000 | 200,000,000 | 200 |
| garnet:mock | 20,000 | 500 | 10,000 | 10,000,000 | 100 |
| sirius:mock | 20,000 | 200 | 20,000 | 4,000,000 | 100 |

The five rows without a date read the same in both snapshots. The QPU now
accepts longer circuits than its mock: a circuit of more than 10,000
instructions has no `emerald:mock` rehearsal.

The executions limit, circuits times shots, binds first. At 200,000 shots an
Emerald job holds 25 circuits, and at 1,000 circuits it holds 5,000 shots
each.

A limit is what the server accepts, not what the account can pay for, and the
caps in the case scripts stay as they are. The calibration sets, metrics and
other artifacts of the 2026-12-25 run are not retained. The earlier snapshot
stays whole, because scripts and tests read files of it that this record does
not hold: `scripts/iqm_sim.py` and `scripts/iqm_measurement_sequence.py` its
calibration files, `scripts/iqm_complex_kernel_analyze.py` its Garnet details,
that script's test the server's list of quantum computers as well,
`scripts/research_state.py` its credit answer and
`scripts/provider_api_audit.py` its OpenAPI schema, and
`scripts/iqm_platform.py check` reads the whole directory by default.

The new run read IQM Server 3.2.7 and station control 51.1.0 on all six
targets; what else changed with those versions is not examined here.
