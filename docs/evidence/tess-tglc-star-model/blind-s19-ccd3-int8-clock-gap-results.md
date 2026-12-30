# The 8-bit integer per-clock gap is the clock each row ran at

Predictions: [PREDICTIONS-blind-s19-ccd3-int8-clock-gap.md](PREDICTIONS-blind-s19-ccd3-int8-clock-gap.md).
- Committed before any run: 91fd56323.
- Revised after the RTX 4070 Ti runs and before any RTX 4090 result: 0d789056d. The revision quotes the finished 4070
  Ti runs; their JSON records were committed 87 s later (e912233e5), and the RTX 4090 records came after both
  (01889ee22). The JSON records carry no wall-clock time, so commit times set the order.

Measured 2026-12-25 between 00:04 and 00:14 UTC, with `blind_s19_ccd3_gpu_alu_rates.py --int8-reps 120 --sample-ms
10` and `blind_s19_ccd3_int8_kernel_probe.py` under Nsight Compute with clock control off.
- RTX 4070 Ti: torch 2.16.0 on CUDA 13.5, on the build host. Nsight Compute ran under sudo there, since the driver
  restricts profiling counters to administrators.
- RTX 4090 Laptop GPU: torch 2.16.0+cu132, on the CachyOS WSL distribution of the compute workstation, on AC power.
- Locked runs used `nvidia-smi -lgc 1500,1500`, reset with `-rgc` right after each run.

The RTX 4070 Ti runs shared the card with another session's job, which held 3.2 GB at about 1 percent load (owner
override, 2026-12-25). Against the idle-card record of 2026-12-24
([blind-s19-ccd3-wide-u5-rtx4070ti-streamed.json](blind-s19-ccd3-wide-u5-rtx4070ti-streamed.json)):
- The shared unlocked run matches it within 1 percent on 11 of 15 rows, including the 8-bit integer row (376.5
  against 373.5).
- It falls short on three rows: `int32_imad` (0.903), `bf16x2_fma` (0.969) and `sfu_sin` (0.989).
- It exceeds it on one: `matmul_fp32` (1.041).

## Finding

The 25 percent gap of the U5 records (468.0 against 373.5 operations per SM per clock) comes from the two cards
running the 8-bit row at different clocks: 1,545 MHz on the RTX 4090 Laptop GPU and 2,640 MHz on the RTX 4070 Ti.
- Both cards run one kernel, `cutlass1x::gemm_kernel_nolb` with `IgemmTraits` and a 32 x 64 x 64 tile.
- On the RTX 4070 Ti, between 1,500 and 2,640 MHz, that kernel's work per SM clock falls 19 percent as the clock
  rises.
- At a common locked 1,500 MHz the two cards agree within 1 percent.
- The RTX 4090 Laptop GPU holds 466 to 467 at 1,500, 1,545 and 1,947 MHz. It shows no fall over that range.

| Run | RTX 4090 Laptop GPU | RTX 4070 Ti | Ratio |
|---|---|---|---|
| 8-bit integer, unlocked (sampled SM clock) | 467.0 (1,545 MHz) | 376.5 (2,640 MHz) | 1.240 |
| 8-bit integer, locked at 1,500 MHz | 466.6 | 463.3 | 1.007 |
| 8-bit floating point, unlocked | 990.3 (2,040 MHz) | 979.3 (2,820 MHz) | 1.011 |
| 8-bit floating point, locked at 1,500 MHz | 986.3 | 972.0 | 1.015 |
| FP16 tensor, locked at 1,500 MHz | 495.0 | 491.4 | 1.007 |
| FP32 FMA, locked at 1,500 MHz | 199.9 | 198.8 | 1.005 |
| 8-bit integer, Nsight Compute, cycles counted | 466.1 (1,947 MHz) | 369.4 to 386.0 (2,616 MHz) | |

Records:
- RTX 4090 Laptop GPU: [unlocked](blind-s19-ccd3-int8-clock-gap-rtx4090-unlocked.json),
  [locked](blind-s19-ccd3-int8-clock-gap-rtx4090-locked1500.json), [Nsight Compute](blind-s19-ccd3-int8-clock-gap-rtx4090-ncu.json).
- RTX 4070 Ti: [unlocked](blind-s19-ccd3-int8-clock-gap-rtx4070ti-unlocked.json),
  [locked](blind-s19-ccd3-int8-clock-gap-rtx4070ti-locked1500.json), [Nsight Compute](blind-s19-ccd3-int8-clock-gap-rtx4070ti-ncu.json).
- Each unlocked 8-bit integer row rests on more than 1,000 clock samples at 10 ms.

Locked over unlocked per-clock rate, every row:
- **RTX 4090:** every row lies within 2 percent (0.996 to 1.020).
- **RTX 4070 Ti:**
  - `tensor_int8`: 1.231.
  - `int32_imad`: 1.105 and `bf16x2_fma`: 1.031. The idle-card record accounts for both: its `int32_imad`
    reads 63.17 at 2,820 MHz against 63.06 locked, and its `bf16x2_fma` 246.9 against 246.8 locked. The
    shared-card unlocked run depressed them.
  - `matmul_fp64`: 0.834. The unlocked run equals the idle record (3.45), so this is a lower locked rate,
    unexplained. The locked run also shared the card, and that load can account for it.
  - Every other row lies in 0.966 to 1.014.

## Prediction scoring

- **H1, the sampled clock misses the clock the work ran at: refuted, though both of its stated predictions held.**
  - The 4090 probe's clock, 1,947 MHz, exceeds the predicted 1,854.
  - The locked ratio, 1.007, lies in the [0.95, 1.05] band. Both cards' locked median sampled clocks read 1,500 MHz,
    inside the registered 30 MHz condition.
  - The pre-registered H1 test did not separate the cases. The probe times one 16 ms product alone under the
    profiler, so it reads a burst clock and not the sustained clock of the 2.4 s timed runs.
  - The check that refutes H1 was not pre-registered. On the 4090 the profiler counts 31.04 million SM cycles a
    product at 1,947 MHz, and the locked run implies 31.01 million at 1,500 MHz, so cycles a product do not depend on
    the clock there. The unlocked run's 20.05 ms a product then implies 1,548 MHz from the profiler's count and 1,546 MHz
    from the locked run's, against 1,545 MHz sampled. On the
    4070 Ti the profiler's clock, 2,616 MHz, lies within 1 percent of the sampled 2,640 MHz.
- **H2, different kernels on the two hosts: rejected.** Nsight Compute names the same kernel on both cards.
- **H3, the two parts differ in work per cycle at a common clock: rejected.** H3's registered prediction, a locked
  ratio outside the band, failed at 1.007. The prediction record gives H3 no separate rejection clause.
- **Control: holds.** The 8-bit floating-point locked ratio of 1.015 lies inside the band, so the lock runs stand.
- **H4, the revision written after the 4070 Ti runs: its 4090 predictions held, and its rejection clause did not
  fire.**
  - Judgment made after the runs, not a registered criterion: the 4090 result was a weak test of H4. Its unlocked
    8-bit run already sat at 1,545 MHz, so locking it at 1,500 moved its clock by 3 percent.
  - The 4090 run did test H3, which was still open at revision time and predicted a ratio outside the band.
  - In these runs, H4's clock dependence rests only on the two 4070 Ti runs that suggested it. The locked-clock
    sweep below tests it at fresh clocks.

## Mechanism, measured and hypothesized

The speed-of-light profile of the RTX 4070 Ti 8-bit integer kernel
([Nsight Compute record](blind-s19-ccd3-int8-clock-gap-rtx4070ti-ncu.json), runs `sol-unlocked` and `sol-locked1500`):

Two profiled launches each run; the two launches agree within the ranges given.

| Measure | Unlocked | Locked at 1,500 MHz |
|---|---|---|
| SM clock (cycle counter) | 2,557 to 2,632 MHz | 1,500 MHz |
| L2 clock | 2,242 to 2,308 MHz | 1,455 to 1,458 MHz |
| L2 clock over SM clock | 0.877 | 0.970 to 0.972 |
| DRAM clock | 10.24 GHz | 10.24 GHz |
| SM throughput | 76.8 to 76.9 percent | 94.0 percent |
| DRAM throughput | 69.0 to 70.0 percent | 69.4 to 69.5 percent |
| SM cycles per product | 49.1 to 49.4 million | 39.4 million |

One reading: unlocked, the L2 clock runs at 0.877 of the SM clock, against 0.970 to 0.972 when locked at 1,500 MHz, and the
DRAM clock is fixed. So at the high unlocked clock each memory access costs more SM cycles, and the small-tile kernel
with 64 threads a block cannot hide them.
- Limit: the L2-to-SM clock ratio changes 0.970 / 0.877 = 1.106-fold, while cycles per product grow 49.09 / 39.41
  = 1.246-fold. The L2 ratio alone can carry at most about 43 percent of the loss.
- Rival: DRAM latency counted in SM cycles. The DRAM clock is fixed and the SM clock rises 1.734-fold, so 33.5
  percent of the locked cycles exposed to DRAM reproduce the 1.246-fold growth. The rival predicts about 417 a
  clock at a locked 2,000 MHz, where the L2 reading predicts about 463.
- The 4090's probe keeps 466.1 a cycle at 1,947 MHz. It records no L2 or DRAM clock, so it fits either reading.
- Against: the two unlocked launches show the L2 clock rising with the SM clock (2,242 to 2,308 MHz) at a fixed ratio.
  An earlier draft of this record read a plateau near 2.24 GHz, and these launches do not show one. The sweep
  prediction committed before this correction keeps that plateau as its stated test.
- Against: DRAM throughput reads about 69 percent at both clocks, although the duration differs 1.39- to 1.43-fold. The
  profile therefore does not show which memory level stalls the kernel. Equal percentages over durations 1.39- to
  1.43-fold apart would mean 1.39 to 1.43 times the DRAM traffic a product when locked, which neither reading
  predicts. The Nsight
  Compute Profiling Guide states that a throughput metric returns the largest percentage of its constituent counters,
  so the percentage need not measure bytes.
- The locked-clock sweep on the RTX 4070 Ti from 1,500 to 2,800 MHz ran with its predictions committed first
  (cf3bec1c8, and an addendum naming the DRAM rival); its result is in the "Sweep" section below. It reads the L2-to-SM
  clock ratio and the DRAM bytes per product at each step. The 2,000 MHz step separates the two readings: about 417
  for the DRAM rival, about 463 for the L2 reading.

## Consequence for the wide route

Through `torch._int_mm`, the 8-bit integer path gives 463 to 467 operations per SM per clock on the two cards at
1,500 MHz. The 8-bit floating-point path gives 972 to 990 at every clock measured on either card. Per clock, 8-bit floating
point carries 2.1 times the 8-bit integer rate at 1,500 MHz. On the RTX 4070 Ti between 1,500 and 2,640 MHz, the
integer rate falls further as the clock rises.

## Sweep on the RTX 4070 Ti, 2026-12-25

Measured 00:52 to 01:00 UTC on an idle card, after the GPU lock freed, with no override
([blind-s19-ccd3-int8-clock-sweep-rtx4070ti.json](blind-s19-ccd3-int8-clock-sweep-rtx4070ti.json), script [blind_s19_ccd3_int8_clock_sweep.sh](blind_s19_ccd3_int8_clock_sweep.sh)).
- Predictions: the "Sweep" section (cf3bec1c8) and its addendum (f1ef82d2c, values corrected in 3eafdb7d2), both
  committed before the first step.
- The clock was reset after every step. After the last it read 2,835 MHz unlocked (the record's `after_reset`).
- The run used an earlier copy of the committed script, with the EXIT trap alone and no `ncu` timeout, under bash.
  The signal traps and the timeout were added after the run and have not run against the card.
  - With stub `sudo`, `nvidia-smi` and `python3`, one HUP, INT, QUIT, ABRT, PIPE or TERM during a step ends in the
    reset under bash and under dash. The copy that ran leaves the clock locked on each of the six under dash.
  - The `ncu` timeout itself is not tested.
- The sweep section compares the L2 clock with "the SM clock" and names no counter. The table's L2-to-SM ratio divides
  by the SpeedOfLight section's `SM Frequency`, which tracks each lock within 10 MHz from 1,500 to 2,600 MHz; that
  choice was made after the runs.
  - The section file of ncu 2026.4.1 defines `SM Frequency` as `gpc__cycles_elapsed.avg.per_second`. It equals the
    section's elapsed cycles over its duration within 0.15 percent at all 16 launches.
  - The other counter, `sm__cycles_elapsed.avg.per_second` ("the cycle counter" below), reads 0.93 to 1.08 of it and
    differs between a step's two launches by up to 329 MHz. hypothesis: its cycles and its time come from different
    replay passes. The scoring below gives both readings.

| Lock (sampled median) | 8-bit integer | vs L2 reading, 463 | vs DRAM rival | fp8, fp16 over their 1,500 MHz rates | L2 clock | L2 over SM | DRAM GB a product |
|---|---|---|---|---|---|---|---|
| 1,500 (1,500) | 463.7 | +0.2 percent | 463, +0.1 percent | 1.000, 1.000 | 1,457 MHz | 0.971 | 8.98 to 8.98 |
| 1,800 (1,800) | 453.4 | -2.1 percent | 434, +4.4 percent | 0.975, 1.002 | 1,740 MHz | 0.967 | 7.77 to 8.85 |
| 2,000 (2,010) | 421.7 | -8.9 percent | 417, +1.2 percent | 1.007, 1.001 | 1,860 MHz | 0.925 | 6.63 to 6.92 |
| 2,150 (2,160) | 414.3 | -10.5 percent | 405, +2.4 percent | 1.007, 0.995 | 1,965 MHz | 0.910 | 5.84 to 5.94 |
| 2,250 (2,250) | 407.5 | -12.0 percent | 397, +2.7 percent | 1.006, 1.001 | 2,010 MHz | 0.893 | 6.32 to 6.47 |
| 2,400 (2,400) | 397.8 | -14.1 percent | 386, +3.1 percent | 1.007, 0.999 | 2,099 MHz | 0.876 | 5.26 to 6.77 |
| 2,600 (2,610) | 380.7 | -17.8 percent | 372, +2.4 percent | 1.006, 0.993 | 2,228 to 2,232 MHz | 0.859 | 5.94 to 6.10 |
| 2,800 (2,610) | 377.9 | -18.4 percent | 371, +1.8 percent (at 2,610) | 1.007, 0.998 | 2,366 to 2,374 MHz | 0.863 | 6.02 to 6.48 |

The DRAM-rival column evaluates the committed formula 463.3 / (1 + 0.335 (f / 1,500 - 1)). The 2,800 MHz step held
2,610 MHz, so it is evaluated there, as the sweep section states for a step more than 30 MHz off its lock.

Scoring against the registered criteria:
- **L2 reading, per-step criteria: the verdict depends on which SM clock divides.**
  - With `SM Frequency`, they hold and neither rejection clause fires. The steps with a ratio of at least 0.95 are
    1,500 and 1,800 MHz, both within 3 percent of 463 (+0.2 and -2.1 percent). The steps below 0.90 are 2,250 MHz and
    up, all below 440. The 2,000 and 2,150 MHz steps (0.925 and 0.910) lie between the thresholds.
  - With the cycle counter, launch-by-launch, the first rejection clause fires. At 2,000 MHz launch 1 reads 0.977, and
    the rate lies 8.9 percent below 463, more than the 5 percent the clause allows. Launch 0 of that step reads 0.893.
- **L2 plateau: rejected.** The prediction was a plateau within 5 percent of 2,242 MHz at every step of 2,400 MHz and
  above. It fails at 2,400 (2,099 MHz, -6.4 percent) and at 2,800 (about 2,370 MHz, +5.7 percent).
- **Separating step: favors the DRAM rival.** At 2,000 MHz the rate, 421.7, lies within 3 percent of the rival's 417
  (+1.2 percent) and not within 3 percent of 463 (-8.9 percent).
- **Control: fails at one step.** The registered control requires the fp8 and FP16 rows to stay within 2 percent of
  their 1,500 MHz rates at every step. It fails at 1,800 MHz, where fp8 reads 0.975 (-2.5 percent). Elsewhere fp8 lies
  within 0.74 percent and FP16 within 0.70 percent.

Read after the runs, not registered:
- **The rival fits the other steps closely.** Excluding the 1,800 MHz step, where the control failed, the rival lands
  within 3.11 percent at every step, always above its value. The registered 3 percent band applies only at the
  2,000 MHz step.
- **The L2 clock rises with every step**, from 1,457 to about 2,370 MHz.
- **Under `SM Frequency`, the L2 ratio alone cannot produce the fall.** If the L2-to-SM ratio set the per-clock rate
  alone, the rate could fall no lower than 463.3 x (ratio / 0.971). With `SM Frequency` that floor exceeds the measured
  rate at every step from 2,000 MHz up: 441 against 422 at 2,000 MHz, and 412 against 378 at 2,800 MHz.
  - With the cycle counter the argument fails at 3 of those 12 launches, where the floor lies below the measured rate:
    401 against 414 at 2,150 MHz, 392 against 398 at 2,400 MHz, and 379.7 against 380.7 at 2,600 MHz.
- **Unexplained:** DRAM bytes a product fall as the clock rises, from 8.98 GB at 1,500 MHz to 5.3 to 6.9 GB from
  2,000 MHz up. Neither reading predicts it. It agrees with the 1.39- to 1.43-fold traffic inferred above from equal
  DRAM throughput percentages.

Result: on the RTX 4070 Ti the 8-bit integer kernel's work per SM clock falls steadily from about 1,800 MHz up.
- By the registered criteria, the committed DRAM-latency formula wins the separating step, and the L2 plateau is
  rejected.
- By the registered per-step criteria, the L2 reading holds under one SM clock and is rejected under the other.
- Read after the runs: the formula follows the fall within about 3 percent at the other steps whose control holds.
  Under `SM Frequency`, the L2 clock's share is too small to carry the fall alone.
- Open: the falling DRAM bytes a product, and the 1,800 MHz step.
- Limit: clocks and throughput percentages do not show where the stall cycles go. The sweep separates the two readings
  by the shape of the curve alone, and no stall counter was read. The later run with the matrices inside the L2 cache
  separates them by removing the DRAM accesses: the DRAM reading holds, with latency and bandwidth not told apart
  ([blind-s19-ccd3-int8-l2-residency-results.md](blind-s19-ccd3-int8-l2-residency-results.md)).
