# The 8-bit integer per-clock gap: a clock-dependent kernel, not a clock-sampling error

Predictions: [PREDICTIONS-blind-s19-ccd3-int8-clock-gap.md](PREDICTIONS-blind-s19-ccd3-int8-clock-gap.md), committed
before any run (91fd56323), with a revision committed after the RTX 4070 Ti runs and before any RTX 4090 result
(0d789056d). Measured 2026-12-25 between 00:04 and 00:14 UTC, with `blind_s19_ccd3_gpu_alu_rates.py --int8-reps 120
--sample-ms 10` and `blind_s19_ccd3_int8_kernel_probe.py` under Nsight Compute with clock control off. The RTX 4070
Ti ran torch 2.16.0 on CUDA 13.5 on the build host; the RTX 4090 Laptop GPU ran torch 2.16.0+cu132 on the CachyOS
WSL distribution of the compute workstation, on AC power. Locked runs used `nvidia-smi -lgc 1500,1500`, reset with
`-rgc` right after each run.

## Finding

The 25 percent gap of the U5 records (468.0 against 373.5 operations per SM per clock) comes from the two cards running
the 8-bit row at different clocks: 1,545 MHz on the RTX 4090 Laptop GPU and 2,640 MHz on the RTX 4070 Ti. Both cards
run one kernel, `cutlass1x::gemm_kernel_nolb` with `IgemmTraits` and a 32 x 64 x 64 tile. That kernel's work per SM
clock falls as the SM clock rises, which no other row does. At a common locked 1,500 MHz the two cards agree within 1
percent.

| Run | RTX 4090 Laptop GPU | RTX 4070 Ti | Ratio |
|---|---|---|---|
| 8-bit integer, unlocked (sampled SM clock) | 467.0 (1,545 MHz) | 376.5 (2,640 MHz) | 1.240 |
| 8-bit integer, locked at 1,500 MHz | 466.6 | 463.3 | 1.007 |
| 8-bit floating point, unlocked | 990.3 (2,040 MHz) | 979.3 (2,820 MHz) | 1.011 |
| 8-bit floating point, locked at 1,500 MHz | 986.3 | 972.0 | 1.015 |
| FP16 tensor, locked at 1,500 MHz | 495.0 | 491.4 | 1.007 |
| FP32 FMA, locked at 1,500 MHz | 199.9 | 198.8 | 1.006 |
| 8-bit integer, Nsight Compute, cycles counted | 466.1 (1,947 MHz) | 369.4 to 386.0 (2,616 MHz) | |

Records:
- RTX 4090 Laptop GPU: [unlocked](blind-s19-ccd3-int8-clock-gap-rtx4090-unlocked.json),
  [locked](blind-s19-ccd3-int8-clock-gap-rtx4090-locked1500.json), [Nsight Compute](blind-s19-ccd3-int8-clock-gap-rtx4090-ncu.json).
- RTX 4070 Ti: [unlocked](blind-s19-ccd3-int8-clock-gap-rtx4070ti-unlocked.json),
  [locked](blind-s19-ccd3-int8-clock-gap-rtx4070ti-locked1500.json), [Nsight Compute](blind-s19-ccd3-int8-clock-gap-rtx4070ti-ncu.json).
- Each unlocked 8-bit integer row rests on more than 1,000 clock samples at 10 ms.

On the RTX 4070 Ti, the 8-bit integer throughput rises 1.43-fold from 1,500 to 2,640 MHz while the clock rises
1.76-fold. Every other row keeps its per-clock rate within 1 percent across the two clocks.

## Prediction scoring

- **H1, the sampled clock misses the clock the work ran at: refuted, though both of its stated predictions held.**
  - The 4090 probe's clock, 1,947 MHz, exceeds the predicted 1,854.
  - The locked ratio, 1.007, lies in the [0.95, 1.05] band.
  - The pre-registered H1 test did not separate the cases. The probe times one 16 ms product alone under the
    profiler, so it reads a burst clock and not the sustained clock of the 2.4 s timed runs.
  - The check that refutes H1 was not pre-registered. The profiler's cycle count gives work per cycle with no clock
    reading in it, and it equals the sampled-clock figure: 466.1 against 467.0 on the 4090. On the 4070 Ti, the
    profiler's clock (2,616 MHz) lies within 1 percent of the sampled 2,640 MHz.
- **H2, different kernels on the two hosts: rejected.** Nsight Compute names the same kernel on both cards.
- **H3, the two parts differ in work per cycle at a common clock: rejected.** The locked ratio of 1.007 lies inside
  the band.
- **Control: holds.** The 8-bit floating-point locked ratio of 1.015 lies inside the band, so the lock runs stand.
- **H4, the revision written after the 4070 Ti runs, on fresh 4090 evidence: every prediction held.**
  - The locked 4090 rate, 466.6, lies in [440.1, 486.5].
  - The unlocked rate, 467.0 at 1,545 MHz, lies within 5 percent of 468.0, at a clock within 100 MHz of 1,545.
  - The kernel is a `cutlass1x` IGEMM.

## Mechanism, measured and hypothesized

The speed-of-light profile of the RTX 4070 Ti 8-bit integer kernel
([Nsight Compute record](blind-s19-ccd3-int8-clock-gap-rtx4070ti-ncu.json), runs `sol-unlocked` and `sol-locked1500`):

| Measure | Unlocked | Locked at 1,500 MHz |
|---|---|---|
| SM clock | 2,601 MHz | 1,500 MHz |
| L2 clock | 2,242 MHz | 1,455 MHz |
| DRAM clock | 10.24 GHz | 10.24 GHz |
| SM throughput | 76.9 percent | 94.0 percent |
| DRAM throughput | 69.0 percent | 69.4 percent |
| SM cycles per product | 49.1 million | 39.4 million |

Hypothesis: the L2 clock stops following the SM clock near 2.24 GHz, and the DRAM clock is fixed. Above that point each
memory access costs more SM cycles, and the small-tile kernel with 64 threads a block cannot hide them, so the SMs run
at 77 percent of their peak.
- Support: the 4090's probe at 1,947 MHz, below that point, keeps 466.1 a cycle.
- Unsettled: the profile does not show which memory level stalls the kernel. DRAM throughput reads about 69 percent at
  both clocks.
- Next check, not run: a locked-clock sweep on the RTX 4070 Ti from 1,500 to 2,800 MHz. The hypothesis predicts the
  8-bit integer per-clock rate stays near 463 up to about 2.24 GHz and falls above it, while the L2 clock flattens there.

## Consequence for the wide route

Through `torch._int_mm`, the 8-bit integer path gives about 467 operations per SM per clock at 1,500 MHz on both
cards. The 8-bit floating-point path gives 972 to 990 at every clock measured. Per clock, 8-bit floating point
carries 2.1 times the 8-bit integer rate on these two cards. The integer rate also falls further at high SM clocks.
