# BDSC six-state qualification case

This runbook orders the consistency case that
`docs/evidence/bdsc/qualification_case.json` defines and
[bdsc-qualification.md](../design/bdsc-qualification.md) motivates. The case
tests whether returned observations behave as one fixed linear effect on
independently prepared states; it certifies no subspace. A pass supports
proposing the 160-setting run in its own written case and never starts it.
No step here is authorized until its written case is approved
([AGENTS.md](../../AGENTS.md#hardware-services)).

## Prerequisites

1. `"$PYTHON" scripts/bdsc_certificate.py --check docs/evidence/bdsc` passes
   on the revision that builds the case, so the cells, margin, trials and
   cost ceiling are the frozen ones.
2. `docs/evidence/bdsc/provider_contract.json` carries a provider answer for
   `uncorrected_observations`, `count_provenance` and
   `preparation_control`. A capability still `unresolved` is either answered
   first or named in the written case as the question this run tests.
3. `scripts/bdsc_cases.py --check results/quandela/cases/bdsc_qualification`
   passes: the 8 case directories, one per pair, policy and epoch, carry
   each job's processing policy (`mitigations` null for provider defaults,
   an empty list for the empty policy), which `qd_platform.py` writes into
   the job body, and each setting's template beside its chip column.
4. A fresh `qd_platform.py snapshot` and a `plan` that passes for
   qpu:belenos with `--admit-status running`. The cases submit parameterized templates, which `plan`
   checks without `specs.architecture`; it reads the architecture only for
   mesh and seeded cases.

## Order

1. Run `qd_platform.py plan --admit-status running` on every run directory and read from it the
   live price per shot, the per-job duration limit and Perceval's shot
   estimate.
2. Write the case: the 96 settings in 8 jobs of 12 iterations (one per
   pair, policy and epoch on the union circuit), 300000
   eligible trials and max_shots = 600000 per iteration (57600000 shots in
   all), the three contrast families with their 0.02 margins at alpha
   0.01, the power of 0.9845 under E0, the two epochs, the credit and
   seconds ceilings restated from step 1 (12.8 credits and about 1354 s
   estimated, 2400 s capped), the QRNG read with its own fields from
   `qrng` in the case record (the keyed ANU Quantum Numbers service, one
   request of 192 uint16 values, about 2 s, no credits, one of the 100
   monthly requests, and why a pseudorandom stream does not serve), the
   stop conditions below, and the interpretation of each outcome from the
   design. Wait for approval; the QRNG read is part of what it approves.
3. Draw one ANU QRNG record of 192 uint16 values with
   `"$PYTHON" scripts/anu_qrng.py draw --out docs/evidence/anu_qrng --length 192 --type uint16 --source aqn`;
   it fixes each iteration's compilation seed and each job's iteration
   order. Rebuild the run directories with `scripts/bdsc_cases.py --write
   DIR --draw RECORD`, which writes the record's repository path, its
   sha256 and every setting's seed and order index into each manifest and
   refuses a record another case already names; pass `--check DIR --draw
   RECORD`, and commit the record and the manifests before the first
   submission.
4. Run epoch 1 in the frozen order. After each job, `collect` and confirm
   that the retained job body carries the requested policy, that the
   result is an integer BSCount, and that the server version and
   calibration identity are recorded. A returned iteration names no applied
   mitigation, so what the default policy received is a provider-contract
   answer, never read from the result.
5. Run epoch 2, all six states of every cell again, separated in time
   from epoch 1 by at least one platform calibration cycle
   ([calibration.md](../notes/quandela/calibration.md)).
6. Read every contrast through `bdsc.contrast_readout` on the one
   simultaneous event, with each policy's observations admitted only when
   the observation contract of the design holds for it; a result converted
   from probabilities gets the likelihood of its own object, never the
   binomial interval.

## Stop conditions

Execution stops, and the remaining settings stay unsent, when
`qd_platform.py plan` refuses the platform, a retained job body differs
from the requested policy or a result is not an integer BSCount, a job
fails, an iteration returns fewer samples than the frozen n or the
one-click eligibility rule excludes more than 1 % of its samples, the
per-run server version or calibration identity cannot be recorded, or spent
credits or seconds reach the approved ceiling. No setting is added or repeated after viewing
outcomes; the stopping rule is fixed n.

## Records

Each run directory keeps the case, the job body, `submission.json` and
`raw/result.json` as the Quandela runner writes them
([README.md](../notes/quandela/README.md)), plus each job's returned
compiled circuit, without which a difference between the two preparation
descriptions cannot be split into preparation and compilation. The cell
readouts and their disposition land under `docs/evidence/bdsc/` with the
run digests they read.

## Amendment of 2026-10-22: one second-epoch job runs before a documented recalibration

The case acquires every setting twice. The first acquisition (epoch 1) ran on
2026-10-21 as four jobs, one per combination of state pair and processing
policy. The second (epoch 2) repeats the same four jobs, and Step 5 requires
it to follow a platform calibration cycle, so that the cross-epoch
contrasts test whether the response reproduces across a recalibration. Each
job's name encodes its state pair (`tc` for target-complement, `mm` for
middle-middle), its processing policy (`def` for the provider's default
mitigations, `none` for an empty mitigation list) and its epoch.

This amendment sends one epoch-2 job, the target-complement pair under the
provider's default mitigations (`tc-def-e2`), before any calibration cycle
since epoch 1 is documented. The job validates the live submission and
collection path at the reviewed collector revision: the freshly built job
body carries the requested policy, and the result, its iterations and any
partial failure are retained and read correctly. At plan time qpu:belenos
reported status `running`, and its published source figures had moved from
their epoch-1 values: HOM visibility 80.4 % against 87.3 to 87.8 %,
transmittance 5.25 % against 6.05 to 6.13 %, g2 0.9 % against 1.0 %. That
movement shows a changed device characterization and does not establish a
recalibration. The job therefore keeps its case name, and its cross-epoch
contrasts carry no claim of reproducibility across a recalibration until
retained evidence places a calibration cycle between it and epoch 1. Its
manifest, compilation seeds, policy, iteration order and 1.6-credit ceiling
stay those of the approved case.

The other three epoch-2 jobs -- target-complement with an empty mitigation
list (`tc-none-e2`) and the middle-middle pair under both policies
(`mm-def-e2`, `mm-none-e2`) -- stay unsent; the amendment below, which
suspends the confirmation design, leaves whether they run to a later
amendment. Every returned result is retained whatever
it shows, and the stop conditions above still govern.

## Amendment of 2026-10-22: a crossed diagnostic replaces the confirmation plan

The [forensic reconstruction](../notes/quandela/bdsc-acceptance-diagnostics.md#forensic-reconstruction-of-the-retained-belenos-runs)
of the five retained jobs shows three things. Superposition settings that
request one output intensity spread far beyond counting noise. The returned
circuits leave the relative phase of the occupied column free. A matched
compilation seed with matched parameters reproduces the returned circuit.
The [design](../design/bdsc-qualification.md#confirmation-design-and-its-falsified-premise)
therefore suspends the confirmation case, and this amendment orders the
diagnostic case that identifies the response components first.

- The three held second-epoch jobs stay unsent: target-complement with an
  empty mitigation list (`tc-none-e2`) and middle-middle under both policies
  (`mm-def-e2`, `mm-none-e2`). Their role as confirmation evidence lapses
  with the suspended design. A later amendment, written after the diagnostic
  readout, decides whether they run. A comparison across a recalibration
  still needs retained evidence that a calibration falls between the two
  executions.
- No separate default-policy repeat of `tc-def-e1` is planned. The
  diagnostic's second block repeats its first block's requests at matched
  seeds under the empty mitigation list. That reproduces the returned
  circuits while the compiler's component model holds, and it keeps provider
  processing out of the comparison.
- Three labels stay separate. An engineering repeat repeats a request. A
  repeated reference under documented conditions also matches the returned
  circuit and the beam-splitter digest. A comparison across a calibration
  intervention needs retained evidence of the calibration between the two
  executions.

### Order of the diagnostic case

[case.json](../evidence/bdsc/diagnostic/case.json) holds the case, built by
`scripts/bdsc_diagnostic.py`. It covers the six target-complement states
under both templates, each compiled with four seeds, in two time blocks: 96
instances of 40000 eligible trials under an explicit empty mitigation list,
in four jobs of 24 iterations. Each template-and-seed group of six states
runs inside one job.

1. `"$PYTHON" scripts/bdsc_diagnostic.py --check` passes. `qd_platform.py
   plan` passes on each of the four directories under
   `results/quandela/cases/bdsc_diagnostic/` for qpu:belenos with
   `--max-credits 1.08 --expected-seconds 176.16 --per-job-credits 1.0
   --admit-status running`.
2. The written case restates the plan output: 1.08 credits per job and 4.32
   in all, about 176 s per job and 705 s in all, and Perceval's shot estimate
   within the 80000 max_shots per iteration. It also covers one ANU Quantum
   Numbers request of 100 uint16 values (about 2 s, no credits), the stop
   conditions of the case record and the branch each readout selects. Wait
   for approval.
3. Draw with
   `"$PYTHON" scripts/anu_qrng.py draw --out docs/evidence/anu_qrng --length 100 --type uint16 --source aqn`.
   Rebuild with `scripts/bdsc_diagnostic.py --write --draw RECORD`, pass
   `--check --draw RECORD`, and commit the record and the manifests before
   the first submission.
4. Block 1: submit and collect `b1-j1`, then `b1-j2`; the readout refuses
   a block whose second job started before its first ended. After each
   collection, confirm the empty policy in the retained body, an integer
   BSCount, 40000 samples per iteration, and a returned compiled circuit and a
   positive `physical_perf` per iteration.
5. Block 2 (`b2-j1`, then `b2-j2`) starts at least one hour after block 1's
   last execution ends. No scheduled maintenance window may overlap the
   span from block 1's first execution to block 2's last, a window already
   open when block 1 starts included; the window on the latest receipt is
   2026-10-22 07:30 to 11:00 UTC.
   `b2-j1` repeats exactly the groups of `b1-j2`. After collecting `b2-j1`
   and before submitting `b2-j2`, run
   `"$PYTHON" scripts/bdsc_diagnostic.py --matched-check B1J2_RUN B2J1_RUN`.
   It compares the returned-circuit hash of each of the 24 matched
   instances and exits nonzero on any difference. A difference means the
   compiler's model changed between the blocks: the case stops, `b2-j2` is
   not submitted (one job's 1.08 credits and about 3 minutes saved), and
   the amendment that follows decides the rerun.
6. `"$PYTHON" scripts/bdsc_diagnostic.py --readout RUN_DIR...` reads the four
   runs. The runs enter `docs/state/research_state.json` with their claim,
   and the readout's branch names the next amendment. The readout's
   branches, in the order it reads them, are `recompiled`, `leak` (an
   instance put more than 0.20 of its one-click samples outside the target
   support), `stationarity`, `seed-common` or `seed-interaction`,
   `common-effect`, `inconclusive` and `ensemble-candidate`. It also reports,
   with no branch reading them:
   - `support_conditioned`: every test, reading and calibration shift rerun on
     selected / on-support, the fraction with clicks outside the target
     support removed. Unselected mode 5 holds 0.45 to 3.4 % of an iteration's
     eligible samples in the retained jobs and dilutes each raw fraction by an
     instance-specific factor; this rerun shows which readings that dilution
     carries;
   - `perf_ratio`: r-hat = perf_g / (perf_f + perf_g) of each group and each
     superposition's deviation from it. physical_perf moves with the sample
     budget and DetectorBalancing rescales it
     ([strategy.md](../notes/quandela/strategy.md)), so the ratio is an
     uninterpreted provider diagnostic, not a qualified output acceptance;
   - `calibration_shift`, the common block-to-block change of the
     superpositions, of f and of g (f and g drift apart in physical_perf),
     apart from the heterogeneity
     test the `stationarity` branch reads;
   - `seed_basis`, the seed dispersion of f and g, apart from
     `seed_superposition`, which the seed branches read;
   - whether the outward and reverse returned circuits of a seed alias, how
     many distinct circuits the four superpositions of a group returned, and
     the rank correlation of the deviation with position in the job.

No certification decision is available from this case or from the
retained runs.

## Protocol deviation of 2026-10-23: block 2 job 1 was resubmitted

The first submission of `b2-j1` (4058ce4e) ended canceled before its start
time with 0 samples, an iteration count below the frozen n, and the stop
conditions above then hold every remaining setting unsent. The case instead
resubmitted `b2-j1` (a5a0d2cf) and, after the matched check passed, sent
`b2-j2` (33499aec), with no amendment retained before the resubmission. The
canceled attempt returned no outcome, so no viewed result chose the
continuation, but the continuation lies outside the frozen protocol: the
readout of the four completed jobs is a descriptive reading, and a
confirmation of any of its findings runs under a new amendment.

## Amendment of 2026-10-23: a stationarity case under a frozen stray-detector veto

The [stray-mode veto](../notes/quandela/bdsc-acceptance-diagnostics.md#stray-mode-veto-exploratory)
places the diagnostic's instance-specific block change in output mode 5. That
mode lies outside every selection and target support, and its plan-time
dark-count rate is the largest of any mode. The veto was chosen after the
outcomes were seen. This amendment freezes it, and its case tests it on new
acquisitions
([design](../design/bdsc-qualification.md#stationarity-under-a-stray-detector-veto)).
It is written and committed before any job of that case is sent.

**The held second-epoch jobs are retired.** The three jobs held since epoch
1 are target-complement with an empty mitigation list (`tc-none-e2`) and
middle-middle under both policies (`mm-def-e2`, `mm-none-e2`).

- Their role as confirmation evidence lapsed with the suspended design.
- Their one-compilation-per-setting requests carry neither the veto nor
  matched seeds.
- A confirmation is planned after the stationarity readout, as its own case,
  and it reuses none of them.

**The case.** It repeats the diagnostic's four frozen requests in two
blocks of two jobs. The requests keep the compilation seeds, parameters,
groups, drawn order, circuit and empty mitigation list of the committed
manifests under `results/quandela/cases/bdsc_diagnostic/`, so no new QRNG
read is made. Each iteration takes 100000 samples instead of 40000, with
max_shots 120000; the
[design](../design/bdsc-qualification.md#stationarity-under-a-stray-detector-veto)
states what that sample count lets the primary test resolve.

| Block | Job 1 requests | Job 2 requests | Timing |
|---|---|---|---|
| S1 | `b1-j1` | `b1-j2` | first |
| S2 | `b2-j1` | `b2-j2` | first execution starts at least one hour after S1's last execution ends |

Each block runs every (template, seed) group once, and a group that runs as
job 1 in S1 runs as job 2 in S2. A job-slot effect that is additive and the
same for every group cancels in the common superposition shift. The
group-by-block contrast confounds a slot effect with a group-specific change
between the windows, and the design reports it as confounded.

**Readout.** It reads every test on two eligible sets:

- *Primary:* detector 5 removed from every pattern before the one-click
  rule.
- *Secondary:* mode-5 one-click samples subtracted from the eligible count.

The primary falsifier, the coincidence test with its conditional calibration,
the common-shift reading and the reported-only quantities are the design's.

### Order of the stationarity case

1. **Build.** `scripts/bdsc_stationarity.py --write` builds the four
   request directories under `results/quandela/cases/bdsc_stationarity/`
   and the case record
   [case.json](../evidence/bdsc/stationarity/case.json) from the diagnostic
   manifests. Each manifest binds its source manifest's sha256 and keeps
   the diagnostic's QRNG binding. `--check` proves that every request
   equals its source in every field except the family and the sample and
   shot budgets.
2. **Plan.** For each directory, `qd_platform.py plan DIR --platform
   qpu:belenos --max-credits 1.12 --expected-seconds 213.6
   --per-job-credits 1.0 --admit-status running > PLAN.json` passes, and
   `scripts/bdsc_stationarity.py --plan-check PLAN.json` passes. That check
   requires the receipt's `perfs_at_plan` to hold a dark-count rate for each
   of the 24 modes, with mode 5 above every one of the other 23.
3. **Written case.** It restates the plan output: 1.12 credits and about
   214 s per job, 4.48 credits and about 854 s in all. It also states the
   stop conditions below and the reading of each outcome. Wait for
   approval. No QRNG read is part of it.
4. **Submission and checks.** Submit and collect each job in the order of
   the table. After each collection, and before the next submission:
   - confirm the diagnostic's integrity checks: the empty policy in the
     retained body, an integer BSCount, 100000 samples per iteration, a
     returned compiled circuit and a positive `physical_perf`;
   - run `scripts/bdsc_stationarity.py --matched-check RUN_DIR` against the
     retained diagnostic job of the same requests, which requires every
     returned-circuit hash to equal its counterpart's;
   - record a fresh platform read of the dark-count rates with
     `qd_platform.py snapshot --out results/quandela/bdsc_stationarity_dark/after-JOB`,
     which the readout reads beside the plan-time rate.
5. **Readout.** `scripts/bdsc_stationarity.py --readout RUN_DIR...` reads
   the four runs. The runs enter `docs/state/research_state.json` with their
   claim.

### Stop conditions of the stationarity case

Execution stops, and the remaining jobs stay unsent, when any of these holds:

- `qd_platform.py plan` refuses the platform;
- any of the other 23 modes, selected or on-support included, reads a
  plan-time dark-count rate at or above mode 5's;
- a retained job body differs from the empty mitigation list, or a result
  is not an integer BSCount;
- a job fails, an iteration returns fewer than 100000 samples, or the
  one-click rule (before the veto) excludes more than 0.01 of an
  iteration's samples;
- an iteration returns no compiled circuit or no positive `physical_perf`;
- a returned-circuit hash differs from its retained counterpart;
- S2 would start within one hour of S1's last execution end;
- a scheduled maintenance window overlaps the span from S1's first
  execution to S2's last;
- spent credits or seconds reach the approved ceiling.

**Resubmission rule.** It closes the gap the protocol deviation of
2026-10-23 went through.

- A job that ends canceled before its start time with 0 samples is
  resubmitted once, unchanged, under this amendment, and its run directory
  records the canceled attempt.
- A second cancellation of the same job stops the case.
- So does any job that started and then failed, and any cancellation the
  case did not order.
- A resubmission keeps every timing rule above.

### Calibration hold of the stationarity case

This amendment was committed after b1-j1 ran and before any other job was
sent. After b1-j1 was collected and checked, the b1-j2 plan read
`qpu:belenos is calibration`. The plan step exits before `submit`, so
nothing was sent. The run directory held only the copied request files and
went to the trash.

- **Hold.** A plan refused on a platform status other than available, with
  nothing sent, holds the case rather than stopping it. The job is planned
  again from a fresh run directory when `qd_platform.py plan` admits the
  platform, and is submitted only when `--plan-check` passes on that fresh
  plan. Every other stop condition is unchanged: a platform that never
  returns, a mode at or above mode 5, or a maintenance-window overlap still
  stops the case.
- **Block 1 spans a calibration.** b1-j1 ran before the calibration, and
  b1-j2 and both block 2 jobs run after it. A calibration effect therefore
  enters only the matched changes of b1-j1's requests. The group-by-block
  contrast (b1-j1's requests against b1-j2's) carries it as an additional
  confound beside the slot crossing, and the primary's heterogeneity Q can
  read it as between-request variation. The primary, the coincidence test
  and the excess-variance estimates read as frozen, and the readout reports
  that the b1-j1 pairs cross a calibration.
- **Block definitions.** Both blocks keep their definitions. If the hold
  runs long, block 1's internal span can exceed the one-hour gap between
  blocks, and the readout states block 1's span next to the gap. The
  one-hour rule still runs from b1-j2's execution end.
- **Dark-count snapshots.** The snapshot taken after b1-j1 repeats the
  b1-j1 plan-time reading in every mode: 49520.9 counts/s for mode 5 and at
  most 130.6 for the others. The platform's figures change at calibration,
  not per job, so each after-job snapshot records which calibration was
  current. The b1-j2 plan's figures are the post-calibration reading, and
  they give the share-against-dark-rate question its second point inside
  the case.

**Post-calibration repeat of b1-j1.** The user approved a fifth job on
2026-10-23, before any post-calibration submission: a repeat of b1-j1's
requests after the calibration, so that block 1 sits inside one
calibration. This amendment was committed before that job was sent.

- **Requests.** The repeat submits the frozen
  `results/quandela/cases/bdsc_stationarity/b1-j1/` directory unchanged,
  from a fresh run directory. `admit()` accepts it byte for byte, and
  `--matched-check` compares it with the retained diagnostic circuits as it
  does every job.
- **Order.** After the calibration, the repeat of b1-j1 runs first, then
  b1-j2, then the one-hour gap, then b2-j1 and b2-j2. Each job is collected
  and checked before the next is submitted, and the block timing rules run
  from the repeat's and b1-j2's execution windows.
- **Readout.** `--readout` takes the repeat as block 1's b1-j1 run beside
  b1-j2, b2-j1 and b2-j2. All four runs then lie after the calibration, and
  the primary, the coincidence test and the excess variance read as frozen.
  The pre-calibration b1-j1 run is retained. It enters no frozen test, and
  is reported only as a calibration contrast against the repeat: the same
  24 requests, read across one calibration.
- **Snapshots.** The snapshot taken after the pre-calibration b1-j1 run
  lives at `results/quandela/bdsc_stationarity_dark/before-calibration-after-b1-j1/`.
  The repeat writes `after-b1-j1/`, which the readout reads.
- **Budget.** Five jobs at 1.12 credits and about 214 s each: 5.60 credits
  and about 1068 s in all. That is the approved ceiling for the stop
  condition on spent credits.
- **Resubmission.** The resubmission rule and the hold above apply to the
  repeat as to every other job.
- **A later calibration.** The platform's dark-count figures change only at
  calibration. A change in `perfs_at_plan` between consecutive jobs
  therefore marks an intervening calibration, even when the status read
  available at every plan. Such a calibration inside a block holds the case
  and the case continues: the readout reports which matched pairs cross it,
  and no further job runs, because 5.60 credits is the ceiling.
- **A failed plan check stops the case.** After the calibration, mode 5 may
  no longer be the hottest mode. A failed `--plan-check` is a frozen stop,
  not a hold: the unsent run directory goes to the trash, and the case ends.

## Amendment of 2026-10-24: a drift series of the b1-j1 request

Seven spaced repeats of the frozen b1-j1 request test whether the
superposition excess spread the stationarity readout retained accumulates
with elapsed time. The written case, its stop conditions and its
preregistered analysis are in
[the design](../design/bdsc-qualification.md#drift-series-of-one-frozen-request).
The jobs run unattended from
[bdsc-drift-series.json](../../results/quandela/schedules/bdsc-drift-series.json)
through [the scheduled workflow](quandela-scheduled-runs.md), and the
readout is `scripts/bdsc_drift_series.py --readout SERIES_RUN_DIR...` over
the completed series runs. The runs enter `docs/state/research_state.json`
with their claim on the results branch's pull request, before it merges.

## Amendment of 2026-11-22: the crossed diagnostic at six seed slots in four jobs of 36 iterations

The qpu:belenos request that replaces the frozen 96-instance diagnostic is shape A of the
[packed request](../../results/quandela/cases/bdsc_diagnostic_packed_qpu_belenos/CASE.md), which the owner chose on
2026-11-22. It is written and committed before any job of it is sent; nothing is submitted, and the pre-flight
`qd_platform.py plan` and the owner's approval of the written case remain before the first job.

**Design.** The question, the six states, both templates, the two blocks, the empty mitigation list, 40000 eligible
trials under an 80000-shot cap, the one-hour block gap, the stop conditions, the branches and every threshold of
`scripts/bdsc_diagnostic.py` are unchanged. The seed slots grow from 4 to 6, so the request holds 6 x 2 x 2 x 6 = 144
instances in four jobs of 36 iterations (6 groups of 6 states each). Block 1's first job runs the outward groups of
slots 0 to 2 with the reverse groups of slots 3 to 5, its second job the complement, and block 2 swaps the two
assignments, so `b2-j1` repeats exactly the groups of `b1-j2` and `--matched-check` compares the 36 matched
returned circuits. The estimate is 264.24 s per job by the timing rule (6.3 s + 2.6e-05 s per sample for each of 36
iterations) and about 246 s at the measured 6.83 s per iteration, against the 300 s limit, and 4.32 credits for the
four jobs.

**Files.** The frozen `bdsc_diagnostic.py`, `bdsc_diagnostic_acquisition_case.py` and
`bdsc_diagnostic_acquisition_analysis.py` keep their bytes, because six retained manifests bind their digests and
`ci/gates.json` replays the original readout. The successor is
[`bdsc_diagnostic_v2.py`](../../scripts/bdsc_diagnostic_v2.py) (the layout and the case record, from a fork of the
frozen functions at `SLOTS` 6), [`bdsc_diagnostic_v2_case.py`](../../scripts/bdsc_diagnostic_v2_case.py) (the
builder) and [`bdsc_diagnostic_v2_analysis.py`](../../scripts/bdsc_diagnostic_v2_analysis.py) (the reader). qpu:belenos
is the only admitted platform: a 36-iteration job needs about 480 s on sim:belenos against its 300 s limit. The case
record states in `authorization` that approval covers the provider jobs and that the free ANU draw needs none
([issue 930](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/issues/930)).

**Draw.** [`draw-2026-11-22T083730Z.json`](../evidence/anu_qrng/draw-2026-11-22T083730Z.json) holds 150 uint16
values from the keyed ANU service. The manifests cite indices 0 to 5 as the seeds of slots 0 to 5 and indices 6 to 77
as the order of the 72 block-1 instances (a block-2 instance cites its block-1 match's index); the draw belongs to the
tree's case record, and `draw_claims` refuses it to any other record.

**Power.** Each seed test is a pooled chi-square of seed effects about their group mean over both blocks. Block 2
repeats block 1's returned circuits, so a seed's effect is common to its copies in the two blocks: under seed SD s
over counting error e the statistic is (1 + 2 k (s / e)^2) X + Y, with X and Y independent central chi-squares of
df / 2 degrees of freedom, k = 4 for `seed_common` (the offset is shared by the four superposition states, which
averages their counting errors) and 1 otherwise, and the test rejects above isf(0.01, df) of the null chi-square. The
table gives the seed SD, in units of e (about 0.0025 for one fraction at p = 1/2 and 40000 trials), at which the test
reaches power 0.8 and 0.95:

| Test | df at 4 slots | s / e at 0.8 | s / e at 0.95 | df at 6 slots | s / e at 0.8 | s / e at 0.95 |
|---|---|---|---|---|---|---|
| `seed_superposition` | 48 | 0.950 | 1.165 | 80 | 0.801 | 0.958 |
| `seed_common` | 12 | 0.840 | 1.203 | 20 | 0.664 | 0.879 |
| `seed_interaction` | 36 | 1.053 | 1.317 | 60 | 0.880 | 1.066 |

The retained diagnostic stated no power for these tests. The numbers plan the design under the premises of
independent Bernoulli counting errors, equal errors across the pooled cells, a seed's effect identical in both blocks
and independent across seeds (and across states for two of the tests), which the provider contract does not
establish, so they bound the design and do not certify a reading. A seed effect that changes between blocks moves each
ratio toward the independent-block value, which an earlier version of this table gave (0.789 and 0.927 for
`seed_superposition` at six slots). The same statement sits in the case record under `analysis.power`, and
`scripts/bdsc_diagnostic_v2.py` computes it.

**Order.** Run the steps of [the order of the diagnostic case](#order-of-the-diagnostic-case) with
`scripts/bdsc_diagnostic_v2_case.py --check results/quandela/cases/bdsc_diagnostic_v2_qpu_belenos` for the check,
the four directories under that tree for the plan (the estimate is 264.24 s per job),
`scripts/bdsc_diagnostic_v2_analysis.py --case results/quandela/cases/bdsc_diagnostic_v2_qpu_belenos/case.json` for
`--matched-check`, `--admit-only` and the readout, and no new draw. A change to any bound source needs a rebuild of
the tree, because each manifest binds the digests of `SOURCES` in the builder.

**Status of version 2, 2026-12-22: no job is needed for its three tests.** The owner asked for an analysis of the stored runs first,
then for simulations with the measured noise. The three tests are
decided on retained data with the stray clicks of mode 5 removed. `seed_superposition`, `seed_common` and
`seed_interaction` read resolved under both treatments of that mode, on the diagnostic runs
([bdsc_stray_mode_veto.json](../../results/quandela/bdsc_stray_mode_veto.json)) and on the stationarity runs
([bdsc_stationarity_readout_pinned.json](../../results/quandela/bdsc_stationarity_readout_pinned.json)), and the branch reads
`seed-interaction`. Six slots would sharpen effects that four slots resolve already. The four jobs would take about 984 s of a
free plan of 600 s a month, and the stored manifests no longer match their bound sources.
