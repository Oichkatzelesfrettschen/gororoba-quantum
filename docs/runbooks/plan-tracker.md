# Plan tracker

Planning records preserve next actions and evidence across interruptions. The
entrance (`docs/state/plans.md`) and complete catalogue (`docs/state/plan-catalogue.md`) render on demand
and stay out of Git ([generated views](generated-views.md)).
JSON under `docs/state/plans/` owns work status: `open/` holds every plan that is not closed, and the folder itself the
closed ones. The commands move a file whose state changes sides; after an edit by hand, move it with `git mv`, since
`check` refuses a plan in the wrong folder. The change that moves a plan updates the Markdown links to it, which
`scripts/check_markdown_links.py` names; a reference inside a plan resolves in either folder. Design prose explains mechanisms; the research registry
owns scientific claims; provider approval records own execution authority.

## Capture and query

```sh
export PYTHON="${PYTHON:-python3}"
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
"$PYTHON" scripts/plan_tracker.py capture target-mechanism \
  --summary 'Investigate a bounded mechanism question.' --source docs/README.md
"$PYTHON" scripts/plan_tracker.py list --limit 12
"$PYTHON" scripts/plan_tracker.py search calibration --json
"$PYTHON" scripts/plan_tracker.py show target-mechanism
```

Capture creates an inbox item. `update ID --input FILE` applies a JSON object patch; `--input -` reads stdin.
Flags `--summary`, `--scope`, `--owner`, `--next-action`, `--state` override corresponding patch fields.
`step ID STEP --input FILE` adds or patches a step. Its flags are `--action`, `--acceptance`, `--state`
and `--reason`. Identity fields stay stable. Complex changes can be edited directly in JSON.

Before moving to planned or active, provide scope, owner, next action and steps with action and acceptance.
A step is todo, doing, done or cancelled; one step per plan can be doing. Research steps describe bounded
investigations with stop conditions, rather than promising a theorem on a schedule.

`pause ID --last-result TEXT --next-action TEXT --resume-when TEXT` records a resumption capsule.
`resume ID` restores active status and its next action. A pause condition is an explicit external hold.
`list` and `search` filter by `--state`, `--kind`, `--owner`, `--blocked`; output identifies revision and
truncation count. `--json` supplies structured output. Provider operations remain outside the tracker.

## Record contract

A record needs `schema: work-plan-v1`, descriptive `id`, `kind`, `summary` (up to 300 characters),
`sources`, `state` and `reconciliation` with `status` and `note`. Reconciliation is verified, historical
or unresolved. Sources are existing repository-relative files or HTTPS references. Ignored local files
need a retained successor. Kinds are investigation, implementation, experiment and coordination.

Lifecycle is inbox, planned, active, paused or closed. Optional `related` names plans; `claims` and
`acquisitions` name existing research-registry IDs. Plan `depends_on` references plan IDs or
`plan-id/step-id`; step dependencies use local step IDs or `plan-id/step-id`. Blocking edges are acyclic;
related links may cycle. Cancelled prerequisites do not satisfy dependencies. A runnable prerequisite
later in the list remains eligible.

`step ID STEP --state done --receipt FILE` attaches a receipt with `result`, timezone-aware `observed_at`,
full Git `revision`, and a nonempty `evidence` list of objects containing `ref` and `sha256`.
The command fills `scope_sha256`, binding parent ID/scope/dependencies and the step obligation.
Hashes and revisions must come from actual observations. HTTPS references retain an observed digest but
receive no implicit freshness check; retain sanitized response files for reproducible remote observations.

An evidence `ref` names a whole file, a Markdown section or one record of a shared JSON registry.
Use `FILE.md#heading=Exact title` for a review confined to one section. Quote the reference in the shell.
The selector recognizes a unique, case-sensitive ATX heading (one to six hashes, up to three leading
spaces, optional closing hashes) outside backtick and tilde fences. It hashes the original bytes from
that line through the line before the next heading of equal or higher rank, including subheadings and
trailing whitespace. A sibling edit leaves the receipt fresh. Changes inside, deletion and duplicate
titles require revalidation. Use whole files for Setext, HTML comments, nested containers or cross-section reviews.

A receipt may declare `"required_clauses": ["both commands exit 0", "kernel digest matches bit for bit"]`.
Each phrase must occur in that result and every later result of the same step or plan, ordered by
observation time and then list position. The check folds case and whitespace and respects word boundaries.
Plan-level clauses apply to plan receipts. Step-level clauses apply only to that step.
The comparison covers the current history and declarations present at the merge base.
A declaration added and removed entirely between those snapshots leaves no obligation in either input.
The check verifies wording only. Reviewers verify meaning, including negation, against the evidence.
Reword surrounding prose freely. Keep declaring receipts in history so `check --base` can verify them.
Append reruns after declaring receipts and keep their timestamps at or after the latest declaration.
Existing receipts acquire neither narrower evidence nor new wording obligations retroactively.

A new radial replay may add `"kernel_replay": "results/run.json"` to its receipt.
Use a unique local JSON evidence entry with that path and its raw SHA-256.
Record the map-scale and fingerprint process return codes as the integers
`map_scale_exit` and `fingerprint_exit`. Record the reference and observed
kernel hashes as `baseline_sha256` and `kernel_sha256`. Copy the exact observation timestamp into both the retained record and
the receipt as `observed_at`. Use exactly those five fields. Keep provenance, command lines and timings in separate evidence.
The result reads exactly “Both commands exit 0. Kernel digest matches bit for bit.”
This fixed summary excludes a negation surrounding either required phrase.

The shape check carries the contract forward for that owner. Run
`plan_tracker.py check --base origin/main docs/state/plans` with full history.
For each added replay the gate reads the Git blob at the observation revision,
checks its digest and timestamp, requires two integer zeros and compares two lowercase SHA-256
values. The gate verifies the recorded values. The producer and reviewer still
verify command execution and the origin of the reference digest. Apply the
contract only to a history whose later observations repeat both commands
and whose required phrases fit the fixed summary. Record a failed rerun
as an open obligation with its failure evidence. A failed run supplies
no completion receipt. A separate step carries unrelated follow-ups.
A matching timestamp prevents relabeling an old record with a new time.
Bind all relevant sources separately to detect changes since the run.

For JSON, `FILE.json#COLLECTION/FIELD=VALUE` selects the single object of the top-level array `COLLECTION` whose string
`FIELD` equals `VALUE`, for example `docs/state/research_state.json#claims/id=a5-stiefel-universal`,
`ci/gates.json#gates/name=core-690` or `docs/SOURCES.json#external_pdfs/sha256=e1cf74159d98ce9846fc86e56f0f3e41a21e6d094d2c028635989e9d07223fc5`. Its digest is
`plan_records.digest` of that object (sorted-key JSON), so edits to other records of the registry leave the
receipt fresh, while a changed, removed or duplicated record requests revalidation. A claim of the research registry
keeps the path `docs/state/research_state.json` in its references after it settles and moves to
`research_state_resolved.json`, so the move leaves its receipts fresh. Code, proofs and evidence
bundles keep whole-file references. `digest REF...` prints the digest each reference binds:

```sh
"$PYTHON" scripts/plan_tracker.py digest scripts/plan_records.py \
  'docs/state/research_state.json#claims/id=a5-stiefel-universal'
```

A revalidation moves a whole-registry reference to a record selector when it observes that record; the
receipts already recorded keep the references they observed.

A closed plan needs `disposition` (completed, cancelled, superseded) and `resolution`. Supersession also
needs `superseded_by`. All children must be terminal. Completed plans require all steps done and a plan
receipt whose digest binds the ordered step obligations. `plan_records.obligation(plan)` calculates that
digest for a closure patch. A completed falsification can record a rejected hypothesis. Artifact identity
checks and substantive scientific validation have different evidentiary roles.

A closed plan is history: its receipt revisions pin the bytes it observed, so its cited files need not exist at
HEAD, its view carries no revalidation flag, and an edit or deletion elsewhere never calls for touching its
receipts; freshness holds when a change closes a plan or adds a receipt to it.

Changed evidence requests revalidation while preserving historical completion. Freshness reads only the
newest receipt (latest `observed_at`) of the plan and of each step, so a revalidation reruns the acceptance
and appends a receipt over the current bytes with `step ID STEP --receipt FILE` or `update ID --receipt
FILE`; the superseded receipt stays in the record. Changed obligations
invalidate their receipts: reopen and reassess, preserving prior receipts through Git history or a
successor record. Update commands require the existing records to validate; repair malformed manual edits
before running them.

## Verification and concurrent work

```sh
"$PYTHON" scripts/plan_tracker.py render --write   # optional: the git-ignored entrance and catalogue
"$PYTHON" scripts/plan_tracker.py check
"$PYTHON" scripts/plan_tracker.py check --base origin/main
"$PYTHON" scripts/plan_tracker.py review-merge BASE LEFT RIGHT
```

`render` alone prints the entrance. `check` validates records and the retained inventory offline and
compares no rendered view. `check --base REF` also holds each plan that the change since the merge base of REF and HEAD closes
or gives a receipt: the newest receipt of the plan and of each step must be fresh at HEAD, and each added
receipt must name a revision HEAD descends from. A receipt names the commit it observed, so the evidence file
of an observation can land in the commit after it. Plans the change leaves alone keep the warning-only
revalidation flag. Gate `core-plan-tracker` runs `check --base origin/main` and names the record directory
as its operand, so a pull request that edits only plan records still selects it. CLI mutations serialize through a worktree-local Git metadata lock and replace each record
atomically. Manual editing and CLI mutation of the same record require coordination; manual editors do
not acquire the CLI lock. Owners record responsibility, not a global task lock.

`review-merge` exits 1 when both branches changed the same record differently, even in disjoint fields.
Reconcile JSON by hand, then check the combined tree. Cross-plan dependencies also
receive combined validation. Generated Markdown is a disposable projection that no merge touches. Follow the repository's
Codex review and merge procedure; tracker commands perform neither hosted writes nor provider operations.

## Discovery and migration

```sh
"$PYTHON" scripts/plan_tracker.py scan --all-worktrees > /tmp/planning-inventory.json
```

Discovery includes explicit plan directories, first-party designs, runbook cases and planning headings
or filenames, plus ignored local Markdown/JSON plans. Captured vendor sources, paper notes, evidence and
generated state are excluded. Candidates need human classification; arbitrary prose is not a complete
machine-readable commitment language.

Snapshots record branch, revision, dirty flag and index digest without absolute paths. Source hashes are
rechecked; changing HEAD, status, index or worktree registration rejects the scan. The
[migration inventory](../evidence/plan-reconciliation/README.md) predates the index-digest enhancement and
retains HEAD, dirty flag and exact source-file hashes. It is historical; subsequent scans are reconciled
explicitly. Unresolved findings identify missing evidence rather than silently becoming completed work.
