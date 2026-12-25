# The 8-bit integer kernel with its matrices inside the L2 cache: results

Predictions: [PREDICTIONS-blind-s19-ccd3-int8-l2-residency.md](PREDICTIONS-blind-s19-ccd3-int8-l2-residency.md), committed
at c955b18ee with an addendum at 2f6a6f119, both before the run. Rates:
[blind-s19-ccd3-int8-l2-residency-rtx4070ti.json](blind-s19-ccd3-int8-l2-residency-rtx4070ti.json). Driver:
[blind_s19_ccd3_int8_residency.sh](blind_s19_ccd3_int8_residency.sh). The run took the RTX 4070 Ti behind its lock from
2026-12-25T08:09:19Z to 08:11:37Z for the rates, and from 18:50:33Z to 18:55:12Z for the profiles. Counters:
[blind-s19-ccd3-int8-l2-residency-profiles-rtx4070ti.json](blind-s19-ccd3-int8-l2-residency-profiles-rtx4070ti.json),
written and checked by [blind_s19_ccd3_int8_profiles.py](blind_s19_ccd3_int8_profiles.py) from the
[profiler's CSV files](blind-s19-ccd3-int8-l2-residency-profiles).

**Verdict: the DRAM reading holds.** Every registered condition holds, and R(2,048) = 0.995 lies in its band (at least 0.97).
With its matrices inside the L2 cache the kernel keeps its work per clock from 1,500 to 2,610 MHz, although the L2 clock lags
the SM clock over that range. The loss at n = 8,192 comes with the accesses that reach DRAM. Whether their latency or the
DRAM bandwidth sets it stays open.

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
| Same kernel at both sizes | `cutlass1x` IGEMM | one kernel name in all four profiles, `gemm_kernel_nolb` with `IgemmTraits` and a 32 x 64 x 64 tile; the CSV prints it without its namespace | holds |
| DRAM bytes per operation at n = 2,048 | at most a quarter of n = 8,192 | 0.126 at 1,500 MHz, 0.167 at 2,600 MHz | holds |
| R(2,048) | DRAM reading at least 0.97; L2 reading at most 0.90 | 0.995 | **DRAM reading** |

## The profiles

One product, the third of its process, with warm caches:

| Counter | 2,048 at 1,500 | 2,048 at 2,600 | 8,192 at 1,500 | 8,192 at 2,600 |
|---|---|---|---|---|
| DRAM bytes, read and written | 17.8 MB | 15.5 MB | 8.99 GB | 5.95 GB |
| L2 sector lookups from L1 that miss | 0 | 0 | 62 percent | 38 percent |
| SM cycles | 668,988 | 674,260 | 39,410,961 | 47,380,081 |
| Warp cycles per issued instruction | 4.50 | 4.50 | 4.93 | 6.02 |
| DRAM throughput, percent of peak | 8.1 | 12.0 | 69.6 | 66.4 |

- The cycle counts repeat the rates by a second route: cycles at 1,500 over 2,600 MHz are 0.992 at n = 2,048 and 0.832 at
  n = 8,192, against 0.995 and 0.825.
- The small product tests the L2 clock at the same load. It makes 1.125 (1,500 MHz) and 0.986 (2,600 MHz) times the L2 lookups
  per operation of the large one, so a limit set by the L2 clock would show at both sizes. This comparison was not registered.
- The L2 clock lags in this run too. No L2 clock was read, but lookups per second over the L2 throughput percentage give the
  growth of its peak rate: 1.49 for an SM clock 1.71 times higher at n = 2,048, a quotient of 0.873 (0.857 at n = 8,192;
  the sweep's clocks gave 0.885).

What the data leave open:

- **Latency or bandwidth.** The large product moves 342 GB/s at 1,500 MHz and 326 GB/s at 2,600 MHz, 66 to 70 percent of the peak.
  A nearly constant rate below the peak fits a fixed latency and also a bandwidth ceiling for this access pattern. A test needs a
  copy or read loop of the same pattern that measures that ceiling.
- **The stall split.** The predictions announced the warp latency by stall reason, to be read after the verdict. The profiler printed only
  the total: its sampling counter was missing, and the long-scoreboard ratio came in instructions per warp, not cycles. The total
  grows from 4.93 to 6.02 cycles per instruction, and its cause by stall reason is unread.
- **Counters of one column come from 15 runs of the program**, one per counter pass, with caches kept, so they carry the variance between
  runs. At n = 2,048 the DRAM reads are 12.8 MB at 1,500 MHz and 1.4 MB at 2,600 MHz without one missed lookup from L1; other
  traffic on the card or in the driver may cause them. They count against the limit and stay inside it.
- **The fall of the DRAM bytes** from 8.99 to 5.95 GB as the clock rises is measured and has no explanation here.
- The profiles ran 10.6 hours after the rates, in other processes on the same card, so no counter belongs to a timed row. The
  cycle ratios above repeat the rates' ratios within 0.8 percent.
- The profiler's SM clock at n = 2,048 is 2,563 MHz, 37 MHz below the 2,600 MHz lock. The registered clock condition concerns the
  rates, which meet it.

The first attempt at the profiles, at 08:10Z, stopped at a wrong section name and read no counter. The driver now resolves its
sections with `ncu --list-metrics` before it locks a clock; a wrong metric name still passes that check. After the run its reset was hardened
against a second signal, and its header now names the signals it covers.
