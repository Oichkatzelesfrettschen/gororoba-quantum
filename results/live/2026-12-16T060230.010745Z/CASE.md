# Kingston selector response block A

Each block uses one default Open Plan Kingston job. The preceding
[echo](../2026-12-15T074739.344655Z/ECHO.md) detects an XX excess.
Changing the initial sign and delaying spectator preparation changes
the estimand. The old result motivates the design and supplies a cost
ratio. It supplies zero observations to these tests. Aer screens the
implementation. Only the device supplies concurrent errors and drift.

## Exposure and stop

114 static circuits × 8,192 shots give 933,888 shots with initialization,
20 µs repetition delay, classified readout, scheduler timing, one pinned
replica and suppression off. The measured target timing gives 561 ticks
including preparation, final slot and readout plus 16k ticks for k pairs.
At 4 ns per tick, two seconds plus the sum of shot durations and delays
gives 25.222878208 s. Scaling by 151/107.56 gives 35.41 s. Expect 36 s
and cap at 39 s per job. A reserves 69 s and B reserves 30 s from 108 s
at planning. Runtime billing and enforcement can differ from this model.

Run A once after its approval. Collect and verify the full raw A before
B. B requires separate approval and SELECTOR_FIRST_RUN pointing at the
collected A directory from the runner's working directory. Use one
attempt with the case_meta.json check command and record.json policy.
Stop on any refusal, uncertain send, unavailable windows, failed check
or change of calibration within a block. Compare disjoint executor spans
only. Record calibration changes across jobs. A shift spans both time and
calibration when those differ. Submission order supplies zero clock data.

Require readout errors at most 4%, T1 at least 100 µs and T2 at least
40 µs on all wires. The placement score follows the first randomized
member. Screen every member by predicted success times coherence,
at least 0.80 for short sequences and 0.40 for the 32 µs control,
whose purpose requires visible decay. These engineering cuts follow
inspection of the dry model. Both simulated and observed immediate
whole-word assignment must reach 90% on every input. A failed observed
gate marks the block void. Keep its archive.

## Assignment and response

ANU draw draw-2026-12-16T055945Z.json gives compiler and simulator
indices 0,1 for A and 2,3 for B. Starting at 4, shuffle CELLS twice
in sequence by descending Fisher-Yates, accepting x below
65536 − (65536 mod n) and exchanging position n−1 with x mod n.
Decode bits from least significant as 58, 51 and 77. X or equal delay
prepares 58. After its exposure, independent X or 32 ns idle slots
prepare 51 and 77 alongside a selector delay or SX. These inputs test
late preparation and joint measurement together. They leave earlier
spectator occupancy uncontrolled.

Native X lasts 32 ns. Vary train duration at 1, 4 and 16 pairs
(64, 256 and 1024 ns). Compare XX to X followed by Rz(π), X,
Rz(−π) and to equal idle across eight words. Immediate and 32 µs
idle add 16 controls. SX reads Y for both initial signs at zero
and for both drives at 1, 4 and 16 pairs with spectators set to zero.
Virtual frame reversal tests phase sensitivity at fixed pulse width.

## Decision rules

Run scripts/selector_check.py CASE --report RUN on the retained bytes.
For each word let e be the probability of selector disagreement.
The signed Y response 2e−1 averages over both initial signs. A train-only common
angle error δ per X gives sin(2kδ) on same-phase trains and zero on
reversed trains. The ideal same-phase Z error is sin²(kδ). A signed
phase difference excludes a pure symmetric stochastic X channel
with phase-invariant preparation and measurement. A zero-compatible
difference also admits phase aliasing and axis errors.

A symmetric flip probability p per pair multiplies Z by (1−2p)^k.
Under multiplicative idle noise, reversed visibility V is the ratio of
1−2e to its matched idle value averaged over all words before division.
Test V(4k)−V(k)^4 at k=1,4. Require positive lower visibility inputs.
A missing ratio stays unresolved. A nonzero residual rejects that
stationary model. Phase-insensitive excess alone also admits dephasing
and relaxation during excursions. The long minus immediate loss on
prepared one minus that on zero tests relaxation asymmetry. Positive
loss fits downward decay. It includes preparation and thermal effects.

Late input effects subtract even from odd spectator parity classes
for masks 2,4,6 over Z cells. Within each word and exposure subtract
the product of error margins from double-error probability separately
for each spectator. Nonzero covariance rejects conditional independence.
Shared drift and preparation coupling can imitate correlated readout.

The analyzer reports lower, estimate, upper. Clopper-Pearson inversion
uses tail 0.05/(2 × 2 × 114 × 5) for selector, two spectator and two
joint indicators per circuit. The union bound covers both blocks
and all propagated contrasts at least 95% under independent stationary
shots within each cell. Cross-indicator dependence is allowed. Inspect
lag-one counts and windows. Evidence of drift or serial dependence
limits intervals to model diagnostics. Call a direction only for
intervals excluding zero and call recurrence only for matching
directions in both blocks. Report B minus A separately. These broad
bounds can miss the earlier roughly 0.13 percentage point excess.
The experiment targets amplified signatures and admits mixtures.

## Competing explanations and qualification

Six additional Y cells apply the reverse frame changes around delays
instead of X at all three train lengths. Compare each to the initial Y
response. A frame-only effect challenges the simple overrotation model.
An ideal Z eigenstate is blind to a pure Z phase. A clean frame control
still admits axis tilt, preparation error, SX bias and leakage. The
phase difference tests a drive-dependent quadrature under these limits.

Compute geometric residuals for each word as well as the aggregate.
When visibility differs across words, mean(V^4) can exceed mean(V)^4
under stationary dynamics. A pooled failure challenges the common rate.
Within-word failures challenge the corresponding scalar model. For
every exposure, split the spectator effects again by arm and length.
Report undefined ratios separately. Compare the two covariance matrices
entrywise across healthy blocks. Threshold zero for conditional dependence.

Screen stored selector bits for a half-to-half step, even-odd imbalance
and covariance of disjoint adjacent pairs. For n = 4096 pairs use
r = sqrt(log(2 × 5 × 114 × 2 / 0.01)/(2n)). Five Hoeffding bands cover
two half means, two parity-position means and one pair-product mean.
Differences above 2r or absolute covariance above 3r trigger diagnostic
status. These screens have a separate 1% family bound under IID shots.
They detect some departures and leave slower or irregular drift possible.
A flag on A stops B. A flag or failed assignment on B preserves B as
diagnostic and withholds the cross-block comparison.

Matched Y idle at each length adds six cells. Compare each drive
with its matched idle and report Z spectator marginal changes by drive
and length. If preparation X shares δ, prepared-one Y gains δ inside
the sine. The reversed average becomes sin(δ)/2. The same-phase average
becomes [sin(2kδ)+sin((2k+1)δ)]/2. The synthetic test varies this
preparation error. One common scheduling chunk per job remains valid.
The 95% guarantee applies to the planned family unconditionally under
the model. Selection on passing A can bias reported effects near the
assignment floor. The gate supplies no conditional coverage guarantee.
