# Kingston phase curvature relative to a matched wait

The primary question concerns the measured equatorial angle on wire 67
with wire 66 prepared in zero. Does its departure from a constant rate
differ between a train of CZ gates and a wait of equal duration?
Two copies in one job test consistency inside one calibration.
The experiment cannot measure persistence across calibrations.
An ideal CZ leaves the prepared product state unchanged. The observed
quantity is a single-qubit azimuth residual during CZ pulses. It gives
neither an entangling phase nor a bound on a linear Z error.

## Circuit and observable

[The generator](../../../gororoba_quantum/kingston_contrast.py) fixes 44
programs. Each copy places opposite polarities adjacently in the
manifest and brackets the scans with all-zero and all-one preparations.
The second copy reverses setting groups, quadrature order and polarity
order. Under execution in manifest order a linear additive drift
contributes opposite offsets to corresponding vector components.
The phase function is nonlinear. Other orderings and nonlinear drift
remain possible.
Each CZ lasts 17 ticks of 4 ns. Both wires wait for that duration in
the comparison arm. A baseline and four nonzero settings each take
four readings. The six-bit registers use little-endian bit numbering.
Bit zero of g0_r0_c supplies the primary. Retain all shots regardless
of the partner bit. The other simultaneous pairs, 109–108 and 53–39,
give descriptive comparisons only.

The RZ, SX, RZ preparation acts as H up to global phase. The final
rotation by −π/2 maps Y onto X. Adding π reverses the measurement.
For each axis subtract the ordinary frequency of one from the
reversed frequency. A stable additive offset cancels. Write φ for the
argument of their complex combination X + iY. For each family compute
φ(16) − 4φ(4) + 3φ(0). Subtract the wait residual from the active
residual and wrap to a principal angle R. The shared baseline cancels.
At depth zero the first copy prepares +X and the second adds a known
π/2 rotation to prepare +Y. Require the corresponding measured primary
component to exceed .5 in each copy. Remove that known turn before
reporting the separate descriptive residuals.
Both families may have distinct constant slopes and still give zero.
A boundary offset of +.10 rad on all nonzero CZ depths gives R = −.30
rad even with linear phase accumulation. A nonzero R can also arise
from a stationary tilted
rotation, changing offsets, axis gain or drift. A zero can hide whole
turns. These depths cannot identify the sign of a per-gate rotation.
An active residual alone cannot predict R.

## Finite shot inference

Assume independent Bernoulli trials with a fixed mean per program
within each copy. At n = 12,288 per polarity the difference of two
proportions sums 2n independent terms, each of range 1/n. Their squared
ranges sum to 2/n. The two-sided Hoeffding tail is ≤ 2 exp(−nt²).
With ε = 0.025 per copy, apply that bound to eight coordinates at
t = D/√2 where D = √(2 log(32/ε)/n). The failure probability for the
four complex error disks is ≤ ε/2. Let m be the smallest measured
nonzero-depth magnitude minus D. Withhold a sign if m ≤ D.

At the true vectors, each linear phase error projects the complex
error onto a perpendicular unit vector and divides by the magnitude.
The contrast weights have squared sum 34 and absolute sum 10.
A second Hoeffding bound spends ε/2 on the linear combination.
The complex logarithm series bounds all orders beyond the first.
Substituting m for the true minimum increases the radius on the disk
event. For ρ = D/m the resulting half-width in radians is

    B(m, ε) = √(34 log(4/ε)/n)/m + 10 (−log(1−ρ) − ρ).

Require both primary intervals to exclude zero and the ±π cut,
overlap and agree in sign. Report negative and positive separately.
Overlap cannot establish equality. The union bound limits the
unconditional probability of any primary interval miss to 5%.
This guarantee requires neither independent copies nor a Gaussian
approximation. It does require the within-copy shot model.
It does not guarantee conditional coverage after screening.

For a common true contrast with minimum magnitude M in both copies,
B(M − D(.025) − D(.1), .025) + B(M, .1) gives a sufficient distance
from zero and the cut for both signs to resolve correctly with
probability at least 0.8 before quality vetoes. On both .1 events
the decision intervals contain the same truth and hence intersect.
The distance is about 0.2862 rad at M = .85 and 0.3871 at M = .65.
A small or uncertain effect remains unresolved.

Require at least 11,060 correct assignments in every bit and state
of each copy. Across 120 transverse bit-zero records veto any absolute
difference of half-sample proportions above √(2 log(240/.001)/n).
The halves each have n/2 shots. Their two-sided tail is ≤ 2 exp(−nt²/2).
The veto can detect gross changes in returned order. Passing cannot
verify independence, acquisition chronology or absence of drift.
Keep a vetoed observation and withhold its scientific conclusion.

## Execution and dependencies

[The client](../../../gororoba_quantum/kingston_focus.py) binds
[the thread limits](../../../packaging/kingston-client.conf) and
the source and installed package versions. Source that configuration
before Python starts. Qiskit 2.6.2 builds and loads the QPY bank.
Attach occurrence names as Runtime metadata after loading. Compile at
level zero with fixed layout and routing disabled. Runtime 0.51.0
prepares executor Sampler inputs. Check the original wire settings
before RuntimeDecoder drops fields. NumPy packs the six-bit receipts.
SciPy evaluates binomial assignment tails only during admission.
The sum of the 72 marginal tails must be ≤ .05 at the calibrated
rates. This screen treats calibration as fixed. Ordered mapping covers
generation, compilation, input comparison and receipt decoding.
One worker bounds peak memory. No Aer execution enters the statistic.

The read-only plan runs from the repository root with an absolute
private output directory and the pinned interpreter.

    . ./packaging/kingston-client.conf
    "$PYTHON" -B -W error gororoba_quantum/kingston_focus.py --kingston-focus --out "$PRIVATE_OUTPUT"

A separate written approval names the plan digest. The approved
wrapper takes --kingston-focus first, --reviewed-record and
--reviewed-sha256. Its exact check is
`"$PYTHON" -B -W error kingston_focus.py --check-case`.
A single attempt requests 540,672 shots, 20 µs repetition delay,
a 25-second execution limit and 60 seconds in reserve. Require at
least 85 seconds on the default Open Plan and an empty pending queue.
A directory lock excludes simultaneous local aliases during dispatch.
A reservation blocks all wrappers sharing that directory
until verified settlement. Manual reconciliation follows an ambiguous
send. The lock cannot exclude another host. Preserve the raw archive,
job identity, actual charge and timestamps. The scheduler must place the two SX pulses on every observed wire
8 + 17d ticks apart and reproduce the 17d duration increment.
Require each CZ play on both wires with the expected 17-tick length
and start time. A wait must have zero CZ plays on those wires. The
chunk must cover the repetition and train times. Its wall clock can
exceed the system execution limit. A single executor chunk
and the occurrence labels identify returned items by contract.
They do not give per-program physical timestamps.


For a collection timeout, preserve the reservation and run
`sh scripts/approved_run.sh -- --recover-focus "$ABSOLUTE_RUN"`
from the reviewed checkout. Recovery takes the same lock, requires
one job with exactly the recovery tags and checks the full receipt
before settlement. It cannot dispatch. Missing, duplicate or ambiguous
jobs and unmatched account debits require manual reconciliation.
Never repeat the original send. A rolling credit can prevent automatic
settlement even after a successful job.
