# Result: local null structure around the stage 3 sector 19 candidate

The test follows [PREDICTIONS-blind-s19-candidate-null-structure.md](PREDICTIONS-blind-s19-candidate-null-structure.md),
committed before the count. Inputs: the committed stage 3 peak tables, statistic `snr`, core 0,7, peaks at or above
5.0, disk of radius 64 px around raw (117, 1901), the candidate itself excluded.

| Peaks | N in core | k in disk | lambda | p = P(K >= k) |
|---|---|---|---|---|
| reversed | 146 | 19 | 28.667 | 0.977 |
| forward | 163 | 40 | 32.005 | 0.096 |

- VC-1 holds: the reversed cube puts fewer peaks around the candidate than a uniform density predicts (p = 0.98), so
  the neighbourhood shows no static source raising every trial through it.
- The forward count sits 1.4 sigma above its Poisson mean, which the record treats as descriptive.
- Scope: the test bounds a static structure that the time-reversed search also sees. It does not exclude a
  transient (a flare, a scattered-light event) that a reversed pass would not stack, nor a noise peak; the
  cross-sector stack decides between a body and noise.
