# Predictions: the 8-bit tensor per-clock gap between two Ada GPUs

Written 2026-12-24T23:55:05Z, before any run below. The streamed 8-bit tensor row of `blind_s19_ccd3_gpu_alu_rates.py` reads
467.99 operations per SM per clock on the RTX 4090 Laptop GPU (76 SMs, median sampled SM clock 1,545 MHz over 238
samples, `blind-s19-ccd3-wide-u5-rtx4090-streamed.json`) and 373.49 on the RTX 4070 Ti (60 SMs, 2,640 MHz over 223
samples, `blind-s19-ccd3-wide-u5-rtx4070ti-streamed.json`), a ratio of 1.253. Both cards are compute capability 8.9.
The 8-bit floating-point row of the same records agrees (980.2 and 974.7, ratio 1.006) and serves as the control.

## Hypotheses

- H1, clock: the sampled SM clock of the 4090's 8-bit row differs from the clock the work ran at.
- H2, library: the two hosts run different cuBLAS 8-bit kernels (torch 2.16.0+cu132 on the laptop, torch 2.16.0 on
  CUDA 13.5 on the build host), and the kernels differ in work per cycle.
- H3, hardware: one kernel, and a work-per-cycle difference between the two parts at a common clock.

## Runs, on each card

- U: `blind_s19_ccd3_gpu_alu_rates.py --int8-reps 120 --sample-ms 10`, clocks unlocked.
- N: `blind_s19_ccd3_int8_kernel_probe.py` under `ncu --clock-control none --launch-skip` past the two warm
  products, metrics `sm__cycles_elapsed.avg` and `gpu__time_duration.sum` and the kernel names of one product.
- L: run U again with the SM clock locked at 1,500 MHz (`nvidia-smi -lgc 1500,1500`, reset with `-rgc` at once
  after the run; the laptop on AC power).

## Predictions and what rejects each

- H1 predicts: in N the 4090's effective clock (cycles over duration) exceeds 1.2 x 1,545 = 1,854 MHz, and in L the
  8-bit per-clock ratio of the two cards lies in [0.95, 1.05]. H1 is rejected when the L ratio lies outside that band
  while both cards' L median sampled clocks lie within 30 MHz of 1,500, or when N's 4090 effective clock lies within
  5 percent of U's sampled median.
- H2 predicts: N names different kernels on the two cards, and the per-cycle rate from N (2 n^3 over SMs x cycles)
  differs by more than 5 percent. H2 is rejected when N names the same kernels on both cards.
- H3 predicts: N names the same kernels, and the L ratio lies outside [0.95, 1.05].
- Control: the 8-bit floating-point ratio in L lies in [0.95, 1.05]; otherwise the lock run is void.
- Prior, recorded before the runs: H2 most likely, then H3, then H1, since U's 4090 clock already rested on 238
  samples at 50 ms and the 8-bit floating-point control agrees.

## Revision after the RTX 4070 Ti runs, 2026-12-25T00:08:48Z, before any RTX 4090 result

The original predictions above stand as written. The 4070 Ti runs (U, N and L) ended before this revision, and no
4090 run had produced a result. On the 4070 Ti the 8-bit integer row reads 376.5 operations per SM per clock unlocked
(2,640 MHz sampled; Nsight Compute cycles over duration 2,616 MHz) and 463.3 at the locked 1,500 MHz, while the
8-bit floating-point, FP16 tensor and FP32 rows keep their per-clock rates within 1 percent across the two clocks. The
kernel is `cutlass1x::gemm_kernel_nolb` with `IgemmTraits` and a 32 x 64 x 64 tile. H1 is rejected on this card:
the sampled clock agrees with the cycle count within 1 percent.

H4, a revision: the 8-bit integer kernel is held by a limit outside the SM clock domain, so its work per SM clock
falls as the SM clock rises, and the gap of the original records is the two cards' different clocks during that
row (1,545 MHz against 2,640 MHz).

H4 predicts, on fresh 4090 evidence:
- The 4090's L 8-bit integer per-clock rate lies within 5 percent of 463.3, in [440.1, 486.5].
- The 4090's U 8-bit integer per-clock rate lies within 5 percent of 468.0 at a sampled clock within 100 MHz of
  1,545 MHz.
- The 4090's N names a `cutlass1x` IGEMM kernel.

H4 is rejected when the 4090's L rate lies outside [440.1, 486.5] while its L median sampled clock lies within 30
MHz of 1,500.

## Sweep on the RTX 4070 Ti, 2026-12-25T00:31:31Z, before any sweep step

The owner approved the sweep on an idle card (2026-12-25, question tool). It queues behind the build host GPU lock,
with no override.
- Steps: SM clock locked at 1,500, 1,800, 2,000, 2,150, 2,250, 2,400, 2,600 and 2,800 MHz.
- At each step: `blind_s19_ccd3_gpu_alu_rates.py --int8-reps 120 --sample-ms 10`, then the probe under
  `ncu --clock-control none` with the SpeedOfLight section and the SM, L2 and DRAM clock counters, then `-rgc`.
- A step whose int8 median sampled clock lies more than 30 MHz from its lock is reported at its sampled clock.

The L2 reading (H4, mechanism) predicts:
- The 8-bit integer per-clock rate stays within 3 percent of 463 at every step where the L2 clock is at least 0.95
  of the SM clock.
- That rate falls below 440 at every step where the L2 clock is below 0.90 of the SM clock.
- The L2 clock stops rising near 2.24 GHz: within 5 percent of 2,242 MHz at every step of 2,400 MHz and above.
- The 8-bit floating-point and FP16 tensor rows stay within 2 percent of their 1,500 MHz per-clock rates at every
  step (control).

The L2 reading is rejected by either of these:
- the 8-bit integer rate falls more than 5 percent below 463 at a step where the L2 clock is at least 0.95 of the SM
  clock;
- the 8-bit integer rate stays within 5 percent of 463 at a step where the L2 clock is below 0.90 of the SM clock.

## Sweep addendum, 2026-12-25T00:40:49Z, before any sweep step

A review of the mechanism names a rival to the L2 reading: DRAM latency counted in SM cycles.
- The DRAM clock stays at 10.24 GHz, so a DRAM access costs SM-clock-proportional cycles.
- If 33.5 percent of the locked 1,500 MHz cycles are exposed to DRAM, the rival reproduces the measured 1.246-fold
  growth in cycles per product.
- The L2 reading cannot carry the whole loss alone: the L2-to-SM clock ratio changes 1.106-fold.

The rival predicts an 8-bit integer per-clock rate of 463.3 / (1 + 0.335 (f / 1,500 - 1)) at a locked clock of f MHz.
At the sweep steps that is 463 (1,500), 434 (1,800), 417 (2,000), 405 (2,150), 397 (2,250), 386 (2,400), 372 (2,600)
and 359 (2,800). These values were corrected before any sweep step; the formula is unchanged.

The sweep step at 2,000 MHz separates the two readings:
- a rate within 3 percent of 417 there supports the rival;
- a rate within 3 percent of 463 supports the L2 reading.

Each sweep step adds `dram__bytes.sum` to the profile, to give the DRAM bytes per product.
