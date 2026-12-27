# Review record: seconds of the month, input switching and the two gauge claims

Tier T3 (`ci/gates.json`, a submission module). Pull request 1410, readers on 2026-12-24.

## agy on gemini-4-neon-high, 2299d4d5a

| Finding | Disposition |
|---|---|
| mypy refuses the tuple that `input_switching.py` widens | Fixed in dd214d550: named lists |
| `usage_after` is read after `collected_utc`, so a report past midnight could serve as the reference | Fixed: `usage_after_utc`, with a test |
| a wrong host clock moves the month | Boundary: stated in `month_seconds` |
| a running job is absent from the usage report | Fixed: each open job counts with the platform's longest duration |
| a small positive expected duration passes; `True` counts as 1 | Booleans refused. The expected seconds are the written case's, and the cap draws a warning |
| a job can end between the balance page and `month --left` | Refused while a job is open; the runbook asks for a fresh page |
| the month of a stored balance is a slice of its text | Fixed: read in UTC |
| 0.827 compared with an ideal, not counts; openings missing from 0.302; the replay named no input | Fixed: 0.811 against the counts, 0.299 over all 45, and the naming stated as open |
| the service returned the requested circuit for the three settings of `transform-repeat-block-0` | Confirmed (distance 0.000); see the Advisor below |
| no test covers the exclusion of simulators; two descriptions omit the month | Fixed |

Tried without success: the 309 s by the sum of the three December jobs; the October, November and repeated settings recomputed from the raw data; every figure of the two claims.

## opencode-go/deepseek-v4.1-flash, dd214d550

| Finding | Disposition |
|---|---|
| the failing jobs hold one seed and two inputs, and the service returned another mesh for each; the replay's second seed is another one | Fixed: the table names seeds and meshes, and the neighbor mesh is stated as a possible cause |
| a collection without `usage_after_utc` that crosses midnight serves as the reference | Fixed: such a report counts a day later, with a test |
| two October settings lie above 0.4, so "passed" is too wide | Fixed: 0.401 and 0.448 are named, against a failing range from 0.643 |
| no test drives a boolean, a queued job or a negative balance | Fixed |

Tried without success: every other month boundary, the callers of `plan` and `submit`, the figures of the record and of the two claims, a fourth repeated setting.

## The Advisor, 6a4afedea

| Point | Disposition |
|---|---|
| the branch trails main, and the tests of the submit path did not run after the last move of the check | Main merged; the runs of the pull request body follow it |
| no test shows that a receipt with `month_at_plan` and `usage_after_utc` reads back | Checked: a copy of the last run with both keys passes `read_run` and `run_facts` |
| a claim may read the settings whose counts follow the one before | It does: `belenos-operator-repeat-counts-and-compilation-boundary` found them in October and leaves the cause open. The record cites it and withdraws "the chip kept the mesh" |
| the stored Ascella submissions under `cases/` were left out of the floors test | Fixed: 21 readings, least forecast 0.7374 and 0.9691, largest dark count 12,005 |
| "no plan needs several inputs" overlooks candidate C1 | Fixed: the record names it |
| a malformed balance file raises a traceback; `plan` needs the token's private directory | Boundary: both stop before a request that creates a job |

## Codex, 21fd1a327

| Finding | Disposition |
|---|---|
| a second collection of a job fails, since `usage_after_utc` differs from the retained one or is absent from it | Fixed: the comparison leaves the field out, with a test that fails without the fix in both cases |
| `input_switching.py` reads the runs one after another | Fixed: `parallel.ordered_map` over the runs; 9.9 s before, 4.5 s after, the same record |

The hosted tests of that commit fail in `belenos_job16_replay.py --offline-plan`: the plan now reads the month, which needs the job token, and the local runs held one. The offline plan takes a full month as its stand-in and says so; the tests pass with `QUANDELA_TOKEN_FILE` unset.
