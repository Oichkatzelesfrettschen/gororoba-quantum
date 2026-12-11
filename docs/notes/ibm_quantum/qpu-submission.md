# QPU time, calibration and submission mechanics

The root AGENTS.md section "QPU time and calibration" states the policy: the
600 s rolling window, the one-account rule, the routing rule and the
approval workflow. This guide holds the mechanics behind that policy: how a
submission binds to its approved dry-run record, how calibration identity and
prediction reuse work, the qubit exclusion option, the per-instance inventories
and the Kaggle noise-snapshot rule.

- IBM's Open Plan also offers a one-time 180 minutes over 12 months, opt-in,
  to an account that has used 20 minutes in any 12 months
  ([IBM blog 2026-03-16](https://www.ibm.com/quantum/blog/open-plan-updates),
  surveyed in [n21_feedforward_backends.md](../topics/n21_feedforward_backends.md));
  the account counts its own usage, and at the 600 s window it reaches
  1200 s across at least two 28-day windows.
- The plan allows 600 s of quantum time on a rolling 28-day window: usage()
  reports a usage_period that ends at the moment of the call, so each second
  spent returns 28 days later and no reset date exists.
- Simulations of 14 qubits or fewer run on Kaggle kernels through
  `scripts/kaggle_run.py` (`push`, `status`, `collect`), which bundles the
  entry's repository imports with `kaggle_kernel/` (the kernel program and
  its AGENTS.md), installs qiskit 2.6.1 and qiskit-ibm-runtime 0.51.0 with
  qiskit-aer 0.18.2 (or qiskit-aer-gpu-cu11 0.18.2 on a GPU), proves the
  hypercomplex package stack before the entry runs, and retains the output
  under results/kaggle/.
  Each Kaggle notebook session waits for the user's approval of a written
  case (root AGENTS.md, "Hardware services").
  A kernel runs on a CPU machine by default and on a GPU only when its
  widest density matrix reaches `local_compute.GPU_MIN_ACTIVE_QUBITS`;
  [Simulation on Kaggle](../kaggle/README.md#simulation-on-kaggle-cpu-gpu-and-ci-replay)
  gives the machine choice, the GPU setup and the CI replay rules.
  `docs/notes/kaggle/` holds the workflow, the measured
  substrates and the package-stack guide. Kaggle allows two concurrent GPU
  and five concurrent CPU batch sessions per account.
- A 15-qubit run is decision-gated: it waits for the user's approval of a
  written case, which names its substrate from the access inventory and
  says why that one answers the question.
  - Simulation: an optimized Aer run on the build host or on a Kaggle
    T4 x2. `SnapshotSimulator.run` cache-blocks the state across both T4s,
    and a 15-qubit density matrix takes about 4 s there
    (`docs/notes/kaggle/substrates.md`). The case's run first applies
    `docs/notes/kaggle/gpu-runbook.md`: local rehearsal, vectorized
    estimators, a sized timeout.
  - Hardware: Tuna-17 through Quantum Inspire, under its submission rules
    ([Quantum Inspire](../quantum_inspire/README.md#binding-rules)). `submit` refuses while any hardware job of the
    account is unfinished or ended under `HARDWARE_PAUSE_SECONDS` ago, so
    the run cannot overlap another session's job. Fifteen of 17 qubits
    include qubits the Tuna-17 notes exclude for readout or coupler faults
    (`docs/notes/quantum_inspire/experiments.md`), so the case names each
    one it uses.
- IBM hardware serves 16 or more qubits, or a smaller run whose question
  concerns the device itself (a named qubit's readout, detuning or drift);
  its case states why Aer cannot answer it.
- A kernel's
  noise comes from a retained `gororoba_quantum/calibration_snapshot.py`
  export, whose `--export` requires every gate and readout channel to equal
  live_run's noise model, and a Kaggle result enters the research state
  only through a CPU replay gate on a reduced case.
- Every `--submit` waits for the user's approval of a written case: what the
  run measures, why noise simulation cannot answer it, and its expected
  seconds. The case is written against a submit-free dry run, and the
  `--submit` command names that run with `--approved-record`, its record.json
  digest with `--approved-record-sha256`, and the case's seconds with
  `--max-execution-seconds` (the Sampler's max_execution_time, which the
  service enforces; the dry run is made with the same value, since the
  policy carries it). `--max-total-execution-seconds` caps the sum of all
  job ceilings, and `--reserve-seconds` names the retained quota.
  `--seed-transpiler` (the first of the `--seeds` consecutive transpiler
  seeds) and `--seed-simulator` take a new acquisition's seeds as
  `qrng:<draw>#<index>` through `qrng_seeds.add_seed_argument`; their
  defaults reproduce earlier runs. A non-default spelling joins the record's
  policy and its `seed_source`, whose experiment is the originating dry run,
  so the submission repeats the dry run's spellings; the change that retains
  the dry run adds the ledger rows with `ci/seed_provenance.py
  --add-runtime`. The fresh plan must match the record in experiment
  digest, shots, policy (twirling, DD, budget floor, execution ceiling),
  dependency versions, IBM Cloud instance, groups, backends, seeds, layouts,
  replica qubits, fused PUB manifests, calibration values at the refresh and
  again at each batch, and QPY bytes, or the run writes an
  `approval_required` record and sends nothing. The calibration binds by
  value: each dry-run group records `calibration_fingerprint`
  (`live_run.calibration_values` over its packed circuits: the Target timing
  constraints, error and duration of every routed instruction, T1 and T2 of
  every touched or delayed qubit, and each measured qubit's asymmetric
  readout channel), so a republished `last_update_date` with every value
  unchanged keeps the approval and the run records the accepted timestamp
  pair under `approved_record.calibration_values`, while any changed value
  refuses. An approved record without fingerprints keeps the timestamp rule,
  and timestamps compare as instants whatever their UTC offset. Right after
  the first discovery, before planning, the submission checks the approved
  isa.qpy circuits against the fresh Target and properties by the same rule
  and writes `approval_required` in seconds. When the source digest,
  dependency versions, simulator seed, policy, compiled circuits, QPY bytes
  and every group's calibration values equal the approved record's, and
  every recorded Aer batch ran on CPU by a route the host's GPU cannot
  change (`local_compute.host_independent_route`), the submission copies the approved predictions (`reuse_approved_predictions`)
  and, for a matched family whose approved search held one routed candidate
  set under the same contracts, tiers, PUB cost inputs and optimization
  budget, the approved design (`approved_family_design`) instead of
  simulating; any differing input re-plans in full, and the run records
  `prediction_reuse` with the approved record's digest. The submission plans only over
  the backends the approved record found eligible
  (`live_run.approved_backend_scope`), so a
  backend whose queue or status changed after the dry run cannot enter the
  plan; an approved backend that turns ineligible still refuses through the
  comparison. `--exclude-qubits BACKEND:Q[,Q|A-B...]` withholds named qubits
  from placement whatever their calibration; the policy records it, so the
  approval binds it, and every snapshot, the per-batch one included,
  applies it. The first batch consumes the approval by writing
  `approval-consumed.json` into the approved record's directory, so a second
  invocation on the same record sends nothing. Calibration reads,
  transpilation, local noise simulation, result retrieval, and `--preserve-raw`
  need no approval.
- The binding dry run and its submit run as one command,
  `sh scripts/approved_run.sh [--attempts N] [--check CMD] [--log DIR] -- FLAGS`
  from the repository root, with FLAGS the case's live_run.py flags. It holds
  one exclusive lock per `GOROROBA_IBM_ACCOUNT` value from its first plan
  until it and each live_run.py it started have exited, so a second runner
  with that value on the same host exits 6 and sends nothing while a runner
  with another value proceeds. The lock joins neither two values that name
  one instance nor runners on two hosts, and a direct `live_run.py --submit`
  takes none. It plans,
  runs CMD from gororoba_quantum/ with RUN set to the dry run's directory (a
  self-check, a placement check, a digest or budget comparison), and on success
  submits with the identical flags, the record and its digest. The submit
  runs CMD again before each batch's send (`live_run.py --pre-send-check`),
  with RUN set to the run directory, or for an envelope batch to a view of it
  whose planning snapshot is the batch's own; a failure there sends nothing
  and spends no approval. A backend
  republishes its calibration many times a day, and any changed value
  touching the packed circuits refuses the submit, so the plan and the submit
  run with no operator review between them: the review belongs to the case
  and its rehearsal dry run, and the binding run's checks are mechanical. A
  refusal sends nothing and leaves the approval unconsumed, and the runner
  plans again up to N times (default 3). A consumed approval ends the run:
  success needs a zero exit and `submission.complete` in the submit's record,
  and a failed or partial submission exits 4 with no retry. Independent jobs
  of one case run as successive invocations, each with its own seeds:
  approved_run.sh holds one submit lock per `GOROROBA_IBM_ACCOUNT` value,
  and a second invocation with the same value exits 6. The case's binding table records the dry run, its digest and
  calibration after the submit.
- A case that waits on a calibration chains the runner after
  `sh scripts/wait_calibration.sh [--interval S] [--deadline S] -- BACKEND
  --baseline FILE [--qubits LIST] [--min-moved N]`, which reads the backend's
  published properties every 60 s by default (one read takes about 5 s) and
  exits 0 once the stamp moves and, with `--qubits`, once the reported T1 and
  T2 each moved on `--min-moved` of those qubits (default half). Kingston
  republishes its stamp every 15 to 60 minutes and refreshes T1 and T2 once a
  day; the published stamp trails the calibration by 5 minutes or more, so a
  job can execute under a calibration its plan never read.
- Envelope approval. A record whose `envelope` section carries schema
  `msq-envelope-v2` (`--family measurement-sequence-envelope`) is the one
  exception to value binding; schema `msq-envelope-v1` records keep their
  fixed 20 us and 50 us delays, summed cap and greedy layout rule. The approval binds the experiment digest, the
  family definition, shots, seeds, Sampler policy, instance, dependency
  versions, the layout rule (`msq_envelope.layout_rule_v2`, the width-qubit packing at
  CZ-graph distance 3 of lowest summed readout error) and its width, the
  repetition-delay ladder 20, 30, 40, 50 and 60 us, the ceiling rule
  (`ceil(1.5 * (planner charge + 9 us per shot))` per ladder step), the total
  cap C (`--max-total-execution-seconds`, 5 s to 240 s) and the replan bound,
  and a fresh plan keeps the approval while every ladder ceiling stays at or
  below the approved one;
  attempt 1 sends at 20 us when its ceiling fits C and the remaining quota
  minus the reserve, reserving nothing for attempt 2, and attempt 2 takes the
  smallest ladder step above attempt 1's delay that fits C and the live quota; calibration values are inputs the submission
  re-reads. At submit live_run plans on the live calibration, and before each
  send `envelope_drift` recompiles the family on a fresh snapshot and compares
  the fused PUBs' QPY digest and manifests with the plan; a change of the
  rule's qubit set, a carried dt duration, the capabilities, the exclusions or
  the compiled bytes re-plans, at most `msq_envelope.MAX_REPLANS` times. Each
  attempt writes `approval-consumed-attempt-N.json`, and attempt 2
  (`--envelope-fallback RUN_DIR`) runs only on the fallback signature of
  `msq_envelope.fallback_permitted`, within the cap C, and repeats attempt
  1's `--pre-send-check CMD` when attempt 1 ran one
  ([design](../../design/measurement-sequence-adaptive-envelope.md)). Every
  other family keeps value binding.
- Calibration is a property of the run. live_run.py fetches each backend's
  Target and properties afresh in the process that decides, compiles,
  simulates, and submits; no calibration value is cached or read back from a
  file to drive a submission.
- Account selection. One Open Plan account runs every Open Plan case (root
  AGENTS.md, "QPU time and calibration"); records that name another account
  keep their history.
  `GOROROBA_IBM_ACCOUNT` selects the account for every script through
  `gororoba_quantum/ibm_account.py` (`open_service`); unset or empty
  constructs `QiskitRuntimeService()`, which takes an account from the
  environment when `QISKIT_IBM_TOKEN` is nonempty, and otherwise the saved
  account marked default, then the channel's default-named entry, then any
  saved entry of that channel, then another channel's default-named entry (the
  n21 runners refuse a nonempty token); every Open Plan case uses that default. A case written against a paid or institutional instance names
  its saved account for its dry run, `--submit` and `--collect` alike: the approval binds
  `instance_sha256_12`, so a submit refuses when the service resolves a
  different instance (two names that resolve to one instance pass), and
  `--collect`, `--preserve-raw`, ghost_calibrations.py and
  compare_submitted_circuits.py raise when the service resolves an instance
  other than the record's. Each
  instance has its own inventory, `results/live/qpu-job-inventory.json` for
  the default and `results/live/qpu-job-inventory.<instance_crn_hash>.json`
  for another (observe_qpu_job_inventory.py refuses to overwrite a file that
  records a different instance), and its own `qpu-job-retention-audit` file;
  reconcile_qpu_inventory.py assigns each raw archive to the instance its
  run record names and checks coverage, the usage-window sum and the reserve
  per instance, while the historical-job and campaign accounting bind the
  default instance. The `ibm_account.py --self-test` in gate `core-self-test-05` (`tests/test_cli_self_tests.py`)
  holds the account selection and the instance refusal.
- Retaining a collected run. `sh scripts/retain_run.sh RUN ID FAMILY
  QUESTION`, under the run's `GOROROBA_IBM_ACCOUNT`, joins a run directory to
  the tree with every register that enumerates retained jobs, in one change,
  and leaves only the claim to write: the runtime seed rows, the instance's job
  inventory (`scripts/observe_qpu_job_inventory.py`, a service read), the
  retention audit (`scripts/reconcile_qpu_inventory.py`, which writes each
  instance's audit and creates the file exclusively), the submitted-circuit
  comparison (`scripts/compare_submitted_circuits.py --append`, a read of
  each new audited job's submitted program that writes one row file per job
  under the running Qiskit release's ledger; the procedure is in
  [the comparison README](../../evidence/submitted_circuits/README.md)), and
  the registry (`scripts/research_state.py --write`, with the claim that cites
  the run). Run-family registers (the ghost, scaffolding-exposure and
  local-member CZ records) follow the gates that read the run. Gate core-281
  fails while an audited job has no comparison row, and the
  `research_state.py --check` gate while a retained run is missing from the
  registry.

## Queue depth and wait

A backend's `pending_jobs` count does not bound the wait for a job's start.
`live_run.py` `ineligible_reason` applies `--max-pending` as a plain ceiling
on that count. Measured on 2026-10-29: `ibm_kingston` reported 78 pending
jobs at plan time, under the readout-actor case's ceiling of 100, and the
three approved jobs stayed QUEUED with no running timestamp from 01:58 UTC
until the operator cancelled them at 19:11 UTC, 17 h 13 min later
(`results/live/qpu-job-retention-audit.f59f9992321c.json`). The three
replacement jobs on `ibm_fez` ran from creation to finish within 25 s
(19:16:09.95 to 19:16:34.76 UTC, run
`results/live/2026-10-29T191606.826758Z`). A case that needs a start within
hours sets its ceiling from a same-day observation of the backend, and a
stalled job gives a case no authority over another worker's job on the
shared queue. Hypothesis: queue position on a shared backend is not
first-in-first-out, or its depth drains unevenly; one backend pair on one
day cannot separate the two.

## Dynamic-circuit job split

The Qiskit skill `migrate-qiskit-ibm-runtime` ran circuits through the
client-side Sampler in its local verification and established the job split
live_run.py uses
([qiskit-skills.md](../../runbooks/qiskit-skills.md)). In runtime 0.50, gate
twirling sends circuits through samplomatic boxing, which rejects `if_else`,
and IBM's Sampler rejects dynamical decoupling on dynamic circuits. So
live_run.py sends circuits with mid-circuit measurement, reset, or
feed-forward in their own job, with twirling and dynamical decoupling off.
