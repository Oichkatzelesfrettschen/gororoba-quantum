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

Values from `collect.json` `[1].measured_statistics` (`summary_per_replica`, `summary_interval`). The pooled
`summary` there averages all placed replicas, the void one included, so its derived counts on ibm_marrakesh read
7.5, 11.25, ... (15 of 16 replicas classify every pattern; the void replica none). The readout below excludes the void
replica, as rule 6 requires.

| Rule | ibm_fez (16 replicas) | ibm_marrakesh (15 of 16; replica 11 void) | ibm_kingston (15 replicas) |
|---|---|---|---|
| 6 void | none | replica 11: first-moment mean 0.221, every circuit near 0.22 | none |
| 1 classification | 0 of 16 patterns misclassified; every pattern on its side on at least 75 percent of replicas | 0 of 16; at least 75 percent | 0 of 16; at least 75 percent |
| 2 complex patterns | aligned 0.472 against real 0.476; misaligned 0.254 against 0.255 | aligned 0.459 against real 0.460 | aligned 0.471 against real 0.472; misaligned 0.249 against 0.249 |
| 3 null | 0.254, implied r = 0.008 | 0.247 | 0.249 |
| 4 signal | aligned 0.474 (lowest 0.466), visibility 0.88 | aligned 0.460 (lowest 0.451) | aligned 0.471 (lowest 0.466), visibility 0.89 |
| 5 blind control | first moment 0.500, patterns 0.494 to 0.509 | 0.481, patterns 0.471 to 0.492 | 0.491, patterns 0.484 to 0.501 |

Every rule passes on every device. Rule 2's per-pattern replica intervals are in `summary_interval`; the class means
above differ by at most 0.004, inside every interval read (the narrowest pattern interval is about 0.01 wide).
