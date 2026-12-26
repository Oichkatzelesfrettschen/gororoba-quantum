# gororoba-quantum agent guide

This file carries the repository's own rules and overrides the user-level
guide where they differ. CLAUDE.md loads it. [docs/README.md](docs/README.md)
maps every document, [docs/PYTHON.md](docs/PYTHON.md) holds the interpreter
and dependency inventory, and [ci/AGENTS.md](ci/AGENTS.md) holds the gate
machinery.

The workspace guide, `AGENTS.md` in the directory above the primary checkout
(kept in the private gororoba-infrastructure repository as
`workspace/AGENTS.md`), holds the rules shared by every gororoba repository:
ownership, the boundaries between repositories, shared checkouts and the
pull-request shape. Read it together with this file; this file governs where
the two differ.

## Layout and gates

- The modules run from gororoba_quantum/, factoring/ with `-m`, and form no
  installable package.
- Reusable acquisition readers and analysis functions live in
  gororoba_quantum/ and take explicit inputs (`qi_records.py` is the
  Quantum Inspire reader); scripts select inputs and call them. Acquisition
  facts, experiment definitions and analysis results stay distinct. A
  compatible new acquisition reuses the existing reader and analyzer without
  a copy of their implementation or a change to another module's
  configuration; new code answers new scientific behavior or an unsupported
  record format, never a new job id or path. A digest-bound historical
  producer keeps its bytes, and a change that would alter its identity or
  meaning lands in an explicitly versioned successor
  (`qi_zz_map_qx_analysis.py` succeeds the `--analyze` mode of the pinned
  `qi_zz_map_qx.py`). A superseded unpinned implementation leaves once its
  callers migrate. Record integrity and scientific behavior are tested on
  bounded fixtures; historical replays, digest and source checks live in
  ci/gates.json and run on demand ([ci/AGENTS.md](ci/AGENTS.md#on-demand-gates)),
  never in a workflow.
- The `pr.yml` checks `lint`, `types` and `spelling` green on the head admit a merge. Each job ends within 45 seconds
  (owner, 2026-12-25); `full.yml` runs the test and contract suites nightly, and a red main
  is repaired before the next merge. No local gate run or premerge replay is required before a
  push, which overrides the local replica of the slowest CI lanes in the
  `land-changes-through-pr` skill; `sh ci/pr_checks.sh tests PATH` runs
  touched tests under the hosted environment.
- Before each push, every touched Python file passes through
  `"$PYTHON" ci/pinned_tool.py` for ruff format, ruff check and mypy
  ([ci/AGENTS.md](ci/AGENTS.md#code-style-tools)).
- Python starts with `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096` in
  local shells too; the combined Qiskit Rust and Aer OpenMP extensions
  require it.
- Every CPU-bound loop over independent items runs through parallel.py, and
  a serial loop over such items is a defect review rejects, unless its whole
  serial run, at the largest size its callers use, is measured under 100 ms
  and the time is recorded ([ci/AGENTS.md](ci/AGENTS.md)). Items that share
  a seeded generator draw every input first, then map. A batched replicate
  estimator keeps the scalar arithmetic bits
  ([vectorized-fits](docs/runbooks/vectorized-fits.md)).
- Every command whose cost or correctness depends on its options (solvers,
  simulators, Python pools, compilers, cloud launchers, resource limiters)
  runs only after the review in
  [compute-flags](docs/runbooks/compute-flags.md).
- Mock outcomes (`--native-dry-run` timing) never enter scientific analysis
  or measured visualizations.
- A change to live_run.py or experiments.py is proven by `sh ci/pr_checks.sh tests`
  and a local `sh ci/pr_checks.sh gates` run; a live dry run (`"$PYTHON" live_run.py
  --out ../results/live`, a record under results/live/) belongs to a change
  of calibration admission, the approval comparison, the submission path or
  execution readiness, and to every case that heads for `--submit`.
- The Rocq proof sources and their generators live in gororoba-math: sources under `rocq/quantum`, generators under
  `ci/quantum-sources/`, and `ci/check_quantum_sources.sh` and `ci/replay_quantum_bundles.sh` there run the
  generators and the retained replays against this checkout (`GOROROBA_QUANTUM`). This repository tracks no `proofs/`
  directory, compiles no Rocq and runs no Rocq workflow. A new or changed source lands by a pull request in
  gororoba-math (listed in its `rocq/quantum/_RocqProject`), followed here by a bump of `ci/gororoba_math.pin` when a
  record cites it. `gororoba_quantum/math_sources.py` verifies the sources that retained records cite (a
  `proofs/NAME.v` ledger row or an evidence entry of the claims registry) and no other: the pin names a
  commit at which each cited source keeps its recorded sha256, so it moves to any commit that leaves those bytes
  unchanged, and a changed cited source lands in a successor file. A local run resolves the checkout through
  `GOROROBA_MATH` (unset ends the run with a message; `ci/fetch_gororoba_math.sh` fetches the pin). A record names a
  source as `gororoba-math:rocq/quantum/NAME.v`. A published replay bundle keeps its bytes and its `proofs/NAME.v`
  reads, which the gates that declare `requires: ["gororoba-math"]` supply from a shadow root of the cited sources. A
  generator that a retained ledger binds (`scripts/cd_sign_rocq_ast.py`, `scripts/cd_sign_source_ast.py`,
  `gororoba_quantum/target_flip_certificate.py`, `docs/evidence/cd-tower-kernel-certificates/kernel_certificates.py`
  with `certificates.json`; and in `docs/evidence/a5-gaussian-certificates/` `span_certificate.py`, `render_span.py`,
  `span.json` and the README, which row A5-500 of the findings ledger cites, with `gaussian_certificates.py`, which
  both generators import, and `left-inverses.json`, which they read) keeps its bytes here as the record of the commit
  that ledger names or cites, and no gate renders a source from it; the live generator is the file of the same name in
  gororoba-math, where a change lands.

## Seeds

Every new random seed, on any provider or simulator, comes from a quantum
random number generator: a numpy or `random` generator seed,
`seed_transpiler`, `seed_simulator`, a Perceval `compilation_seed`, a
bootstrap or null-calibration seed. The ANU QRNG serves first
(`"$PYTHON" scripts/anu_qrng.py draw --out docs/evidence/anu_qrng`);
[docs/notes/qrng/README.md](docs/notes/qrng/README.md) holds the fallback
order, quotas, key files and approval rule of every source. The code or case
cites the draw file and the index of every value it takes, in index order,
each value used once. A seed that reproduces a retained record, an approved
plan or a known compiled mesh is an identifier and keeps its value, because
the record's replay and the approved-record comparison depend on it. The seed
follows the job's question, not the circuit: a job that reproduces an earlier
result imports the earlier seed constant by name, and a new job on an earlier
circuit that needs its own randomness takes new values from a draw. A CLI
seed goes through `qrng_seeds.add_seed_argument`.
`ci/seed_provenance.py` enforces the ledger: `sh ci/pr_checks.sh tests` accounts every
seed literal and admits every allocation, owned and reserved row, nightly in full.yml,
and gate `core-behavior-01` adds the checks that read the retained tree
under results/: case-manifest ownership of a draw and the runtime ledger
([ci/AGENTS.md](ci/AGENTS.md#seed-ledger)).

## Grounding and algebra

Never guess or estimate hardware specifications, timing budgets, algebraic
conventions or mathematical invariants; import or validate against the
registered repository artifact (`docs/notes/ibm_quantum/`,
[ibm_heron_platform](docs/notes/ibm_heron_platform.md),
`docs/evidence/heron_platform/targets.json`, gororoba-math `rocq/quantum/`).

- `a -> L_a` is a linear encoding, never an algebra homomorphism.
- `|0>` is `e_0 = 1`, the identity, never the zero vector. A zero product is
  a heralded branch of zero probability while the full state keeps norm 1.
- Algebra index bit `b` sits on register qubit `b` (little-endian, as in
  Qiskit outcome strings).
- A sign register needs `|->` for phase kickback; `|0>` records a which-path
  label.
- Certify every zero-divisor pair with `cd_core` before circuit work.
  `gororoba_quantum/cd_core.py` is the specification, and a package result
  enters evidence only through a declared map onto it, checked on every
  basis pair.
- A hardware probe of an algebraic property passes the mutation test (the
  ideal observable changes when the property is removed), lists its arms +,
  -, -, + and decides against a null arm
  ([Hardware probes](docs/notes/algebra_circuit_rules.md#hardware-probes)).
- The account reaches ibm_fez, ibm_kingston and ibm_marrakesh, all Heron r2:
  156 qubits, heavy-hex, basis cz, id, rz, sx, x and xslow. The live Target
  is the timing authority (dt 4 ns), and `service.backends()` precedes naming
  a backend. IBM removed pulse-level control on 3 February 2025.
- Exact replays compute in global monomial orderings only
  ([computer-algebra](docs/runbooks/computer-algebra.md)).

## QPU time and calibration

- The plan allows 600 s of quantum time on a rolling 28-day window: usage()
  reports a usage_period that ends at the moment of the call, so each second
  spent returns 28 days later and no reset date exists.
- One Open Plan account runs every case, the default saved account. IBM's
  service description for the IBM Quantum Compute Service (i126-9425, 5.8(b))
  makes an attempt to circumvent Open Plan limits, including one user's use of
  multiple accounts to obtain more runtime, a violation of those terms and of
  the IBM Cloud Service Agreement, and grounds for immediate termination of all
  associated and future Open Plan access associated with that user. No
  second Open Plan account is opened or used. `GOROROBA_IBM_ACCOUNT` stays unset or empty for a case's
  dry run, `--submit` and `--collect`; it names another saved account only for
  a paid or institutional instance, and then stays the same across the three.
- The same description limits the service to the client's internal research
  and development: never embedded in or used in support of a commercial
  offering, and never in production (5.4). It admits the client, its employees
  and contractors; it forbids renting, leasing or otherwise providing the
  service to any third party, and providing commercial IT, hosting or
  timesharing services to any third party; and it forbids acting as a proxy
  for an entity to which the service would otherwise be unavailable under the
  terms of the Agreement (5.6). This repository's rule is stricter:
  no job runs on behalf of another person, and another person's idea enters
  only as input to a case this repository designs, runs and publishes.
- Routing. A simulation of 14 qubits or fewer runs on Kaggle kernels through
  `scripts/kaggle_run.py` ([docs/notes/kaggle/README.md](docs/notes/kaggle/README.md)),
  each notebook session with a written case (see Hardware services). A 15-qubit run waits for the user's approval of a written case
  naming its substrate (a Kaggle T4 x2 or Tuna-17 through Quantum Inspire) and why that one answers the
  question. IBM hardware serves 16 or more qubits, or a smaller run whose
  question concerns the device itself; its case states why Aer cannot answer
  it.
- Every `--submit` waits for the user's approval of a written case: what the
  run measures, why noise simulation cannot answer it, and its expected
  seconds. The binding dry run and `--submit` run back to back as
  `sh scripts/approved_run.sh --check CMD -- FLAGS`. A fresh plan that
  differs from the approved record writes an `approval_required` record and
  sends nothing ([qpu-submission](docs/notes/ibm_quantum/qpu-submission.md)).
- Calibration is a property of the run. live_run.py fetches each backend's
  Target and properties afresh in the process that decides, compiles,
  simulates and submits, and no calibration value is cached or read back
  from a file to drive a submission. Calibration reads, transpilation, local
  noise simulation, result retrieval and `--preserve-raw` need no approval.

## Hardware services

- A Kaggle CPU or GPU session that finishes inside Kaggle's 12-hour session
  limit runs under the owner's standing approval (2026-11-09: "Kaggle is free,
  run it if UNDER 12 HOURS"); its written case is still recorded before the
  push, and every push carries `--timeout`. Well-scoped long computations on
  the owned hosts (the Windows workstation and the OCI lab) are
  approved the same way: each states its falsifier, host, measured-rate
  runtime estimate and memory budget, and runs to a deadline from that
  estimate rather than to a fixed short cap.
- Every other job on a provider (QPU, emulator, simulator or mock), every
  other provider notebook session, every paid cloud machine, every upload,
  every timeslot booking and every provider QRNG read waits for the user's
  approval of a written case:
  what it measures, why a simulation cannot answer it, the backend, shots,
  expected seconds and expected credits. The free ANU and Outshift QRNG draws
  need none, per the QRNG guide above; a local noise simulation needs none. A
  Quantum Inspire hardware batch also keeps its pause and queue limits, and
  Open Quantum Public Compute makes every uploaded circuit and result public
  and non-confidential (the upload in `prepare_job` is itself the
  publication), so unpublished methods stay off it.
- An account-wide queue grants no authority to cancel another worker's job;
  acquisition decision statements and cancellation authority follow
  [evidence-closure](docs/runbooks/evidence-closure.md).
- Tokens and keys live outside every checkout and never enter a commit, log
  or memory; the private gororoba-infrastructure repository records where
  each lives. Provider interpreters and MCP names:
  [providers](docs/notes/providers.md).

## Qiskit skills

Run `/migrate-qiskit-ibm-runtime` with scope gororoba_quantum/ on any change
that touches qiskit-ibm-runtime (primitives, options, jobs, service,
backends, sessions or batches), on any change to its pin in requirements.txt
and after every monthly skill update
([qiskit-skills](docs/runbooks/qiskit-skills.md)).

## Records

- Raw files under `raw/<job_id>/` are never rewritten by a later collection
  or analysis. A retained run enters docs/state/research_state.json with a
  refreshed ledger or inventory in the change that retains it; the claim
  that interprets it is a later change, and `research_state.py --check`
  reports the acquisitions no claim cites yet
  ([results-index](docs/runbooks/results-index.md)).
- Proposed, open and exploratory claims sit in docs/state/research_state.json;
  established, withdrawn and superseded ones in
  docs/state/research_state_resolved.json. The two files are one registry
  (gororoba_quantum/research_registry.py), and `research_state.py --write`
  moves a claim whose status changed.
- A record names an IBM Cloud instance only by a 12-hex sha256 of its CRN.
- Tokens, account identifiers and local absolute paths stay out of every
  commit. The IBM credential lives in the qiskit account store, whose
  location the private gororoba-infrastructure repository records. Account identifiers are credentials, account
  and instance ids, CRNs and email addresses. A public platform handle (the
  GitHub owner in every repository URL, the Kaggle username in a kernel or
  dataset slug `owner/slug`) names published work, and records keep it so
  `collect` and `status` resolve the kernel.
- External-only sources (`redistribution: excluded_without_permission`) stay
  out of this tree. Their reading copies live in the owner's documents
  repositories, gororoba-documents-public when the file's own license allows
  redistribution and gororoba-documents-private otherwise
  ([docs/README.md](docs/README.md#source-cache-and-reading-copies)).

## Documents

[docs/README.md](docs/README.md) is the map and decides where a document
lives; read it before writing one.

- Extend before adding. A fact has one home; a second area that needs it
  gets a link, and a deduplication merges the fact up to the nearest home
  every reader reaches, never into sibling copies.
- A new document gets its map row or an inbound link in the same change;
  `scripts/check_markdown_links.py` fails on a broken link or anchor.
- Raw provider data (`raw/<job_id>/`), a record an approval hashes (an
  approved plan, the `approved_run.sh` comparison record, a submitted case)
  and a published replay bundle keep their path and bytes, and a correction
  lands in a new document that the old one's map row links. A derived
  analysis record or document that a ledger or digest binds is corrected in
  place, in the change that refreshes the binding ledger or digest, since git
  keeps its history and no approval or replay identity rests on it.
- A move runs through `git mv` and updates every reference, ledger and gate
  in the same change. Session-local scratch stays in the ignored `docs/local/`.
- JSON plan records own work status; run `scripts/plan_tracker.py check`
  ([plan-tracker](docs/runbooks/plan-tracker.md)).
- An AGENTS.md holds rules a session cannot derive from the tree, kept short;
  reference tables, procedures and measurements live in the docs they
  describe, with a pointer.

## Worktrees

- Each session edits in its own worktree under `~/worktrees/gororoba-quantum/<branch>`. The primary checkout stays on
  clean main, because sessions sharing one checkout share its staging area, and one session's commit sweeps in
  another's uncommitted files.
- `main` changes only through a pull request whose `pr.yml` checks pass, merged as below. After the merge the session
  pulls main in the primary checkout, removes its worktree with `git worktree remove`, and deletes the branch locally
  and on the remote.

## Reviews and merges

- Before the hosted review, run the local review the change's tier takes
  (T0 to T3, read by `workspace/review_tier.py`), as the workspace guide
  states (`workspace/AGENTS.md` in gororoba-infrastructure, "Reviews and
  merges").
- Hosted review runs in a fixed order, each stage at most once per PR: Codex,
  then the owner. No Copilot review is requested, assigned or watched on any
  PR (owner, 2026-11-17). When
  the PR is a merge candidate the operator requests the Codex review through
  `workspace/codex_review_request.sh PR` in gororoba-infrastructure, run from
  this repository's checkout. It posts `@Codex review` and refuses a request
  whose PR diff equals the last reviewed head's, that would open a second
  round, or that the shared Codex usage does not cover
  (`workspace/codex_usage.py`, run before `gh pr ready`); the runbook linked
  below locates that checkout. The operator then
  answers and resolves every thread in one push, and reports the PR's
  state to the owner, who decides the merge or a further round: further
  automated rounds have found new edge cases without converging (PR #712 ran
  eight). A merge of main or a regenerated view earns no request,
  `.coderabbit.yaml` keeps CodeRabbit silent, and when the Codex app reports
  exhausted code-review quota the owner decides how the PR proceeds.
- Reply to each thread's root comment beginning `Fixed in <commit>`,
  `Refuted:` followed by the refuting source line, or `Boundary:` followed by
  the documented limit and the follow-up issue, then run
  `workspace/resolve_answered_threads.sh PR`. Never resolve a thread whose
  finding has not been read and answered.
- Merge with a merge commit (`merge_method=merge`), which overrides the
  squash option of the `land-changes-through-pr` skill. A branch whose history
  needs a rewrite, such as one that carried an AI trailer, publishes under a
  new name, because the permission harness denies force-push. Merge stacked
  PRs bottom-up, and retarget the next PR to main before deleting a merged
  base branch, because deleting a base closes every PR that targets it. The
  full loop is in [codex-review-loop](docs/runbooks/codex-review-loop.md).

## Code Review Rules

The hosted Codex review reads this section beside the rules above, which all still apply.

### Statements and their evidence

- Compare each statement added to a ledger row, a record or a document with what its script or proof decides. Report a
  status or a quantifier wider than that: `proved` on samples, every field read at two primes, every level read at one, a
  mean given as a count. Safe path: a narrower statement, or the argument that carries it further beside it.

### Checks that can fail

- For each new test, control or falsifier, find a wrong result that it would accept. Report a result whose one check is a
  recomputation by the code that wrote it, a threshold that the data cannot reach and a control that holds for another reason
  than the one given. Safe path: a value derived apart from that code, a mutant that fails or a second route to the number. A
  replay gate of `ci/gates.json` is no such report, and a hardware probe keeps its own mutation test.

### Inputs that were never read

- Follow the empty, missing and boundary inputs of a new estimator, search or exclusion to its verdict. Report a verdict they
  reach as if read: an uncovered cell counted as a null result, an exclusion that ignores the edge of its range. Safe path:
  an explicit skip with its count, or a failure.
