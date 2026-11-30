# Charge offset of the orientation-architecture model against the retained runs

Pool row QPU-135 records the decision of 2026-11-29 on the architecture model of PR 1043:
- `results.json` keeps its bytes, since `ci/runner_image_records.json` pins its sha256.
- The measured offset of the per-PUB charge `pub_charge` (`orientation_architecture.py`) is written here as a finding.
- `pub_charge` is recalibrated in a versioned successor only when a future run budget depends on the offset.

No pinned file changes.

The model charges JOB_OVERHEAD + shots x sum over the 17 PUBs of (repetition delay + PUB duration). JOB_OVERHEAD is 2.0 s, the repetition delay is 20 us, and the PUB duration is the longest placed replica's target-gate lower bound.

## Inputs

- Model: `results.json` of this directory, `designs/*/ibm_kingston/variants/floor0.5_guard1/charge_seconds`.
- Binding dry run of the merged case: `results/live/2026-11-28T052940.223096Z`, plan charge 11.17 s, as stated in [the merged design](../../../design/pathion-kernel-map-orientation-merged.md).
- Submitted run: `results/live/2026-11-28T053047.595383Z`, job dc56efeq4uuc73a9r0i0 on ibm_kingston, `collect.json` sha256 a22a97ac7d997c8cc59357a312a68364cd72b68a89b7d516d0735a4394ee9de5. Each PUB of its `pub_timing` carries `target_gate_lower_bound_dt`, `scheduled_circuit_duration_dt` and `scheduler_residual_dt` (dt = 4 ns).

## Offsets (ibm_kingston, the only backend with a retained run of the merged case)

| Quantity | Seconds | Source |
|---|---|---|
| Model, merged optimal layout | 11.19745 | `results.json` |
| Plan formula on the run's target-gate lower bounds | 11.1686 | `collect.json`: 2 + 16384 x (17 x 20 us + sum of lower bounds) |
| Model minus plan | +0.029 | the model runs high by this amount, the "about 0.02 s" of the row |
| Plan formula on the run's scheduled durations | 13.67 | the same formula with `scheduled_circuit_duration_dt` |
| Billed (`qpu_charge_time_seconds`) | 14 | `collect.json`, whole seconds |
| Execution window of the job | 15.0005 | `execution_window_start` to `_stop` |

The gap between plan and bill is the scheduler residual, not the model: every PUB's scheduled duration exceeds its target-gate lower bound by 2245 or 2246 dt (8.98 us). Over 17 PUBs of 16,384 shots that adds 2.50 s, which takes the formula from 11.17 s to 13.67 s, within the bill's whole-second rounding of 14 s. The model's +0.029 s against the plan is about 1 percent of that residual, and it sits below the one-second resolution of the bill.

ibm_fez and ibm_marrakesh have no retained hardware run of this case, so their offset is not measured. On the three dry runs of 2026-11-27 the model reproduces each record's per-PUB durations exactly (`results.json` `validation`, `max_pub_duration_error_s` 0.0), so the model shows no offset against those dry-run plans.

## Consequence for a future budget

A charge estimate that uses target-gate lower bounds undercounts the bill by about 8.98 us per shot per PUB on this compile. A budget for a successor case should take the scheduled durations of its binding dry run, or add the measured residual. The +0.029 s model offset needs no recalibration at the current billing resolution.

## Recompute

```
"$PYTHON" -c 'import json; c = json.load(open("results/live/2026-11-28T053047.595383Z/collect.json"))[0]
for v in c["jobs"].values():
    p = list(v["pub_timing"].values()); n = v["usage"]["submitted_pub_shots"] // len(p)
    for key in ("target_gate_lower_bound_dt", "scheduled_circuit_duration_dt"):
        print(key, round(2.0 + n * (len(p) * 2e-05 + sum(q[key] for q in p) * 4e-09), 4))'
```

It prints 11.1686 and 13.67 (measured 2026-11-29 on the compute workstation).
