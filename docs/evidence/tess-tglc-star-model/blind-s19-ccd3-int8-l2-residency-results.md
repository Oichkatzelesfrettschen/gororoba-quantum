# The 8-bit integer kernel with its matrices inside the L2 cache: results

Predictions: [PREDICTIONS-blind-s19-ccd3-int8-l2-residency.md](PREDICTIONS-blind-s19-ccd3-int8-l2-residency.md), committed
at c955b18ee with an addendum at 2f6a6f119, both before the run. Rates:
[blind-s19-ccd3-int8-l2-residency-rtx4070ti.json](blind-s19-ccd3-int8-l2-residency-rtx4070ti.json). Driver:
[blind_s19_ccd3_int8_residency.sh](blind_s19_ccd3_int8_residency.sh). The run took the RTX 4070 Ti behind its lock from
2026-12-25T08:09:19Z to 08:11:37Z.

**Status: undecided.** The rates fall in the band registered for the DRAM reading. The four profiles that show whether the
small matrices stay inside the cache did not run, so two registered conditions are unread.

## Rates

Operations per SM per clock, median of five repeats of about 2 s at the sampled SM clock:

| Kernel | n | 1,500 MHz | 2,010 MHz | 2,610 MHz | 2,610 over 1,500 | Largest spread |
|---|---|---|---|---|---|---|
| 8-bit integer | 2,048 | 428.6 | 428.2 | 426.5 | **0.995** | 0.02 percent |
| 8-bit integer | 8,192 | 465.1 | 427.7 | 383.8 | **0.825** | 1.73 percent |
| FP16 | 2,048 | 466.3 | 465.8 | 463.8 | 0.995 | 0.02 percent |
| FP16 | 8,192 | 493.8 | 493.0 | 491.7 | 0.996 | 0.01 percent |

## Conditions and predictions

| Item | Registered | Measured | Verdict |
|---|---|---|---|
| Sampled clock | within 30 MHz of the lock | 1,500, 2,010 and 2,610 against 1,500, 2,000 and 2,600 | holds |
| R(8,192) | 0.79 to 0.85 | 0.825 | holds |
| FP16 at n = 8,192 | within 2 percent | 0.4 percent | holds |
| F, FP16 at n = 2,048 | at least 0.98 for the bands to apply to R alone | 0.995 | holds |
| Spread at n = 2,048 | at most 3 percent | 0.02 percent | holds |
| Same kernel at both sizes | `cutlass1x` IGEMM | not read | open |
| DRAM bytes per operation at n = 2,048 | at most a quarter of n = 8,192 | not read | open |
| R(2,048) | DRAM reading at least 0.97; L2 reading at most 0.90 | 0.995 | in the DRAM band, pending the two open conditions |

## The profiles

Every profile stopped at its options: the driver named the section `WarpStateStatistics`, the file name, where the
identifier is `WarpStateStats`. No counter was read. The driver now resolves its options with `ncu --list-metrics` before
it locks a clock; that call exits 1 on the former name and 0 on the present one. Its `profiles` mode repeats the two profiled
clocks without the rates.

Next check: `blind_s19_ccd3_int8_residency.sh EVIDENCE_DIR OUT_DIR profiles`.
