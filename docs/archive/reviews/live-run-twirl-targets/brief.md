# Brief: gororoba-quantum PR 1105, twirl targets for live_run and the five-job ibm_kingston case (head 68e9b4675)

Read first: the workspace AGENTS.md (gororoba-infrastructure workspace/AGENTS.md), then AGENTS.md of this repository. Work read-only: change no file except your report; never commit, push, stash, submit to a provider, contact IBM Quantum or start a cloud resource; spawn no subagents. This host runs no builds, Python batches or test suites (owner rule): read and reason; where a check needs computation, write the exact command (run from the repository root with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096) and the output that would confirm or refute the claim, and the orchestrator runs it on the compute host.

You are the red team. The owner has approved this case to run once your findings are resolved, so look for anything that would waste QPU seconds, send a job other than the one the case describes, or let the readout reach a conclusion the data cannot carry.

Material: this worktree, branch live-run-twirl-targets; `git diff origin/main...HEAD`. Key files:
- gororoba_quantum/live_run.py: TWIRL_TARGETS, twirl_policy(), twirl_targets(), the --twirl argument (nargs "?", const "all"), the policy field "twirl", configure_sampler.
- gororoba_quantum/runtime_contracts.py (widened fakes), scripts/retain_submitted_program.py, scripts/compare_submitted_circuits.py.
- tests/gororoba_quantum/test_live_run_twirl_targets.py.
- The case: results/live/2026-11-30T074018.802086Z/CASE.md, precheck.py, precheck.json; the five dry runs 2026-11-30T074018.802086Z, 074110.044558Z, 074201.118187Z, 074251.004108Z, 074340.429803Z (record.json, isa.qpy.sha256), and the shared archive under results/live/archives/.
- The readout the case names: scripts/pathion_complex_map_coherent_record.py (merged on main in PR 1100) and scripts/pathion_kernel_map_check.py; scripts/approved_run.sh.

## Claims under review (each is a claim; justify or falsify it)

1. The flag maps exactly: no flag records twirl false and twirls nothing; --twirl and --twirl all record true and twirl gates and measurements; gates and measure record their string and set only enable_gates or only enable_measure; dynamic jobs stay untwirled. A record written before the change (twirl true or false) replays and compares unchanged. Falsifier: a code path (approval comparison, retain, compare, collect, any other reader of policy["twirl"]) that treats the string "measure" or "gates" as truthy "all", or rejects an old boolean record.
2. The approval comparison in approved_run.sh / live_run.py --approved-record distinguishes the five arms: a plan for --twirl measure can never be admitted against the --twirl gates record or the reverse. Falsifier: a comparison that reduces twirl to a boolean.
3. All five dry runs compile identical ISA circuits (same transpiler seed #272, same placement), and precheck.py measures what CASE.md says: measurement-only twirling keeps job 2's DD schedule (14,925 pulses), gates and all share 58,900. Falsifier: precheck.py counting pulses on the wrong program, or the submitted program differing from the prepare() output it inspects.
4. The decision rules 0 to 6 are decidable from the retained files the collect writes, each threshold is fixed before the run, and the predictions are falsifiable. Falsifier: a rule that cannot fail, a pairing by replica index that does not pair the same qubits, or a readout that would declare a measurement term from a difference smaller than run-to-run drift between jobs submitted minutes apart.
5. Cost: expected 55 to 68 s billed, worst case 200 s via --max-execution-seconds 40 per job, against 370 s remaining minus a 20 s reserve. Falsifier: a twirled job whose 32 randomizations x 512 shots bill more than the 11 to 14 s stated, or a cap that does not bound the billed time.
6. Staleness: the dry runs were made 2026-11-30 07:40Z; approved_run.sh re-plans at submit time and stops on a changed calibration value (exit 3). Falsifier: a route by which a recalibrated placement submits without a stop, or a moved placement that breaks the replica pairing across jobs.

## Questions to answer

- Is there a missing control (for example the job ordering, drift between jobs, a repeat of job 2) whose absence would leave rule 3 undecidable? Name its cost in seconds.
- Defects: code, case and records, with file:line.

Report ranked by consequence, every item tied to a file:line, a command with its output, or a record path, each marked proved, computed, measured or hypothesis. Print it as your answer, under 150 lines.
