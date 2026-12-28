# QB8 on Garnet: undecided after every operation

IQM job `01a2b5cb-25c6-736f-9886-8a805424153f` ran the [written case](CASE.md) on 2026-12-27 at 04:38Z: 88 circuits, 4,000 shots each, on calibration set `59627174-e703-4e91-9cc3-c20939b55239`. It was billed 4 s and 2 credits, against 5.5 s and 3 expected. Run directory: `results/iqm/runs/2026-12-27T043837Z-garnet-qb8-level-check-garnet-levels`.

## Reading

The rule fixed before the run reads **undecided** on all four preparations. The case expected outside on `cz-ones` and `star-framed` and none on `cz-zeros`; none of these is reached. Under the scatter that the coupler check saw, the case had warned of this outcome.

| Preparation | d = p2 − p1 | w = 3 p2 + u | Greatest share of level 2 the bounds allow |
|---|---:|---:|---:|
| `pulses` | −0.017 ± 0.024 | 0.018 ± 0.040 | 0.057 |
| `cz-zeros` | −0.003 ± 0.028 | 0.002 ± 0.047 | 0.060 |
| `cz-ones` | −0.025 ± 0.035 | 0.094 ± 0.058 | 0.104 |
| `star-framed` | −0.248 ± 0.044 | 0.175 ± 0.074 | 0.152 |

Errors are one standard error; the last column is (w + 3.8 errors) / 3. The estimates of w rise in the order the case expected, and the largest, on `star-framed`, stands 2.4 errors from 0. That is a hint and no reading.

## What the job did measure

- **The service runs `prx_12` in a circuit.** It moves 0.78 ± 0.01 of level 1 into level 2 by the formula of the case. QB8 reads 1 in 0.06 of the shots of the empty preparation; if half or more of that is true population of level 1, the formula reads high, and the pulse moves about 0.75.
- **Level 2 reads 1 more often than level 1 does.** The pulse before the readout lifts the share of ones of a prepared 1 from 0.795 to 0.897. That state is a mixture; level 2 alone then reads 1 in about 0.93.
- The empty preparation holds no level 2 beyond level 1: d0 = −0.004.
- Equal circuits scatter beyond their shots, and a part of that goes with the share of shots that the herald kept. On 2026-12-25 equal circuits had repeated: [herald share](../../../../docs/evidence/iqm-garnet-herald-share/README.md).

Exploratory, after the run was read: a share that the first pulse makes deaf and that always reads 0 would also lower the 0.897. It is at most 0.103 ± 0.005 if every other shot read 1. With the measured swap s = 0.78 and level 2 read as 1 in at most every shot, the limit is 1 − (0.897 − (1 − s) 0.795) / s = 0.075; the 0.795 already holds the deaf share. The swap rests on the same readings, so the wide limit stands here. It grows if such a share reads 1 at times as an empty qubit does. The 0.11 of the case, its blind spot, is thus at the edge and not excluded. The dropout that the reanalysis fits reads 1 in 0.75 and is another kind.

## Why it stayed undecided

The readout of QB8 was poor in this calibration set, and the case missed it. The set lists a prepared 1 read as 0 in 0.14 to 0.18 of the shots and a readout leakage of 0.52, against the 0.018 that the case quotes. The plan assumed a contrast of 0.95; the job had 0.735. The rebuild before the job took the calibration set of the day, and nobody compared its readout figures with the plan; the case holds no such check. A check of the contrast in the set would have stopped the job at no cost.

## What stays open

Whether QB8 leaves its two levels, and the share of 0.1 that the [reanalysis](../../../../docs/evidence/iqm-garnet-center-dropout/README.md) needs. A repeat needs a set in which QB8 reads a prepared 1 right in at least about 0.95 of the shots.

## Replay

```sh
"$PYTHON" scripts/iqm_level2_case.py analyze results/iqm/runs/2026-12-27T043837Z-garnet-qb8-level-check-garnet-levels \
  --out results/iqm/runs/2026-12-27T043837Z-garnet-qb8-level-check-garnet-levels/analysis.json --replay
"$PYTHON" docs/evidence/iqm-garnet-herald-share/herald_share.py --check docs/evidence/iqm-garnet-herald-share/result.json
```
