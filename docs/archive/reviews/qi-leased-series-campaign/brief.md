# Brief: gororoba-quantum PR 1315, the series and campaign submitters under the submit lease

Read first: the workspace guide (~/Projects/gororoba-workspace/AGENTS.md), then gororoba-quantum's AGENTS.md
("Hardware services"), docs/notes/quantum_inspire/usage.md ("Submit lease") and scripts/qi_platform_leased.py.
Work read-only: change no file, never commit, push or stash, build nothing, make no network request to any provider;
spawn no subagents. You may run git and text tools; keep each check under 5 minutes.

Material: this worktree, branch qi-platform-leased/series-campaign-submitters at 09f18a85d, against origin/main
(`git diff origin/main...HEAD`, 10 files). Owner decision 2026-12-20: route five scripts that called
qi_platform.submit, which holds only a device-local token lock, through qi_platform_leased.submit, which takes the
account-wide submit lease (issue 893).

Claims, each to justify or falsify with file and line:
1. qi_bdsc_pauli_cases.py (--submit-next) and hypercomplex_campaign.py (--execute) now reach hardware only through
   qi_platform_leased.submit; hypercomplex still passes expected_cases_sha256 and its absolute deadline; pause reads,
   token_lock and collect stay on qi_platform.
2. qi_pathion_coset_block_series.py and qi_pathion_coset_coin_series.py keep their bytes (two Kaggle submission.json
   records pin them; check with sha256sum and git grep), and the new *_leased.py successors run the pinned gate's dry
   path under the series lock, then submit through the leased route; their --sanity and dry outputs equal the pinned
   gates' (author-measured).
3. qi_tuna_destination_sequential_run.py stays unchanged correctly: its sha256 9edff422... is cited by 15 retained
   records, the frozen campaign's producer_inputs bind it, and check() replays the campaign against its bytes.
4. The new tests fail on origin/main's scripts (author-measured: 10 failures) and pass here, so they catch the bypass;
   no test reaches a provider (every client is replaced).
5. A held or unconfigured lease ends a hypercomplex batch with a pre-dispatch refusal that writes preflight-refusal.json
   and blocks the batch directory until a separately approved retry. Judge whether that is the safe failure or a
   regression a user meets on the documented route.
6. The docs (usage.md, two runbooks, one case note) describe the new routes accurately.
Also name any submitter that still bypasses the lease (the author lists qi_tuna_destination_one_run.py,
qi_platform_wave.py, qi_mcp_server.py and the qi_platform.py submit CLI) and any you find beyond them.

Report: one Markdown report; each finding has severity (blocker, should-fix, nit), file and line, evidence, class.
End with a verdict line.
