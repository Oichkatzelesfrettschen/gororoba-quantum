# Quandela credit and billing optimization

The planning reference for sizing every Quandela Cloud job a case designs:
what a job costs, how many iterations, samples and shots fit in one, and how
long each job shape takes on `qpu:belenos`. The end-to-end procedure for
designing, reviewing and running a case is
[strategy.md](../notes/quandela/strategy.md) section 1b.

The free plan is metered in seconds, not credits: 600 QPU seconds a month, shared
by qpu:belenos and qpu:ascella ("The free plan in seconds"). The offer record dates
from 2026-11-30; that this account changed on that day is an inference. Seconds set how much a month holds. The credit tariff below still
prices `plan` and explains every job up to 2026-11-28.

The credit tariff, in force to 2026-11-28, starts at 1 credit per completed job
plus 1e-6 per billed shot, the shots used capped at its largest iteration's
`max_shots`, so a case's credits are set by its job count; packing settings
into the iterations of a few jobs cost an order of magnitude less than one
job per setting. This runbook states the measured
rule, the limits that bound packing, the pitfalls that change what a job
does, and the arithmetic for planning a case. The price figures are the
Explorer offer on this account; the live `qd_platforms` row and the portal
stay the authority, and every written case restates them from
`qd_platform.py plan`.

## The free plan in seconds

Documented, read 2026-12-22 from Quandela's public offer list and billing help
([extract](../evidence/quandela/explorer-offer-2026-12-22.json)); the offer
record dates from 2026-11-30:

| Item | Value |
|---|---|
| Free QPU time | 600 s a calendar month, one balance for qpu:belenos and qpu:ascella |
| Charge | the seconds a job runs; a job reserves time at launch and gets the unused part back, and a failed job gets all of it back |
| Too little time left | the job cannot be created; the Explorer plan cannot buy time |
| Unused time | does not carry over |
| Simulators | consume no time |
| Job limits | 300 s a job, 1 running, 1 queued, `job_priority` 0 |
| Jobs or runs a month | no count of jobs or runs is stated; the record still carries `monthly_quota` 200 from the credit plan |

What 600 s hold, with jobs = floor(600 / seconds). Durations are the `duration` of
retained `results.json` files, except the row marked as an estimate:

| Job shape | Seconds a job | Jobs a month | Source |
|---|---:|---:|---|
| A job at the 300 s limit | 300 | 2 | offer record |
| qpu:belenos, 36 one-photon iterations | about 246 | 2 | estimate at 6.83 s an iteration ([BDSC case](bdsc-qualification-case.md)) |
| qpu:belenos, 5 six-photon iterations | 213 to 245 | 2 | 97aaf094, 83074d81 and six more |
| qpu:belenos, 24 one-photon iterations | 144 to 176 | 3 or 4 | a593971c, 8456bb3c and more |
| qpu:belenos, 10 one-photon iterations | 64 | 9 | a3eb02eb |
| qpu:belenos, one computation | 14 | 42 | aa4218f1, a5f0a8a4 |
| qpu:ascella, 96 iterations | 288 to 289 | 2 | d54d0e9d, f27ad639 |
| qpu:ascella, 72 iterations | 221 to 268 | 2 | fee9dd00, ffb03f3c |
| qpu:ascella, 64 iterations | 186 to 194 | 3 | 6ef8e8db, 6400527c |

The help text names no reserved amount. Job 3733c348 (2026-12-22, cap 90 s)
added its 43 s to the usage report, so the unused part is not charged. If a job reserves its full
`max_duration`, a month's last job needs 300 s free even when it runs less
(hypothesis; the next job that starts with less than 300 s left tests it). The
help text also names no reset hour or zone, and the job token reads no balance:
the month's use is the change in `duration_seconds` of `qd_usage` for the two
QPUs since the month began. `qd_platform.py month` prints what is used and left, from the last
report that a retained run read before the month (midnight in Paris, the earlier of the
two candidates); jobs of the old month after that report count as used, so the figure left is a lower
bound. On the stored reports it gives 309 s left for 2026-12-23, the figure of the
portal's balance page that day. `month --left N` stores the page's own figure beside the
token, which then serves for the rest of the month; use it when jobs ran elsewhere or no
run was retained, from a page loaded after the last job ended. A running or queued job is
absent from the report, so `plan` counts it with 300 s. Conflict in the source: the same offer record still
carries `monthly_quota` 200 and a job example priced in credits.

## Vocabulary

| Term | Meaning in Perceval 1.3 and on the service |
|---|---|
| job | one POST to `/api/jobs`: one experiment, one mitigation list, one or more iterations |
| iteration | one `ComputationIterator` entry: its own circuit parameters, input state, compilation seed and sample and shot budgets |
| sample | one returned outcome that passes the experiment's photon filter |
| shot | one detection event of at least one photon; with one input photon and `min_detected_photons` 1, shots and samples nearly coincide |
| `max_samples`, `max_shots` | the per-iteration stopping budgets; the job stops an iteration at whichever it reaches first |
| credit | the account's billing unit to 2026-11-28; `plan` still prices a case in credits |

## The billing rule

The rule of the credit plan, which charged every job up to 2026-11-28.

Charge per job = 1 + price_per_shot x S, with price_per_shot = 1e-6 on
qpu:belenos and qpu:ascella and 0 on the simulators, and

- S = the shots the job actually used, for a one-computation job;
- S = the smaller of the shots the job used over all its iterations and the
  largest iteration's `max_shots`, for a completed iterated job.

The model therefore starts at 1 credit on a QPU and on a simulator
alike, and a QPU job adds one millionth of a credit per billed shot. A
completed simulator job costs 1 credit whatever it samples. A job that ended
in `error` or `canceled` can leave the usage report's credits unchanged. Of the
149 retained runs whose own usage report before submission and after
collection differ by exactly one job within one calendar month, 11 read a zero
credit delta (seven errors and four cancellations); with the sibling runs'
pre-submission reports that `charged()` also takes as the later report, 151
runs form one-job windows and 13 read zero (eight errors and five
cancellations). Every completed job in that historical sample shows a positive delta.
The [gauge cases](#belenos-gauge-cases) test that observation separately. An
iterated job whose total shots exceed its largest `max_shots` pays that
ceiling; one that stays below it pays the shots it used. When no usage delta
isolates a charge and the result reports no shots used (a failed iteration
that omits `nb_shots_used`, or no result), `qd_platform.py` `charged()` bills
the largest `max_shots` in full, so a stand-in shot count never lowers the
bill.
`scripts/qd_platform.py` `plan` prices `estimated_credits` with the smaller of
the billed shots and the estimate, so `estimated_credits` predicts the charge
and `credit_ceiling` bounds it.
Pinned case records that state the older full-cap rule keep their bytes; the
[billing-rule successor](../evidence/quandela-billing-rule-successor/README.md)
names each one and the field it supersedes.

Evidence: every retained run under `results/quandela/runs/` holds the usage
report before submission (`submission.json`) and after collection
(`results.json`). Their difference on the job's platform is the charge:

| Job | Form | Iterations | Shots used | Largest iteration max_shots | Charge |
|---|---|---|---|---|---|
| 7af74302, 8d28f121, a5f0a8a4, c0db42f6, 3d95587b | single | 1 | 10000 | 20000 | 1.01 |
| aa4218f1 | single | 1 | 1500 | 3000 | 1.0015 |
| f945a01d, fa847dfd, 0f0f242b, 445e0482, 4e208d22, f9e13312 | iterated | 16 | 1500 per iteration | 3000 | 1.003 |
| b8e2ec0c | iterated | 32 | 1500 per iteration | 3000 | 1.003 |
| c2eea262 | iterated | 24 | 1500 per iteration | 3000 | 1.003 |
| 46b810ae | iterated | 24 | 10000 per iteration | 20000 | 1.02 |
| c1eb1cbb | iterated | 9 | up to 60000 | 120000 | 1.12 |
| every sim:belenos job | single or iterated | 1 to 16 | any | any | 1.0 |

Across every retained run under `results/quandela/runs/` (151 hold a usage
report on both sides: 136 completed, 8 error and 7 canceled), each of the 136
completed jobs sits in a window whose job counter advanced by exactly one
within one calendar month, and the rule reproduces every one of those 136
charges to 5e-6 credits. On qpu:ascella, 38 completed iterated jobs have such
a window. Twenty-seven used at least their largest `max_shots` and were
charged that ceiling (1.016384 to 2.6 credits, among them the two jobs of the
CZ process tomography at 1.4 and 2.6). Eleven used fewer shots and were
charged what they used: the job of run
`2026-10-30T190300Z-qpu_ascella-a5-kernel-slice` used 60,000 shots over six
iterations under a largest `max_shots` of 100,000 and was charged 1.06
credits, where the ceiling alone gives 1.10, and ten jobs of 65,536 shots
under a largest `max_shots` of 131,072 (the `ascella-context-single-*` and
`ascella-sedenion-cancellation-*` runs) were charged 1.065536, where the
ceiling gives 1.131072.

The 16 measured qpu:belenos charges and 1.01 for job 7419efb8, whose
before-report predates retention, sum to 17.2255, the qpu:belenos total of
the usage report read on 2026-10-21. The rule reproduces every credit spent
on that platform in that report. strategy.md section 1 and
[form-dwell-decomposition.md](../notes/quandela/form-dwell-decomposition.md)
record the same rule from the first iterated jobs.

## Belenos gauge cases

The [gauge case review](../archive/reviews/gauge-budget/record.md) checks the
shot limits, usage windows and settlement assumptions.

On 2026-12-14 UTC, two completed single-photon template jobs each advance
the usage counter by one. Each window shows zero change in the sum of
`credits` and `free_credits`. The second submission starts with the same
totals as the first collection. The case and raw result SHA-256 prefixes
identify the two runs, which are retained with their reading
([gauge quench](../evidence/quandela/gauge-quench/README.md)) outside the historical sample above.

| Case | Raw result | Iterations | Shots | Seconds | Tariff | Usage delta | Approved ceiling |
|---|---|---:|---:|---:|---:|---:|---:|
| `d044b97348c8` | `83ffd79fb5f9` | 17 | 34,000 | 109 | 1.034 | 0.000 | 1.100 |
| `c56a8bc92bda` | `9a4b6a976a19` | 21 | 42,000 | 139 | 1.042 | 0.000 | 1.100 |
| Combined | | 38 | 76,000 | 248 | 2.076 | 0.000 | 2.200 |

Each iteration allows up to 100,000 shots. The largest iteration limit
caps the billed shots for each job at 100,000. The tariff reproduces the plan
for both jobs. Both jobs ran after the
offer record of 2026-11-30 and lasted 248 s. The change to seconds is the reading
that fits both zero deltas (inference: the record's date is its creation, and no
source dates the change for this account). Count the 248 s against December's
600 s. The usage totals of 2026-12-22 still show no later credit charge.

## What bounds packing

| Limit | Value | Source |
|---|---|---|
| Duration of one job | 300 s (`max_duration` of the Explorer row), counted from `start_time` | `qd_platforms`, `plan` refuses a longer case; see "Job shape on qpu:belenos" |
| Time per iteration on qpu:belenos | grows with the photon count: about 7 to 9 s for one photon, 46 to 50 s for six | "Job shape on qpu:belenos"; one-photon: 6.3 s plus 26 us per sample (c1eb1cbb: 9 iterations, 166000 samples, 61 s predicted and measured; 46b810ae: 157 s predicted, 149 s measured) |
| Time per one-computation job | 13 to 15 s whatever its samples | aa4218f1, a5f0a8a4 |
| Time per iteration on qpu:ascella | about 3.0 s whatever its shots: 2.9 to 3.2 s over jobs of 5 to 96 iterations, so a job fills the 300 s at about 100 iterations | `status.duration` of `results.json` over the iteration count in the retained qpu:ascella runs (96 iterations in 288 and 289 s, 64 in 186 s, 5 in 16 s) |
| Time per iteration on sim:belenos | about 13 to 14 s | 1d7160c1 and 32b28fe8, 16 iterations in 212 and 230 s |
| Transmittance behind the rates | 2.69 to 2.95 % | `perfs_at_plan` of the retained runs; the rate scales with it |
| Jobs in flight | 1 running and 1 queued | `qd_availability` |
| What one job shares | one experiment (circuit structure and photon filter) and one mitigation list | Perceval `RemoteComputer.prepare_payload` |

An iteration can change only parameters, the input state, the compilation
seed and its budgets. Settings that need different circuit structures, or
different mitigation lists, go in different jobs; settings that differ only
in parameter values share one. A fixed circuit with free phase and splitter
parameters therefore turns many settings into one job.

## Planning arithmetic

For a case of N settings, k iterations per job and n samples per iteration,
with max_shots = h n per iteration (h = 2 leaves room for shots that miss the
photon filter):

- jobs J = ceil(N / k), and k t(n) stays within a fraction of 300 s that
  leaves room for a slower acquisition (0.6 in the BDSC case, 0.9 for a
  shape whose iteration time a retained job of the same shape measured),
  with t(n) the iteration time of the case's shape ("Job shape on
  qpu:belenos"; 6.3 + 26e-6 n for one photon);
- credits = J (1 + 1e-6 h n) on a QPU, J on a simulator;
- seconds = J k t(n) on qpu:belenos.

The seconds are the budget. An iteration costs about 6.3 s before its first
sample and 26 us for each one-photon sample, so a case with few iterations and
many samples buys the most statistics per second, and a case with many settings
pays mainly for its iterations. Under the credit rule the optimum was the
fullest possible job, since each job cost 1 credit.

## Job shape on qpu:belenos

The fixed cost of an iteration, not its samples, sets how many iterations a
job holds, and that cost grows with the number of photons the iteration
injects. Durations of the retained runs (`duration` of `results.json`, which
counts from `start_time`):

| Shape | Jobs | Iterations | Samples per iteration | Shots per sample | Duration | Per iteration |
|---|---|---|---|---|---|---|
| one photon, mesh settings | f945a01d and five more | 16 | 1500 | 1 | 107 to 136 s | 6.7 to 8.5 s |
| one photon, BDSC qualification | 2524f061 and four more | 12 | 300000 | 1 | 87 to 115 s | 7.3 to 9.6 s |
| one photon, BDSC stationarity and drift series | 29a3d112 and eleven more | 24 | 100000 | 1 | 165 to 176 s | 6.9 to 7.3 s |
| two photons, `min_detected_photons` 2 | 6de00147, 04f3d55a | 8 | 2048 | about 74 | 101, 117 s | 12.6, 14.6 s |
| three photons, postselected teleportation | f918c870, e7f527ce, 137c771c | 6 | 1200 | about 1,800 | 125 to 186 s | 21 to 31 s |
| six photons, one-iteration packed series | 15a50126 and nine more | 1 | 60000 | 1 | 52 to 55 s | 52 to 55 s |
| six photons, 24-mode template | dc348230 (cut), c17b8312 | 12, 5 | 6000, 30000 | 1 | 300 s cut after 6, 230 s | at most 50 s, 46 s |

- **Samples are nearly free in time.** At `min_detected_photons` 1 a
  sample is one detection event, and the rate is the returned global
  efficiency times the 4.94 MHz clock: 0.0034 in dc348230, about 17,000
  samples per second. Thirty thousand samples add under two seconds to a
  46 s iteration, and 300,000 one-photon samples fit inside an 8 s
  iteration. Under a coincidence filter the shots per sample, not the
  samples, set the acquisition time (about 1,800 per three-photon sample).
- **The per-iteration cost scales with photon count**, about 8 s per photon
  across the shapes above (medium confidence: four photon counts whose
  circuits and filters also differ; a job that varies the photon count at
  fixed circuit and filter would settle it). Plan a new shape from the row
  with its photon count, and measure the first job before sending the rest.
- **Coincidences cost shots, and shots bill.** A sample that needs k
  photons detected together costs many shots: about 1 for one photon, 74
  for two (6de00147, 04f3d55a) and 1,800 for three (f918c870, e7f527ce),
  roughly 24 times more per added photon at transmittance near 5 %. The
  shot ceiling of the largest iteration caps the bill at 1e-6 per shot, so a
  three-photon iteration of 1,200 samples carries a 3,000,000-shot ceiling
  and a job of at most 4 credits. Extrapolated, a four-photon coincidence costs about
  43,000 shots per sample and a six-photon one about 25 million (medium
  confidence until a four-photon job measures the factor), so six
  interfering photons all detected cannot fit one sample into a job, while
  six photons in separate blocks read at one click per sample cost one shot
  each (`belenos_mode_swap_interleaved`).
- **The clock.** `duration` counts from `start_time`: a packed-series job
  that waited 1,382 s in the queue reports 34 s, so queue time and
  calibration windows before the start never count. A cut job reports the
  cut plus its teardown (318 s for 708bb40d, 339 s for dc348230).
- **A cut.** The service stops the iteration in progress at 300 s, returns
  every completed iteration with counts (the rest as missing entries). A
  cut job, dc348230 (canceled with a reported duration of 339 s after 6 of 12
  iterations), billed 1.018 credits: 1 plus its 18,000-shot ceiling, since its
  six returned iterations alone used 36,000 shots. The billing rule above
  covers completed jobs, and this observation agrees with its cap.
  Put the iteration the analysis can best spare last, so a cut costs it
  rather than a reference iteration.
- **Shape rule.** Take k = floor(0.9 x 300 / t) iterations at the measured
  per-iteration time t of the shape, then raise the samples per iteration
  while the time stays within the margin, since a one-photon sample adds
  only 26 us. When the statistical error is
  dominated by something samples do not reduce, such as per-seed compiled-mesh
  error ([strategy.md](../notes/quandela/strategy.md) section 7, "Per-seed
  mesh variance of a share"), spend the iterations on more compilation
  seeds instead: `belenos_mode_swap_interleaved` runs three replicate seeds
  per layout in five-iteration jobs of 30,000 samples for 1.09 credits each.

## Worked case: the BDSC six-state qualification

`docs/evidence/bdsc/qualification_case.json` has 96 settings: two
preparation templates, two processing policies, two epochs, two pairs and
six states.

| Plan | Jobs | Trials per setting | Credits | Seconds | Power (all 128 contrasts) |
|---|---|---|---|---|---|
| one job per setting, margin 0.05 (superseded plan, power not in the frozen record) | 96 | 45000 | 104.64 | 1656 | |
| one job per setting, margin 0.02 | 96 | 300000 | 153.6 | | 0.9845 |
| 8 jobs of 12 iterations, margin 0.02 | 8 | 300000 | 12.8 | 1354 | 0.9845 |

Each job fixes a circuit and a mitigation list, so the two policies need
separate jobs; the two templates do not, because both are parameter
settings of one union circuit. The eight jobs are one per pair, policy and
epoch, which keeps every cross-template comparison inside one job. Each
12-iteration job takes about 169 s. The same 8 jobs at 45000 trials would
cost 8 (1 + 1e-6 x 90000) = 8.72 credits, so the tighter margin costs 4.08
credits more.

## Pitfalls that change what a job does

- **Payload version.** Perceval 1.3.1 builds a version-2 body only when the
  processor record carries `specs.commands` (`RPCBasedCommunicationLayer.send`).
  Without it the body is version 1, and the round trip back to version 2
  drops an explicit empty mitigation list, so the job runs under the
  server's default; without it Perceval's fallback `sample_count` also
  rejects `compilation_seed`. `qd_platform.payload_version_basis` installs
  the server command set of a frozen record of the same worker
  (`pcvl_version` and `software_versions` equal) and records the basis in
  the plan ([calibration.md](../notes/quandela/calibration.md), "Record
  fields Perceval reads").
- **Credit ceiling in plan.** `plan` prices `credit_ceiling` with the
  largest iteration's `max_shots`, the most the rule above can bill, so a
  written case's `--max-credits` and `--per-job-credits` cover it;
  `estimated_credits` prices the smaller of those billed shots and Perceval's
  shot estimate.
- **Mitigation default.** `mitigations = None` applies whatever default the
  server holds: DetectorBalancing on sim:belenos, none on qpu:ascella, and
  undeclared on qpu:belenos since its record lost `default_mitigations`.
  An explicit `[]` is the only policy the request fixes.
- **Converted results.** DetectorBalancing and PhotonRecycling return
  corrected probability estimates; a count drawn from one is not a Bernoulli
  trial ([bdsc.md](../notes/quandela/bdsc.md), M3). PhotonRecycling needs a
  fixed input of at least three photons, and every one-photon case disables
  it.
- **Requested mitigations on qpu:belenos.** With `known_mitigations` absent
  from the record, Perceval treats any requested mitigation as unknown to
  the server and runs its correction on the client, splitting the job into
  sub-computations.
- **Simulator jobs.** A completed sim:belenos job cost 1 credit to 2026-11-28 and
  consumes no time under the present plan; it still waits for an approved case. A
  local Perceval SLOS run of the same experiment costs nothing and checks
  the circuit's ideal output.
- **The shot budget caps the bill of an iterated job.** A job pays the
  smaller of the shots it used and its largest iteration's `max_shots`, so a
  `max_shots` far above the samples an iteration needs is charged only when
  the job's total shots reach it; set it from the expected filter pass rate
  so the ceiling stays near the expected charge.

## Before a submission

1. Compute J and its seconds with the arithmetic above, and compare them with
   what is left of the month's 600 s. A case that needs more spans months.
2. Run the circuits locally (`bdsc_cases.py --local` for the BDSC case) so
   no QPU time is spent finding a construction error.
3. Run `qd_platform.py plan` and read its credit ceiling, payload version
   basis and body before the written case. `plan` and `submit` refuse a QPU job
   whose expected seconds exceed what is left of the month, and warn when only
   its `max_duration` does.
4. Read `qd_usage` before and after each job: the growth of `duration_seconds`
   on the QPU is the time charged. A growth of `credits` or `free_credits`
   departs from the seconds plan and stops further submissions.
