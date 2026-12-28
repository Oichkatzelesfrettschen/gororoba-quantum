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
