# Separating gate frames from timing on a packed Heron kernel map

The [Kingston case](../../results/live/2026-11-30T074018.802086Z/CASE.md) leaves a missing control.
The gate arm and the ordinary XX arm share the routed input. Their decoupling schedules contain
59,028 and 15,101 pulses across the program. The observed change mixes both interventions.
The [complex map](../evidence/a5-complex-kernel-map/README.md) names this ambiguity in A5-632.
The proposed experiment measures the device response within one calibration. It confers no execution approval.

## Acquisition decision from the December 12 screen

**Hold the twelve-tile acquisition.** The original proposal and predictions below preserve the
comparison that fails admission. Its cost, temporal ordering, first-period analysis and allocation
apply only to that proposal. The [execution contract](../notes/ibm_quantum/repetition-rate-execution.md)
allows interleaving and splitting. A circuit index cannot certify elapsed time or a predecessor.

The [read-only screen](../../scripts/heron_placement_screen.py) reads the default IBM service.
The [placement module](../../gororoba_quantum/heron_layout.py) checks the retained circuit and
record digests, admits all eight operand/sign circuits together, then scores the real A minus
member. The best orientation per footprint competes in a maximum-cardinality packing. Even a
coupler excluded for quality separates occupied sites. The objective gives a width bound for
this routed pattern, independent of any choice between equally large solutions.

| Backend | Calibration UTC | Before relative cut | At half best |
|---|---|---:|---:|
| Kingston | 17:13:57 | 13 | 10 |
| Fez | 17:07:06 | 11 | 8 |
| Marrakesh | 16:44:35 | 12 | 5 |

The live read reports 369 remaining seconds. A new calibration can change every bound.
At the retained half-best cut, twelve plus a separate monitor exceed all three capacities. Six fits on two devices but leaves
the same identification problem. The earlier real offset changes from 0.018173 to 0.003532.
The complex contrasts inferred from the sums are 0.529015 and 0.379486. If both components
shrink by the complex ratio, the predicted real change is
0.018173 × (0.379486 / 0.529015 − 1) = −0.005137. The remaining −0.009504 still mixes frame,
schedule and job differences. This hypothetical contraction reproduces part of the point estimate. The
paired interval includes zero. A smaller real offset alone cannot select a mitigation.

### Concurrent alternative and its falsifiers

The offline assignment in `concurrent_cells` uses ten six-wire forks, 60 measured wires and
a largest connected experiment of six. Thirty blocks each have four circuits. Every circuit
contains two copies of each real D−, D+, T−, T+ cell and a complex sign pair on two further
tiles. Each group of five blocks rotates that pair across all ten tiles. Every tile receives
24 real and six complex blocks. This rotation removes the permanent monitor versus primary
placement difference. Dropping ordinary XX releases one third of the rows and gives up the
schedule effect L. Relative to a 32-block four-row design, 30 completes the rotation.

The per-cell coefficients (+1, −1, −1, +1) sum to zero on each tile and within each circuit
for each operand. Arbitrary circuit reordering preserves these sums if labels travel with
counts. Divide each block score by 8 × 512 for real or 2 × 512 for complex. At 512 shots the
120 rows cost 61,440 circuit repetitions before additional controls. The independent Bernoulli
standard error bound for mean real F is 1/sqrt(8 × 30 × 512) = 0.00285. The complex bound
doubles. Shared errors can exceed both. This design tests a sharp joint null over the actual
assignments. A swap changes the monitor assignment too. Spillover or memory can therefore
generate a response even when the local frame effect vanishes.

The [sensitivity replay](../../scripts/heron_precision.py) tests the earlier 32-block sizing
model separately. It centers each historical tile, samples a whole 512-shot group independently
for each sign and arm, and keeps tile covariance within that group. Twelve uses two independent
six-tile panels. Ordinary XX proxies the missing dense identity arm. A block-index ramp from
−0.005 to 0.005 and alternating ±0.005 perturb the contrast before fair random signs.
The sharp-null sign test includes ties. Its conditional level is at most 0.05 under fair swaps
and invariant potential outcomes. The simulation counts check the implementation.

| Tiles | Null rejections / 1024 | At −0.015 | At +0.015 | Simultaneous lower power bounds |
|---|---:|---:|---:|---|
| 6 | 47 | 980 | 983 | 0.9406, 0.9440 |
| 12 | 43 | 1022 | 1023 | 0.9921, 0.9938 |

The lower bounds use one-sided exact binomial limits with tail 0.05/4. They cover Monte Carlo
error for four model probabilities. Tile centering removes fixed heterogeneity. The model
establishes neither transferable power nor the rotating design's power. Run the replay with
`"$PYTHON" -B -W error scripts/heron_precision.py` in the environment below.

### A coherent error that the frame pair separates

The offline replay inserts RZ(ε) on the second listed wire after each CZ on the first
measured region of each retained A circuit. CZ is symmetric. The injection deliberately
uses the stored operand order to specify an asymmetric synthetic fault. Each six-wire
statevector starts at zero. The selector is local wire 5. Each contrast subtracts the
minus selector-zero probability from the plus probability.

The prediction uses XZX = −Z, hence X RZ(ε) X = RZ(−ε). CZ propagates X on both
endpoints to Pauli factors that still anticommute with local Z. The uniform X frame
therefore reverses this error. The 40 statevectors cover two operands, two signs,
two frames and ε in {0, ±0.01, ±0.03} radians. The largest difference between
c_X(ε) and c_I(−ε) is 9.94 × 10⁻⁷, inside the 0.0001 tolerance. The replay checks
zero-error contrasts of 0 and 1 and rejects an injection with negligible response.

| ε | Real I | Real X | Real half-sum | Complex half-sum |
|---:|---:|---:|---:|---:|
| 0.01 | 0.003505 | −0.004181 | −0.000338 | 0.991502 |
| 0.03 | 0.009555 | −0.016611 | −0.003528 | 0.925537 |

For c(ε) = a₀ + a₁ε + a₂ε² + …, the half-difference isolates the odd terms,
and the half-sum retains the even terms. At 0.03 the real half-difference is 0.013083.
The residual survives ideal sign symmetrization alongside a loss of complex signal.
This finite check supplies a diagnostic for a local coherent Z fault. A ZZ fault
commutes with X on both endpoints together, so this diagnostic can miss it.
The simulated fault and deterministic frame pair establish neither the Kingston
noise mechanism nor the benefit of randomizing all frames.

### Conditions for a new case

1. Name the downstream circuit choice that changes with F. A deployment that already rejects
   dense XX for signal loss gains little from isolating its frame term. For a transfer question,
   a fresh calibration of the Gram classifier below has a direct out-of-sample endpoint.
2. Require a prespecified minimum retained complex signal against ordinary XX on the same
   sites. Include that comparator in the budget. A positive but heavily attenuated signal
   fails the intended mitigation comparison. Test joint real and complex power with interference.
3. Bind each returned register to the frozen circuit digest, tile, operand and sign. Derive exposure
   from actual bitstrings. Reject missing, duplicate or misjoined rows. The offline array scorer
   assumes those joins and cannot detect a counts-only permutation.
4. Check the final combined program for equal D/T native slots, sign correspondence, readout
   order and untouched buffers. Audit reset sensitivity and scheduler changes. Obtain measured
   duration estimates with splitting and payload overhead before pricing. A fresh written case,
   review and explicit approval precede any submission.

## Audit and predictions before the offline checks

| Question | Evidence and search | Prediction | Falsifier and check |
|---|---|---|---|
| Can the dense schedule carry a control? | The [gate program](../../results/live/2026-11-30T191214.401663Z/submitted-program.json) maps PUB names to parameterized circuits and Samplomatic programs. Inspection of UniformPauli shows identity at index zero. | Fixing every frame to identity preserves the input operator up to global phase on every six-wire region. A nonidentity frame changes angles and preserves that operator. | Compare each region with its input QPY at the same measurement order. Reject a relative Frobenius error above 0.0001, an extra operation outside the local region or a changed measurement. A planted terminal X must fail. |
| How many placements fit? | The [retained Target](../evidence/heron_platform/targets-v2.json) and the gate job's record give the physical graph and a fork with arm lengths 1, 2 and 2. | More than eight physically buffered forks fit Kingston after the corner and recorded quality cuts. | Enumerate embeddings, maximize disjoint sets separated by a physical edge gap and verify the packing. Eight or fewer refutes the prediction. A topology bound leaves the score floor and actual compilation open. |
| Can more shots buy a portable result? | [Paired readings](../../results/live/2026-11-30T074018.802086Z/readout.json), jobs 2 and 3, give eight differences. | At their observed scatter, even 26 independent tiles fall below 80% two-sided paired t power at a 0.015 shift and alpha 0.05. | Recompute scatter from the collections and solve the noncentral t model. Power at least 0.8 refutes the sizing claim. The old arms confound timing and frames, so this is a sensitivity calculation. |

## Which question earns the next job?

The objective ranks a new identifiable device contrast first, resolved controls second and useful simultaneous
observations per billed second third. The ranking assumes one static job on one calibration. The [execution
roadmap](../../gororoba_quantum/QPU_EXECUTION_ROADMAP.md) prioritizes a model decision. Its correction pilot
already has a [measured decision](../../results/live/CAMPAIGN_FINDINGS.md#3-4-folded-correction-measured-bit-against-known-label)
to retain measured correction. Its historical queue and allowance supply neither a new priority nor authority.

| Candidate | Evidence and marginal value | What changes its rank |
|---|---|---|
| Complex-map gate frames | The ordinary XX offset is 0.018173 against a two-standard-error bar of 0.020882. Gate twirling minus XX reads -0.014641 with a paired 95% interval from -0.042005 to 0.012723. The missing dense control changes what the comparison identifies. | Prefer this test if a mixed schedule passes the gates below. A calibrated incoherent simulator cannot measure the device's response to different physical gate frames. |
| Gram blocks | The [research registry](../state/research_state_resolved.json), claim `ibm-kingston-pathion-gram-moment`, reports 0 wrong sides of 3/8 in 896 replica-blocks on one calibration. | Favor a fresh calibration if transfer of that classification is the goal. A repeat inside the same job adds little to that question. |
| Scalar mutation | The [sign check](../evidence/a5-select-sign-mutation/README.md) leaves positive mutations indistinguishable. The [label-swap law](../evidence/a5-mutation-label-swap/README.md) gives perpendicular share t²/(1+t²), derivative 2t/(1+t²)², hence slope 1/2 at unity. Per-input normalization fixes the share at 1/2. | Require offline calibrated separation at 19/20 and 21/20, a common scale and a control that detects scale erasure. |
| Chain energy transfer | The [chain reference](../evidence/qet-chain-reference/README.md) gives A²/(sqrt(C²+A²)+C). For C positive, the leading coefficient 1/(2C) suppresses a small correlator quadratically. Critical bulk distance two at 64 sites gives 0.0003934 in field units. | Require the device's record-independent energy floor, reversed and absent feedback, and a preparation and power budget. This comparison needs its own protocol. |
| Spinor benchmark | The [six-wire spinor](../evidence/spinor-moment-hardware-case/README.md) has a phase-blind moment. Its separate fidelity witness takes 37 settings. | Favor a state-preparation benchmark only with that witness and a routing study. |

The [orientation study](../evidence/pathion-kernel-map/bit4-idle-phase/README.md) shows why an apparent
bit-4 effect needs timing controls. Its coherent idle model can reproduce a sign pattern. A gate-frame effect
would identify a control lever while leaving microscopic detuning, ZZ and pulse errors open.

## One circuit, two angle tables

[The builder](../../gororoba_quantum/pathion_complex_kernel_map.py) pairs the five-bit data indices by XOR.
For a pair k,u let K = L_iᵀ L_j, s = K[u,k] and σ = s K[k,u] = ±1. The arm ε = ±1 sets the
input amplitudes proportional to (1, ε t s). The selector-zero branch applies (I + t K)/2 after
removing the common output permutation L_i. Each pair contributes

```text
P_pair(0 | ε) = (|1 + ε t² σ|² + |t s (1 + ε)|²) / 128
              = [2 + ε(1 + t² σ)] / 64,     t in {1, i, −i}.
```

The denominator 128 comes from 32 uniform input states and the squared selector factor 1/4.
Changing t from 1 to i reverses σ's contribution. Each of the N pairs with t² σ = 1 adds
1/16 to the arm difference. Each other pair adds zero. The ideal selector probabilities are
(16 ± N)/32, so the difference c = P(0|+) − P(0|−) = N/16. The real and complex versions of
pair A (indices 1, 3) give 0 and 1. Pair B (1, 26) gives 1/4 and 3/4. The device tests the execution
of these known laws. It cannot establish a new algebraic nullity.

The [runner](../../gororoba_quantum/live_run.py) packs replicas and produces the routed input. Its
`configure_sampler` applies choices across a job. The [retention tool](../../scripts/retain_submitted_program.py)
keeps the later template and its parameter generator. At a controlled-Z gate U, the incoming Pauli P
and outgoing correction U P† U† give (U P† U†) U P = U. The identity choice preserves the additional
layer structure. Removing twirling by turning off the job option changes that structure.

[The replay](../../scripts/heron_offset_crossover.py) verifies input digests and joins every program item
to its template. [The control module](../../gororoba_quantum/heron_crossover.py) supplies Pauli columns
I and X to Samplomatic 0.21.0, whose UniformPauli uses indices 0 and 2. The replay checks the matrices
immediately after each of 1,337 twirl sampling nodes and compares the draw sizes to the full evaluation.
The ordered gates, operands and delay durations agree between bindings. Only RZ angles vary. These fixed
draws exercise a control and a perturbation. Randomized frames remain a separate experimental treatment.

**Which X matters.** A check of final saved registers initially fails on the isolated reference.
There, 206 X entries change during evaluation. Samplomatic's PauliPastCliffordNode writes corrections
in place. In a single CZ box with a terminal right dressing, CZ (X ⊗ X) CZ = Y ⊗ Y. The adjacent X
draw combines with Y to give Z up to phase. The regression checks Z ⊗ Z on both sides for all-X draws,
and I ⊗ I on both sides for identity draws, at both positions of a three-wire chain. Both compositions
give CZ. Checking only the total operator therefore loses the treatment label.

The input and bound programs factor by measured six-bit register. The comparison strips timing-only
delays and barriers, checks measurement order and rejects cross-region gates. For A the input unitary and B
the candidate, the error is ‖B − zA‖F / ‖A‖F with z = tr(A†B)/|tr(A†B)| for nonzero overlap.
The maximum is 7.499 × 10⁻⁶ rounded upward across 2 × (10 × 8 + 1) comparisons. The extra region is
the isolated reference. The initial check encounters one delay on each unmeasured wire, 108 in a packed
circuit and 150 in the reference. The [tests](../../tests/gororoba_quantum/test_heron_crossover.py)
admit this padding, reject a spectator drive and reject a terminal X. The input and each trial also pass the
fork check. The error measures ideal operators. The execution audit checks physical timing after service processing.

## Width, allocation and cost

Each input region drives a fork with arms of length 1, 2 and 2. VF2 enumerates embeddings on the
[November 28 snapshot](../notes/ibm_quantum/machine-capabilities.md). One binary variable selects each
distinct occupied set. For each physical edge the sum over sets touching either endpoint is at most one.
That single constraint prevents overlaps and adjacent tiles even across a rejected coupler. Every occupied
vertex touches an edge. Maximizing the sum gives 16 buffered copies on geometry alone, 13 with the
Kingston corner 0 through 4 and 16 excluded, T1 and T2 at least 20 µs, readout at most 0.08, SX error
at most 0.01 and both CZ directions at most 0.03. HiGHS reports zero gap. The returned sets are a
cardinality witness. A current calibration, timing and a routed score floor can shrink them.

The proposed job uses **12 tiles × 6 = 72 experimental wires**, with a thirteenth six-wire tile as a
fixed monitor when available. This is a maximum whole multiple of six treatments under the snapshot cuts.
With the monitor, a packed shot samples twelve local experiments and one reference across 78 wires. The largest coherent subsystem has six qubits.

| Treatment | Implementation | Reading |
|---|---|---|
| S | Ordinary XX decoupling on the routed input | Sparse reference |
| D | Dense template with identity frames | Effect of the full schedule change D − S, including single-qubit synthesis |
| T | Same dense template with gate-only Pauli frames, measurement twirling off | Effect of frame choice T − D at fixed scheduled density |

Within each block label the six cells S−, S+, D−, D+, T−, T+ by 0 through 5. Give tile i the sequence
i + (0, 1, 5, 2, 4, 3) modulo 6. Each tile sees all cells. Each period holds two of each. The successive
differences 1, 4, 3, 2, 5 cover each nonzero residue, so every ordered pair of distinct cells occurs twice
within a block. Balance exposes carryover checks. A predecessor effect can still bias a treatment.
Randomly permute tile rows per block and independently swap D and T labels together for both signs by
a fair coin per block. Bind a fresh frame table per T block and tile. Share it across signs only after
matching the physical qubits, box order, register shapes and sampling roles site by site. A mismatch
stops this paired design. Allocate the coins, permutations and frames from recorded QRNG sources before the run. Use the same physical
mapping within each operand. Keep the monitor at pair A complex plus under D throughout packed periods.

| Allocation at 512 shots per expanded row | Rows | Executions |
|---|---:|---:|
| Real A, 32 blocks of six | 192 | 98,304 |
| Complex A, real B and complex B (+i), four blocks of six each | 72 | 36,864 |
| Four isolated real-A blocks on the same nominated tile, monitor off | 24 | 12,288 |
| All-zero and all-one preparation at start and end | 4 | 2,048 |
| One proposed static job | 292 | 149,504 |

Interleave one block of each secondary operand and one isolated block per eight primary blocks.
The 264 packed rows give 1,622,016 local six-bit observations before the monitor. Store the joint
strings, block identities and times. Extract the selector from bit 5 of each local register. Keep the
32 data bins for signed conditional contrasts, with empty bins marked missing. The
[parallelism note](../notes/quantum_experiment_parallelism.md) gives the covariance cost of simultaneous copies.

The [historical execution metric](../../results/live/2026-11-30T191214.401663Z/raw/dc6slmanj2vs73dnb57g/job_metrics.json)
divided by 11 × 16,384 is 49.142 µs per execution, including the historical 20 µs repetition setting.
The [billing approximation](../notes/ibm_quantum/estimate-job-run-time.md) gives 2 + 149,504 × 49.142 × 10⁻⁶
= 9.35 seconds for one sub-job **if** that average transfers. The old job charged 12 seconds.
Each extra sub-job adds about two seconds under this model. The larger template payload, padding and
engine partition can change both terms. The 292 expanded rows sit below the snapshot's 300 experiments
and 512 below 100,000 shots. Live broadcast, instruction and payload limits still apply.

## Decision and limits

The primary estimand averages over these tiles and randomized blocks on this job. Write p for a selector-zero
frequency. For each real-A block compute

```text
c_j = mean_tile(p_j+ − p_j−)
F = c_T − c_D = p̄_T+ − p̄_T− − p̄_D+ + p̄_D−
L = c_D − c_S
total = F + L = c_T − c_S
```

The common D cancels from the total. Adding separate variances would count it twice and omit covariance.
Equal representation in every row and column removes additive tile and period offsets from F.
Report both A contrasts separately. Their sum estimates visibility under common contraction.
An additive real-arm bias enters that sum directly. In the historical comparison the sum drops from
0.547188 to 0.383018. The complex contrast alone drops from about 0.529 to 0.379 after subtracting
the real offset. This loss makes an offset alone a poor success criterion. Under uniform contraction the B residual c_complex − 3 c_real vanishes. It avoids a noisy
denominator. The diagnostic estimate 16 c_complex/(c_complex + c_real) differs from 12 by
4(c_complex − 3 c_real)/(c_complex + c_real). Report the ratio only with resolved visibility.
A zero residual alone also fits complete signal loss.

Use the two-sided sharp null of unchanged real-A observations under every D/T label swap.
For each primary block the signed integer count equals F × 12 × 512. The `frame_scores` function
checks each exposure and applies coefficients (0, 0, 1, −1, −1, 1) in cell order. An injected excess
of eight D+ successes per tile gives −96 per block. All 32 equal scores give a tail of 2/2³².
Exchanging D and T on half the blocks gives a tail of one. Missing or excess shots fail the check.
The `frame_tail` calculation splits 32 scores into halves, sorts the right signed sums and counts pairs
at least as extreme as the observed absolute sum. Include ties. This evaluates all 2³² assignments with
two arrays of 65,536 sums. It requires independent fair label swaps, complete exposure and the specified
assignment mechanism. Frame tables stay fixed under the reference randomization. Interference or history
can make rejection a response to the joint assignment. Report a first-period sensitivity beside the
full-block estimate, with the two tiles per cell in that period. It removes within-block predecessors
but keeps earlier blocks and poorer tile balance. Inspect previous-block and monitor dependence.
The test identifies a joint response. Microscopic attribution requires additional controls.

Proposed rule for the single primary test at 0.05, with 0.015 the design alternative from the exploratory
shift. Report a frame response for a tail fraction at most 0.05, with direction from the observed mean.
Otherwise report unresolved. Report L, total, B, monitor and bin contrasts descriptively. Claim useful
suppression only after a separate confirmation tests distance from zero with visibility preserved. A negative
F alone can overshoot. A failed exposure or health check voids the primary test without replacement.

Under independent Bernoulli shots, each of the four cell rates has variance at most 1/(4 × 12 × 512 × 32).
The resulting shot-only standard error for mean F is at most 0.00226. This is a planning benchmark.
The observed paired standard deviation of the old gate and ordinary XX arms is 0.032732. Under independent
normal placement differences with that fixed spread, the two-sided noncentral t calculation uses
ν = n − 1 and noncentrality 0.015 sqrt(n)/0.032732. Power is 0.305 at 12, 0.331 at 13, 0.404 at 16
and 0.613 even at the unbuffered arithmetic ceiling 26. The first n reaching 0.8 is 40.
Eight old pairs give an uncertain spread and include the schedule change. This calculation establishes
neither the variance of F nor a required number of calibrations. Repeated blocks do not increase the
number of distinct layouts.

## What the ordered shots add

The [ordinary XX collection](../../results/live/2026-11-30T190902.960695Z/collect.json) and
[gate collection](../../results/live/2026-11-30T191214.401663Z/collect.json) correspond to jobs 2 and
3 in the case readout. The replay reads the digest-checked raw real-A registers. All 32 selector
means agree exactly with the collections (two signs × eight tiles × two jobs).

The directional check predicts higher group variance for consecutive shots in the gate arm than for
interleaved shots if the stored order clusters frames. Group 16,384 shots into 32 batches of 512,
first by floor(index/512), then by index modulo 32. For each sign and tile compute the sample variance
of the 32 rates with divisor 31. Average those variances. For the pooled check, average simultaneous
tiles first, then take variance across batches and average signs.

| Retained job | Consecutive variance | Interleaved variance | Ratio | Ratio after pooling eight tiles |
|---|---:|---:|---:|---:|
| Ordinary XX | 0.00049539 | 0.00045388 | 1.091 | 0.934 |
| Gate frames with XX | 0.00113964 | 0.00046514 | 2.450 | 1.746 |

The gate ratio exceeds one even after pooling. Both partitions use the same shots. The calculation
describes order dependence in the retained arrays. Drift, serialization and frame variation remain
possible explanations. It measures neither a frame variance component nor a causal D/T effect.
For a random group probability p, the law of total variance gives
Var(rate) = E[p(1−p)]/512 + Var(p) under conditionally independent shots. Only the first term
shrinks with extra shots at a fixed p. Preserve distinct frame assignments and joint shot order.
Use both batch patterns as sensitivity inputs before increasing shots per frame.

## Roadmap and stop conditions

1. **Build the mixed program.** The stock sampler sets twirling per job. A new static family must materialize
   the three schedules per tile before fusion, with runtime suppression off to prevent double treatment.
   Preserve each tile's physical CZ partner order and output mapping across treatments. Pad to a common
   readout time, verify D/T gate slots including all delay durations, and compare every generated binding
   against its ideal. Check the final scheduler trace for collapsed zero rotations or merged SX pairs.
   Mutate an angle, a delay, a register and a coupler to challenge the checks. Stop on
   an unsupported program size or missing execution evidence. The retained replay does not implement this runner.
2. **Qualify placement and precision.** Read available devices and the fresh Target. Prefer Kingston for
   continuity only if 12 physically buffered tiles meet the policy and at least the predecessor's 0.5 relative
   score floor. Use the spare monitor if it qualifies. Keep a matched isolated reference. Replay timing,
   frame-to-frame variation, measured correlations, predecessor effects and drift with null and injected
   ±0.015 shifts. Require at least 80% power in both directions and size at most 5% under the declared validation model. Specify and validate simulation
   uncertainty, monitor and context tolerances before admission. Otherwise redesign the allocation.
3. **Freeze the case.** Bind the analyzer digest, all sign and frame tables, register map, execution-order
   checks and void rules. Proposed minimum per-wire assignment factor P(0|0) − P(0|1) is 0.8 at both
   ends. Require positive twin visibility above four standard errors computed across complete blocks for
   each reported ratio. Treat an unavailable time order, lost register, reordered block or failed assignment
   control as a void. Run the [contract and preflight](../notes/machine-routing.md#case-contract) at their
   respective stages. Price the compiled mixed rows and sub-jobs. Obtain current usage, enforceable ceilings
   and reserve on the default Open Plan. A 600-second rolling allowance says nothing about the balance now.
4. **Separate execution and interpretation.** Only an approved written case proceeds through the
   [binding runner](../notes/ibm_quantum/qpu-submission.md). Stop after one job. Reconcile an ambiguous
   send before any further action. Retain the submitted templates, frames, ordered joint shots, timing,
   calibration and settlement before interpreting them. A new calibration tests transfer separately.

[Plan record](../state/plans/open/heron-offset-crossover.json) · [Parallel experiment precedents](../notes/quantum_experiment_parallelism.md).
The design combines existing packing, blocking and Pauli methods. The demonstrated addition is the matched
identity-frame construction on the retained program. The timings and the statistical advantage of the
proposed mixed job remain unmeasured.

## Offline replay

Run from the repository root with the [CI interpreter](../PYTHON.md). The check uses CPython 3.14.7,
Qiskit 2.6.2, Samplomatic 0.21.0, rustworkx 0.18.1 and SciPy 1.18.1. The replay reads local files only.
The [on-demand gate](../../ci/gates.json) is `core-heron-offset-crossover`.

```sh
export PYTHON=${PYTHON:-python3}
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
export GOROROBA_WORKERS=3 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
"$PYTHON" -B -W error scripts/heron_offset_crossover.py
"$PYTHON" -W error -m pytest -q tests/gororoba_quantum/test_heron_crossover.py
```

[Local review and dispositions](../archive/reviews/heron-offset-crossover/record.md)
