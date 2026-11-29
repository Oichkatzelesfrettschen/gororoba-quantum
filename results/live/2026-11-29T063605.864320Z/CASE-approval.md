# Approval and readout of the pattern-basis case

`CASE.md` beside this file keeps the bytes the owner approved.

## Approval

The owner approved on 2026-11-29 (question tool, 16:47 UTC): "Approve and submit". The three jobs ran through
`scripts/approved_run.sh`, each exit 0:

| Device | Binding dry run | Run | Job | Billed |
|---|---|---|---|---|
| ibm_fez | 2026-11-29T164740.390461Z | 2026-11-29T164815.625191Z | dc65eodhdvas73brvcng | 10 s |
| ibm_marrakesh | 2026-11-29T164838.459847Z | 2026-11-29T164915.521637Z | dc65f72nj2vs73dmanjg | 13 s |
| ibm_kingston | 2026-11-29T164938.553669Z | 2026-11-29T165013.404827Z | dc65flmq4uuc73ab3qtg | 11 s |

Billed against estimated: 10 / 7.9, 13 / 8.2 and 11 / 8.1 (ratios 1.27, 1.59 and 1.36).

## Readout against the preregistered rules

Computed from `collect.json` `[1].measured_statistics.summary_per_replica` over the non-void replicas: pooled values are
means over those replicas (equal shots), intervals are Student t at 95 percent over them. The retained
`summary` and `summary_interval` of each run pool every placed replica, the void one included; on ibm_marrakesh they
therefore differ from the values below, and their derived counts read 15/16 of each nullity (7.5, 11.25, ...).

| Rule | ibm_fez (16 replicas) | ibm_marrakesh (15 of 16) | ibm_kingston (15 replicas) |
|---|---|---|---|
| 6 void | none | replica 11: first-moment mean 0.221, aligned mean 0.216, misaligned mean 0.143, 8 of 16 patterns misclassified | none |
| 1 classification | 0 of 16 misclassified pooled; each pattern on its side on every replica | 0 of 16; every replica | 0 of 16; every replica |
| 2 complex against real, aligned | 0.4719 against 0.4756; difference -0.0037 [-0.0065, -0.0009]: **a phase-dependent device error of 0.004** | 0.4594 against 0.4600; -0.0006 [-0.0031, 0.0019] | 0.4711 against 0.4715; -0.0004 [-0.0024, 0.0017] |
| 2 complex against real, misaligned | 0.2538 against 0.2545; -0.0007 [-0.0027, 0.0014] | 0.2470 against 0.2477; -0.0007 [-0.0027, 0.0013] | 0.2491 against 0.2493; -0.0002 [-0.0022, 0.0018] |
| 3 null in [0.235, 0.265] | 0.2541; implied r 0.008 | 0.2473; r -0.005 | 0.2492; r -0.002 |
| 3 bound sqrt(3/2) - 1 | 0.2247 | 0.2247 | 0.2247 |
| 4 signal at least 0.45 | 0.4737 (lowest pattern 0.4657); visibility 0.878 | 0.4597 (lowest 0.4511); visibility 0.850 | 0.4713 (lowest 0.4659); visibility 0.888 |
| 5 blind control | 0.5000; patterns 0.4935 to 0.5089 | 0.4808; patterns 0.4706 to 0.4921 | 0.4912; patterns 0.4842 to 0.5008 |

Rules 1, 3, 4, 5 and 6 pass on every device. Rule 2 passes on ibm_marrakesh and ibm_kingston; on ibm_fez the complex
aligned patterns read 0.004 below the real ones, outside the replica interval, which the rule records as a
phase-dependent device error. It is one of six complex-against-real intervals (two classes on three devices), the only
one that excludes zero. It leaves every pattern far from the 3/8 threshold (lowest aligned pattern 0.4657), so
the classification of rule 1, and every derived count, is unaffected.
