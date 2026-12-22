# Belenos opening-budget case

Written case for four qpu:belenos jobs, about 106 s in all. No job of it has been sent; it waits for the owner's approval.
[scripts/belenos_opening_budget.py](../../scripts/belenos_opening_budget.py) builds the frozen requests in
`results/quandela/cases/belenos_opening_budget/`, checks them and reads the collected runs. It carries out jobs A1 and A2 of the
[first-load note](../archive/handoffs/belenos-first-load-hypothesis-2026-10-18.md) (plan step EM-07), each twice.

## Question

Does the sample budget of a job's first setting decide whether that setting routes the photon correctly?

On mesh 29dc6ef8 five of five openings at 10,000 samples failed and two of two at 1,500 passed in October. The rule was read off those
jobs. After the outage of November one more opening at 10,000 failed (0.618 in the [replay](belenos-job16-replay-case.md), against 0.11 to 0.13 for its later
settings). A failing opening looks like data, so a Belenos job that trusts its first setting can report a wrong routing.

## Why the chip has to answer

The retained runs hold no matched pair at one hour, and the effect is absent from every simulation: random mesh error of the measured size moves the
observable by about 0.05 and at most 0.12, while a failing opening reads 0.62 or more
([noise model](../evidence/quandela/noise-model/README.md)). sim:belenos serves other meshes and returns the ideal one.

## Design

| Job, in this order | Settings (samples) | Expected seconds | Predicted opening |
|---|---|---:|---|
| small-0 | 1,500; 10,000; 10,000; 10,000 | 37.4 | pass |
| large-0 | 10,000 | 15.5 | fail |
| large-1 | 10,000 | 15.5 | fail |
| small-1 | 1,500; 10,000; 10,000; 10,000 | 37.4 | pass |

- Every job uses job-16's circuit byte for byte, seed 20, its source mode and the default mitigations. Only the budgets differ.
- The order is balanced, so a drift of the hour or of the service moves both budgets alike.
- Observable: `tvd_cone_from_ideal` of `qd_belenos_cone.run_cells`. A setting passes at or below 0.20, fails at or above 0.50 and is void on another mesh.
- Each job is submitted after the previous one is collected. A void or intermediate opening, a small opening that fails or a large opening
  that passes ends the series, and the jobs left are not sent.

## Readings

| Pattern | Reading | What changes |
|---|---|---|
| Both small openings pass, both large openings fail | budget | every Belenos job opens with a setting of 1,500 samples that the analysis drops, about 7 s |
| A small opening fails or a large opening passes | not budget | the opening rule leaves the strategy note; the state of the service is the next suspect |
| A void or intermediate opening | undecided | nothing |

The three later settings of each small job tell whether a good opening holds without a new load. They are reported beside the reading.
Under a chance assignment of two failures to four openings the predicted pattern has probability 1/6, so the series confirms a rule stated in
advance and carries no strength of its own beyond that.

## Budget

Four jobs, 105.6 s expected and 128.6 s at the slowest retained rate, of the 600 QPU seconds a month. `plan` prints a ceiling of 1.02 credits a
job, the unit of the earlier plan. The series can end after the first job at about 37 s.

## Limits

- One mesh and one circuit. Openings at 10,000 passed on two other meshes in October (F6 of the note), so the result speaks for 29dc6ef8 and warns for others.
- Another user's job can run between two of these. The balanced order spreads that chance over both budgets and does not remove it.
- The threshold between 1,500 and 10,000 samples stays open.

## Procedure

For each job in order, on the owner's quoted approval of these request digests: `qd_platform.py plan` and `submit` with
`--platform qpu:belenos --max-credits 1.02 --per-job-credits 1 --admit-status running` and the expected seconds of the table, `collect`, then
`scripts/belenos_opening_budget.py --read RUN...` on the runs so far. Its `send_next` names the next job or ends the series.
