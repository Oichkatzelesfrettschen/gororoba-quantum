# Calibration datasource: question to the provider (dropped, never sent)

Status: dropped by the owner on 2026-12-23 and never sent. The public dashboard shows the values of Tuna-9 again, and the
[drive-context draft](tuna17-drive-context-bracket-case-draft.md) carries its own readout control. A result that needs the
calibration in force when a job ran reopens the question; the [contact-route
audit](upstream-readout-report.md#verified-contact-routes) owns the verified addresses.

## Observations the question rests on

The [status-source observations of 2026-11-15](../../evidence/quantum_inspire/status-sources-2026-11-15/README.md)
record them:

- The Tuna-17 public dashboard carries the notice "[2026-10-22] We are unable to show the latest performance data
  due to concerns related to the security leaks in PHP."
- Every calibration panel of the Tuna-17 and Tuna-9 public dashboards answered HTTP 400 on 2026-11-15, with
  Grafana reporting a connection timeout to the datasource `prometheus-qi2-monitoring`; the same failure was read
  on 2026-10-27. The Tuna-5 dashboard's panels answered HTTP 500.
- The Status dashboard and the compute API answered normally on both days.
- The compute API's OpenAPI definition lists no calibration route, and `GET /metadata/backend/7` answers 404.

Read again on 2026-12-22 from the public dashboards: Tuna-9 shows calibration series again since 2026-12-02, and
Tuna-17 reads offline with empty panels. That answers the first question of the earlier draft, whether the data would
return, for Tuna-9 alone. The dashboard itself will show the return for Tuna-17, so the text below keeps the other two
questions (owner, 2026-12-22).

## Text

> Subject: Reading Tuna-17 calibration values from an account or a job result
>
> Dear Quantum Inspire team,
>
> Thank you for keeping the Tuna processors available, and for bringing the Tuna-9 performance data back. We run
> small characterization experiments on Tuna-17 and compare each run with the qubits' condition at that time.
>
> Could you tell us:
>
> 1. whether an account can read the latest per-qubit calibration values (T1, T2, readout and gate errors), for
>    example through a backend endpoint of the compute API;
> 2. whether the calibration values in force when a job ran can be attached to that job's result.
>
> With thanks and best regards

## What an answer changes

A route under either question replaces the dated rows of the
[characterization draft](tuna17-characterization-case-draft.md) with provider values. The return of the `data` state
that `scripts/qi_status.py` reports for Tuna-17 needs no answer: the public dashboard shows it.
