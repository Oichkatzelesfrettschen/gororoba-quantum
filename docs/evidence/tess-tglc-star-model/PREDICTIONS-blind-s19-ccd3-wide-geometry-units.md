# Wide geometry units: predictions before the runs

Status: predictions, committed before any run they name. They test candidates C12, C10 and C1 of the
[decomposition note](blind-s19-ccd3-wide-decomposition.md) and two open measurements of that note, the gather profile
and the 8-bit integer tensor clock. Each unit runs on one GPU in 1 to 10 minutes. The baseline for every geometry unit
is `wide-fused-unit/geometry.cu` at 23634879c built with `nvcc -O3 -arch=sm_89`, on the wide strip root and binned
sector 19 field of the census.

## U1. C12, division-free Kepler nodes

Input. `geometry.cu` with each Stumpff denominator `(2k + 3)(2k + 4)` and `(2k + 4)(2k + 5)` replaced by a
multiplication by its reciprocal, a compile-time constant, and the Newton step unchanged; the build is otherwise
identical.

Measurement. `blind_s19_ccd3_wide_fused_unit.py geometry` on slabs 1 and 3 (32,768 Halton members each) for both
builds; Nsight Compute on `kepler_nodes` during the member count's slab 5 (RTX 4070 Ti, locked clock as Nsight sets it):
`gpu__time_duration.sum`, `smsp__thread_inst_executed_per_inst_executed.ratio`, and the count of `MUFU.RCP64H` in the
SASS.

Prediction. Every strip and sector 19 reads 0 rounding changes against TorchTracker and admission decisions stay equal,
as for the baseline; `kepler_nodes` falls at least twofold; threads a warp instruction rise above 24; reciprocal seeds
fall from 36 to at most 8. Falsifier: a rounding change or a changed decision, or a speedup under 1.5. Threads a warp
instruction staying near 9 with the speedup met would refute the slow-path mechanism and keep the division count as
the cause.

## U2. C10, single-precision geometry with a double-precision guard

Input. A float32 build of the two geometry kernels (Kepler, interpolation, projection) whose admission mode flags each
member whose float32 largest distance lies within a guard g of `ADMIT_PX`, and whose track mode flags each member with
a coordinate within g of a half-integer; flagged members rerun through the float64 kernels. g is fixed at 0.01 px
before the run.

Measurement. The geometry unit's comparison against TorchTracker on slabs 1 and 3 (32,768 members each): rounding
changes, admission decisions, the flagged fraction, and microseconds a member against the float64 build of U1 or, if U1
fails, of the baseline. The float32 error of the unflagged members is reported as the largest absolute pixel difference.

Prediction. 0 rounding changes and equal decisions; flagged fraction under 5 percent of members in admission mode; the
admission unit falls at least fourfold; the largest float32 pixel error stays under 0.003 px. Falsifier: any changed
decision or rounded pixel, a speedup under 4, or a float32 error above g (which would void the guard).

## U3. C1, device row intervals on slab 3

Input. A device enumeration that, for each lattice row along axis 0 of the census lattice of slab 3, solves the affine
prefilter's per-bin quadratic and the twelve cube half-spaces for the row's integer interval, widened by one cell and
then filtered by the census's single-cell prefilter expression, after a tile pass that drops tiles whose bound misses
the radius.

Measurement. The set of cells passing the single-cell prefilter, and the admitted keys, against `enumerate_slab` on the
same lattice box of the e2e unit (slab 3, box 30, median center), and the enumeration time against its host splitting
time.

Prediction. The two prefilter-pass sets and the admitted key sets are identical, and the device enumeration takes under
a tenth of the host splitting time. Falsifier: any cell in one set and not the other, or a time above half the host's.

## U4. The gather profile

Measurement. Nsight Compute on the gather kernel of the dense block (slab 3, half-width 4) on the RTX 4070 Ti: L1 and L2
hit rates, DRAM throughput as a fraction of peak, and the issue-limited and memory-limited fractions.

Prediction (hypothesis). The gather is L2-resident: L2 hit rate at least 80 percent and DRAM throughput under 30 percent
of peak, so the 0.57 to 0.60 ns unit is set by L1 and load-store issue, not by device memory. Falsifier: L2 hit rate
under 50 percent or DRAM throughput above 60 percent.

## U5. The 8-bit integer tensor clock

Measurement. The tensor rows of `blind_s19_ccd3_gpu_alu_rates.py` on both GPUs with the 8-bit integer product repeated
until its run lasts at least 2 s, the SM clock sampled every 50 ms as now, and Nsight Compute naming the kernel
`torch._int_mm` launches on the RTX 4070 Ti.

Prediction (hypothesis). The two GPUs' per-clock figures for that row come within 5 percent of each other once the run
is long enough for the clock to settle, so the 460 against 371 reading is a sampling artifact of a 0.4 s run.
Falsifier: the figures still differ by more than 10 percent, which would point at a device-dependent kernel choice
or power state, and the record would then name the kernel each GPU runs.
