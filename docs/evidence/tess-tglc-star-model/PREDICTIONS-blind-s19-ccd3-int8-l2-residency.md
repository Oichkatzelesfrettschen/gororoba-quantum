# Predictions: the 8-bit integer kernel with its matrices inside the L2 cache

Written 2026-12-25T05:00:37Z, before any run of this record.

The locked-clock sweep (blind-s19-ccd3-int8-clock-gap-results.md) leaves two readings of why the 8-bit integer kernel does
less work per SM clock as the SM clock rises on the RTX 4070 Ti. Each access costs more SM cycles because the DRAM clock
is fixed, or because the L2 clock lags the SM clock. Clocks alone cannot separate them, since both ratios follow the
swept clock. This run removes DRAM instead of modeling it.

## Design

- The product of two n x n 8-bit matrices holds n^2 + n^2 bytes of input and 4 n^2 of output. At n = 2,048 that is 24 MiB,
  inside the card's 48 MiB L2 cache. At n = 8,192 it is 384 MiB.
- Locked SM clocks: 1,500, 2,000 and 2,600 MHz. At each: both sizes of `torch._int_mm`, and FP16 `torch.mm` at both sizes
  as the control, repeated for about 2 s with the SM clock sampled every 10 ms.
- At 1,500 and 2,600 MHz, Nsight Compute profiles both sizes: kernel name, DRAM bytes, L2 lookups that hit and miss,
  and the average warp latency split by stall reason.
- R(n) is the per-clock rate at 2,600 MHz over the rate at 1,500 MHz.

## Conditions, each of which voids the run when it fails

- The sampled median clock lies within 30 MHz of each lock; otherwise R uses the sampled clock and says so.
- Both sizes run the same `cutlass1x` IGEMM kernel.
- R(8,192) lies in 0.79 to 0.85, as in the sweep (380.7 / 463.7 = 0.82).
- DRAM bytes per operation at n = 2,048 are at most a quarter of those at n = 8,192. The profiler empties the caches
  before each launch, so the 24 MiB of first reads and final writes remain.
- FP16 at n = 8,192 holds its per-clock rate within 2 percent.

## Predictions

- **DRAM reading:** R(2,048) is at least 0.97.
- **L2 reading:** R(2,048) is at most 0.90. The L2-to-SM clock ratio falls from 0.971 to 0.859 over this range, a factor
  of 0.885.
- **Between 0.90 and 0.97:** neither reading alone holds, and both contribute.

The stall split carries no criterion. It is read after the verdict, to show which wait grows.

Known limit: the gap between launches is constant in time, so it costs more SM cycles at a higher clock and lowers
R(2,048). The FP16 row at n = 2,048 runs through the same launch path and measures that effect.

## Addendum, 2026-12-25T07:53:27Z, before any run of this record

The text above stands as first committed (c955b18ee). Three changes follow, and each replaces only the item it names.

1. **DRAM condition.** The first form could void the run by arithmetic. After a cache flush, one product at n = 2,048 moves
   at least its 24 MiB, which is 1.61 GB for the operations of one product at n = 8,192. The sweep measured 8.98 GB there
   at 1,500 MHz and 5.3 to 6.9 GB above it, so the ratio would read 0.18 to 0.30 against the limit of 0.25 with every
   later access inside the cache. The profiles now keep the caches (`--cache-control none`), replay the whole program
   for each counter pass (`--replay-mode application`), so no buffer is restored between passes, and read the third
   product. The limit stays: DRAM bytes per operation at n = 2,048 at most a quarter of those at n = 8,192, at both
   clocks. The profile then shows the state the timed loop runs in.
2. **FP16 at n = 2,048.** Let F be its per-clock rate at 2,600 MHz over that at 1,500 MHz. Launch gaps lower F and
   R(2,048) alike.
   - F at least 0.98: the bands above apply to R(2,048).
   - F below 0.98: the bands apply to R(2,048) and to R(2,048) / F, and a verdict needs both in one band. Otherwise the
     run is undecided. The quotient overcorrects when the FP16 product is the shorter of the two, so the pair brackets
     the corrected value; when the FP16 product is the longer, the run is undecided.
3. **Spread.** Host load on this machine varies. When the five repeats of an n = 2,048 row differ by more than 3 percent
   from smallest to largest, that row is undecided.
