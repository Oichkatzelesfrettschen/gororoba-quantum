# Justifications: PR 1088 review round (head ec5005b43)

Reviewers: codex (gpt-daybreak-blue, reasoning high, read-only, MCP servers off except arxiv and zbmath) and agy
(gemini-4-neon-low, every MCP server disabled), one brief (`brief.md`). Both left the tree clean. Each finding below is
checked against the source; fixes land in 24ee46076 (code), aadb9dd61 (records) and 7a141e4ea (audit).

| # | Finding | Reviewer | Verdict | Evidence |
|---|---|---|---|---|
| 1 | The Tier 2 reading decides a mechanism after rule 2's premise fails; "gate error" is unidentifiable because `--twirl` twirls gates and measurements together | codex 1, agy physics | Fixed in aadb9dd61 | `gororoba_quantum/live_run.py` sets `twirling.enable_gates` and `enable_measure` together; the reading now says "consistent with", names the missing arms, and states that no reading is a verdict of the case |
| 2 | "Correlation near 0 because V(y) is flat" conflicts with job 3's B = 0.118 [0.038, 0.197] | codex 1 | Fixed in aadb9dd61 | rule 5 now leaves flatness against the shot-noise floor undetermined |
| 3 | The residual e_1 + e_3 offset may be readout asymmetry (agy conjecture) | agy | Weakened, kept open | measured: `measured_summary_readout_corrected` gives 0.0230 against 0.0226 raw for job 2, so assignment asymmetry does not carry it; a measurement effect outside the assignment matrix stays possible, recorded in the reading |
| 4 | `samplex_arguments` compared by `repr`, which shows specifications alone | codex 2, agy 2 | Fixed in 24ee46076 | `same_arguments` compares specs, bound names and values; `test_arguments_compare_by_bound_value` (control: equal reprs, unequal values) fails before and passes after. Retained jobs: `TensorInterface({})` (measured), so the committed rebuilds held |
| 5 | Offline check trusts manifest-internal digests, ignores policy, shots, template digests, exact rebuild-check keys, samplex file name and contents | codex 3, agy 1 | Fixed in 24ee46076 and 7a141e4ea | `submitted_program` checks policy, shots, exact keys per kind, pinned samplex name, samplex template set; `_check_job` compares manifest template digests; the audit row now binds the manifest and its files in `source_files`, so a coordinated rewrite changes the audit; 12 of the new tests fail on ec5005b43 and pass after |
| 6 | Audit `submitted_pub_shots` undercounts a twirled job by 32 | codex 4 | Fixed in 24ee46076 and 7a141e4ea | the audit row for dc6da0ds2omc738hsga0 now reads 180224, equal to `collect.json` |
| 7 | Hardcoded `"static"` kind in the rebuild and the twirl denominator | agy 3 | Fixed in 24ee46076 | the rebuild takes each job's PUB kind (one kind per job required); `expected_register_shots` applies the randomization count to static jobs only; `test_dynamic_job_of_a_twirled_run_keeps_the_service_count` |
| 8 | B is signed and singular near zero visibility | codex 5 | Recorded | the readout states it and names the |V_out| form with a visibility floor for a future case; the approved CASE.md keeps its bytes |
| 9 | 183039 readout and deep-dive README overstate twin agreement (0.77 to 0.99) and list Tier 2 as open | codex 6 | Fixed in aadb9dd61 | `deep-dive/tier1-retained.txt` marrakesh replicas 0.501, 0.354, 0.680; both files now give per-device ranges |
| 10 | Execution options (rep_delay, max_execution_time) outside the rebuild | agy 3 | Boundary | they are executor options, not part of the QuantumProgram `prepare()` returns; the audit already binds the record that holds them; stated in a source comment |
| 11 | Claims 1, 2, 4 | both | Confirmed | algebra re-derived by both reviewers; codex reran the numbers (9.75 / 9.79, 12.04 / 12.00, 12.05 / 12.11, 0.075279 → 0.02256 → 0.007362) |

Conjectures carried forward as open items (hypothesis): a class-selective DD phase (codex), uniformized stochastic
contraction under twirl (codex), samplomatic boxing overhead behind job 3's visibility loss (agy, zero-QPU test: diff of
the two retained `submitted-isa.qpy` files). Their cheapest tests are in the readout's follow-up paragraph.

Validation after the fixes: 55 tests of the five retention test files pass; ruff, ruff format, mypy and
`shellcheck -S error scripts/retain_run.sh` clean; `compare_submitted_circuits.py --check-rows` 57 rows, 1238 items;
`research_state.py --check` 348 claims, 670 acquisitions; `ci/seed_provenance.py --check` passes; regenerated
manifests byte-identical to the committed ones.
