# Kingston matched echo and phase-correction epochs

The December 26 echo and December 27 frame records each contain one executor
timing chunk. The same chunk window binds every publication in each job.
Their layouts and frame families differ. A between-job difference therefore
cannot identify temporal change of a fixed circuit.

The frame record fits a local Z phase of −0.14 rad on physical wire 53 at
CZ(39, 53). The archived angle family crosses that coupler 41 times per
science circuit. Kingston's retained target neighbors of wire 53 are 39,
52, and 54. The planned intervention uses 53–39. The archived echo family
uses separate placements and provides a parallel temporal benchmark.

## Offline circuit and schedule

`scripts/kingston_matched_epochs.py` verifies both QPY digests and the
executed publication order, maps archived members back to compiled
circuits, and emits 124 unique reference circuits and a proposed scalar
Sampler publication list. A publication, or PUB, carries one circuit;
each circuit can measure several disjoint replicas simultaneously.

| Family | Science pairs per block | Paired control |
|---|---:|---|
| Echo | 36 | Echo off and on for both circuit forms, both signs, the identity frame, and eight retained random frames at five placements |
| Phase response | 24 | Z angles of 0 and +0.14 rad at all 41 target CZs for both signs and twelve retained frames, with four simultaneously measured placements |
| Readout | 2 | All-zero and all-one readouts for each packed family |

The phase arms share their source sequence. Each target insertion precedes
its CZ. An ideal CZ commutes with local Z, while the physical correction
tests the effective local phase model. The three other angle placements
share the packed shots and serve as simultaneous controls. The placement
order and classical register map must survive the fresh compile.

Eight scheduled blocks rotate the pair positions by seven places per block.
The first arm reverses at each block for every pair. The design asks for
992 PUBs at 512 shots each, or 507,904 PUB shots. Replicas in a PUB do not
multiply the shot count or the number of time observations. The two
retained elapsed-time-to-shot ratios give a 27.32-second planning
estimate before added chunk overhead. A case ceiling requires fresh
schedule, timing transport feasibility, and current billing terms.

Generate the design and its reference archive with Qiskit 2.6.2, which can
read the pinned QPY v18 sources.

```sh
PYTHONPATH=gororoba_quantum:scripts "$PYTHON" -W error scripts/kingston_matched_epochs.py \
    --reference-qpy reference.qpy > plan.json
```

## What the comparisons measure

For echo drift, use identical physical circuits across blocks and retain
each placement, form, sign, and frame. Form the echo-on minus echo-off
difference within matched blocks. A repeated change in that difference
measures echo-response drift over the observed window. Readout changes
and a shift common to on and off are separate diagnostics. The original
two acquisitions differ in both design and time, so their means cannot
serve as a baseline and follow-up pair.

For angle persistence, freeze the archived signed frame-shift prediction.
Compare control and corrected arms for that prediction on the affected
placement and check the simultaneous control placements. A smaller
template-aligned component under correction supports a repeatable
effective phase response. A variance decrease alone could arise from
readout or changing residual variance. A null correction response could
mean a phase disappeared, changed sign, or was masked by another mode.
The adjacent phase study's direct X/Y probe gives the independent signed
reading needed to distinguish those cases. Its probe and signed-template
analysis still need a reviewed combined transport and an exposure budget.

Report the aggregate paired response separately from any chronological
trend. The chronological unit is an independently delimited execution
block. Arm order balance addresses systematic ordering; simultaneous
replicas, frames, and shots within one window supply precision within that
window. They do not create time replicates.

## Execution admission and next checks

The timing audit checks scalar PUB membership against the recorded runtime
program order. It rejects omitted, repeated, and partial membership.
A block's window encloses all its assigned chunks. At least six complete,
nonoverlapping block windows are required for the descriptive slope.
Chunk indices alone do not prove publication order. A future receipt
must bind the exact compiled program, provider job, outcomes, timings,
and actual observed program order. If the service returns one chunk, the
aggregate comparison can remain usable and drift stays unresolved.

The descriptive slope is change per second at window midpoints, with the
change also expressed across the observed span. Before acquisition,
freeze the primary echo and phase contrasts, precision and health gates,
and a time-scale target that controls the minimum temporal span and
minimum detectable change. Six windows establish estimability and give
limited power for a claim about a small physical effect. A frequency scan
or a stochastic drift model needs additional time support.

The reference archives and bounded fixtures verify layout binding,
pair-order balance, scalar membership, timing overlap, and rejection of a
missing template. A fresh compile, signed phase witness, calibrated
decision thresholds, and case-specific approval remain acquisition
requirements.

## Signed reference and clock checks

Run from the repository root with the pinned interpreter and an unused
output path. The [replay configuration](signed.sh) sets thread counts
before imports. It constructs circuits offline and has no submission path.

```sh
sh docs/evidence/kingston-matched-epochs/signed.sh --reference-qpy signed.qpy > signed.json
```

The signed design adds X and Y measurements at 0, 4 and 16 CZ gates
for each prepared partner bit, plus all-zero and all-one readouts.
Each block has 74 echo, 50 angle and 14 probe programs. Eight blocks
of 138 scalar publications at 512 shots require 565,248 shots.
The signed order rotates pairs by 0, 7, 14, 21, 21, 14, 7 and 0 positions.
Each pair has the same input position in blocks equidistant from
the middle. Its arm order reverses at every step. This cancels the
linear association of pair position with block index. Irregular clock
spacing and the actual hardware schedule can still confound time.
The probe uses the third layout and the angle comparison uses the
fourth. Both have wire order 53, 39, 54, 52, 33, 55. The five echo
layouts exclude that edge. A temporal association cannot identify
the edge as the cause of a change on those layouts.

The optional `--timing FILE` reads a JSON object with eight ordered
`jobs`. Each supplies an integer `epoch` from 0 through 7, a distinct
20-character lowercase alphanumeric `job_id`, `backend` ibm_kingston,
a common timezone-aware `calibration`, integer `shots` 512, `rep_delay`
0.00002 seconds and the block's ordered `pub_names`. The normalized
`executor.chunk_timing` uses local scalar indices 0 through 137.
The `metrics` object supplies timestamps for creation, running and
completion, and a settled integer charge from 2 to 10 seconds within the running
interval rounded up. The upper limit proposes a per-job execution
budget. The lower limit screens implausibly small receipts under the
planned shot loop. A new schedule requires a fresh check of both limits.

The proposed sequential design requires one complete executor chunk
per job inside its running interval. Each job finishes before the next
starts. The final completion must fall within two hours of calibration.
A midpoint gap cannot exceed half the span. Each chunk covers at least
2.55 seconds (the planning estimate of 2.556 rounded down) and
at most 10 seconds and one tenth of the first-to-last midpoint span.
The span must reach 60 seconds. These design choices bound the
observation window. They do not establish a physical drift time scale.

The result `structure_only` checks clock consistency. A fabricated
receipt can satisfy it. Acquisition still requires independent provider
retrieval, equality of submitted and returned inputs, recovery tags,
calibration values, measured registers, counts and digest-bound archives.
Evaluate visibility and the signed interval separately in each block.
A pooled phase can hide a sign reversal. The 0, 4, 16 depths identify
a linear phase only modulo π/2 per CZ. Any signed interpretation
requires an independently justified branch.

The signed manifest maps each six-bit register to physical qubits in
classical bit order for its own family. The direct probes check the
partner preparation, X and Y rotations, CZ depths and barriers against
that layout. The correction acts before each target CZ on wire 53
alone. The other angle placements measure simultaneous changes under
unchanged instructions. They cannot test an active correction on
another edge. Detuning and spectator coupling remain alternatives
to a gate error.

At the planning snapshot the summed instruction and repetition delays
give 20.445 seconds for the eight blocks. This excludes job overhead.
One chunk per job, a maximum gap and the calibration age are proposed
restrictions on the study. Other legitimate provider records can fail
them. The ordinal position of a part inside a chunk gives no execution
time. Its index identifies the program.

A visibility floor alone cannot settle the sign. For a conditional
95% family of 96 independent-shot axis means with equal retained
counts n and magnitude V, the angular bound is
`asin(2 sqrt(log(192/0.05)/n) / V)`. Even at zero residual the
shared-reference unwrap needs eight times this bound below π.
At V = 0.65 this fails at both 384 and 512 kept shots. Even with
512 kept, the margin is about −0.069 rad. Pooled precision cannot
rescue an unresolved window. A depth-one check could distinguish
the π/2 aliases after removing the ideal partner sign, but changes
the exposure and needs its own validation.

An ideal statevector check gives the same X and Y means to within
4 × 10⁻¹⁵ at −0.14 and −0.14 + π/2 rad per CZ for both partner bits
at the three reference depths. At depth one the complex means differ
by √2 after multiplication by the ideal partner sign. A signed device
claim also needs a bound on asymmetric readout bias for each block.

The offline Runtime 0.51.0 Sampler preparation check runs each block
independently with 512 shots, scheduler timing, a 20 microsecond
repetition delay and a 10 second execution option. Each block retains
138 circuits in order. A scalar item has shape `()` with argument shape
`(0,)`. The postprocessor retains the circuit metadata. This check
establishes client encoding only. The live runner groups equal-shot
static programs together. It cannot guarantee eight sequential
settled jobs under a shared reservation for this design.

## Four-depth sequential acquisition

The separate [series runner](../../../gororoba_quantum/kingston_series.py)
binds one manifest and its QPY bank by digest. The input directory stays
with the private acquisition case. Each of eight windows adds four
one-CZ programs to the 138-program design. Each has 74 echo, 50 angle
and 18 probe programs, all at 512 shots. Total exposure is 581,632 shots.
Five echo placements measure changes in their own contrasts. Only the
53–39 replica supplies the primary signed probe.

From the repository root, with the [pinned interpreter and thread limits](../../runbooks/python-style-and-libraries.md#sequential-kingston-client),
prepare a read-only record using the default account.

```sh
"$PYTHON" -B -W error gororoba_quantum/kingston_series.py \
  --kingston-series "$DESIGN" --out "$PRIVATE_OUTPUT" \
  --max-execution-seconds 10 --max-total-execution-seconds 80 --reserve-seconds 60
```

A submission requires a separate approved written case. Use
`scripts/approved_run.sh` with the same arguments, `--kingston-series`
first, adding `--reviewed-record` and `--reviewed-sha256` for the exact
approved dry directory and lowercase record digest. The wrapper check
is `"$PYTHON" -B -W error kingston_series.py --check-case` from
`gororoba_quantum/` with RUN supplied by the wrapper. Use absolute
private input and output directories. The wrapper creates a second
binding record. The fresh plan must match both records in calibration,
used target values, circuit bank, exposure, code and dependencies.

One account lock spans the series. Refuse queued or running jobs on
the active instance at every quota read. Before sending, reserve ten seconds
for every outstanding window and keep sixty seconds free. Require at
least 140 seconds initially. Each settled charge plus the prior charges
and outstanding ceilings must fit eighty seconds. A service charge
above the requested limit stops later jobs. The client cannot reverse
a charge or exclude other hosts, aliases, lock directories or clients
that bypass the wrapper.

The first attempt spends both approvals and creates a persistent
`ibm-kingston-reserved.json` in the lock directory. The record stores
the recovery tags before each send and the identifier on acceptance.
Read back each job independently, preserve the raw register strings
and metrics, verify the final bill and health, then refresh quota.
Require a remaining-time debit equal to the settled charge. Compare
decimal seconds. Require a steady balance between jobs and during
each pair of admission reads. Equal outside usage can mask a delayed charge, so
the account must remain idle apart from the series.
A lagging debit or simultaneous rolling credit can stop the case.
Check actual initialization and delay, measurement level, scheduler
timing and calibration at job start and both chunk endpoints. Wait
15 seconds after the immediate quota check before refreshing the next target. Seven such waits
provide 105 seconds of pacing outside the QPU charge estimate.
For n remaining windows including the next send, require strictly
more than `w n + 15 (n - 1)` seconds of calibration life. Use the larger
of 2.60 seconds and the compiled shot loop per window for w. At the
floor the first send needs 125.8 seconds. This lower bound excludes
queue and client time. A later calibration change still stops the series.
After eight settlements, record timing eligibility separately. A gap
failure withholds time inference. Only the successful final wrapper
check releases a settled reservation.
A failed or interrupted series leaves the reservation in place. On
exit 4 or 5, never retry. Under the same account lock, reconcile each
attempt by exact run and batch tags, returned inputs, raw data and
final usage. Retain the evidence. Leave an ambiguous reservation in
place. After reconciliation an operator can archive the marker under
a unique name. Keep every consumption marker. The case checker rejects attempts interrupted after
dispatch. It cannot resume them. Use the bound client versions for
release. A new acquisition needs its own case.

The [window checks](../../../gororoba_quantum/kingston_windows.py)
use the worst single assignment cell's eight-window probability of
missing 461 correct shots under fixed independent errors. Above 5%
the plan stops. The four-depth case also requires the union bound
across all 144 cells and eight windows to stay at or below 5%. Measured controls must all pass in every window. Require
one complete scalar chunk per job, each lasting 2.60 to 10 seconds,
chronological job lifetimes and calibration age at most two hours.
The midpoint span must reach 60 seconds, each width at most a tenth
of that span and each gap at most half of it.

Retain at least 384 partner shots per axis and magnitude at least
0.65 per vector. Remove the ideal sign (−1)^(bit × depth). For 128
conditional axes the independent bounded-shot radius per axis is
`sqrt(2 log(256/0.05)/kept)`. Combine each pair in quadrature and
take the arcsine after dividing by the measured magnitude. For angular
errors a0, a1, a4 and a16, the shared baseline gives a branch tolerance
of a1 + (3a0 + a4)/4 and a long residual tolerance of 3a0 + 4a4 + a16.
Ambiguous or inconsistent branches withhold the interval. A passing
diagnostic still withholds physical sign and persistence pending
readout-bias qualification. An incomplete series cannot measure the
specified time contrast.

Runtime 0.51.0 drops scheduler and stretch settings when decoding
executor inputs. The runner checks the v2.0 options on the SDK's job
response before decoding that same response into circuits. A schema
change stops the series. The [review record](../../archive/reviews/kingston-series/record.md)
lists receipt mutations and limits. The [support and timing review](../../archive/reviews/kingston-series/support.md)
covers both expired plans and the later client changes. Final release
verifies the completion digest, archived file hashes, the final metrics
digest, reconstructed chunk clocks, control evidence and debit in
each window. A changed or missing record keeps the
reservation in place.

The assignment screen substitutes calibration point estimates for error
probabilities. It gives no unconditional guarantee about the next run.
At equal magnitudes and retention, the long residual bound is eight
times the angular radius. At magnitude 0.65 and 512 retained shots
it exceeds π. Even unit visibility cannot establish linearity. For
`θ(d) = −0.01 d − π d²/96`, the long residual is −2π and wraps to
zero. A linear fit can then identify the wrong slope. Keep the
physical interpretation withheld until a readout transfer bound and
coverage checks support it. A diagnostic-only acquisition needs its
own explicit scope and approval.
