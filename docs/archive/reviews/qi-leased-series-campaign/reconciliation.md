# Reconciliation: series and campaign submitters under the submit lease (pull request 1315)

Tier T3 by workspace/review_tier.py (hardware submission paths). Readers on the brief beside this file, read-only, at
09f18a85d: agy gemini-4-neon-low and opencode subq-savant-1.4-free; the owner's reviewer ruling of 2026-12-19 for the
session (agy Neon low, Savant, the Advisor, no Codex) answers the offer of further readers. The Advisor reads last.
The hosted Codex round is skipped: Codex usage is exhausted until 2026-12-21. No reader and no test reached a provider.

| Finding | Reader | Disposition |
|---|---|---|
| usage.md's list of submitters outside the lease omits qi_pathion_one_cz_null_submit.sh and qi_tuna17_interleaved_cases.py --submit | agy 1, savant F1 | Fixed (0da0689f8) |
| The leased block gate builds qi_platform.Client() before the pinned gate's local refusals, so a locally refused hardware call reads and refreshes the token | agy 2 | Boundary: both pinned gates also build the client on a hardware dry run once their refusals pass, and passing one client through keeps the submitting path at the pinned gates' token reads; building it after the gate (tried in 0da0689f8, reverted in the next commit) added a read on that path and an untested branch |
| Three docs say a missing lease refuses "before any write"; the batch copy, series-gate.json and the campaign records are written first | savant F3 | Fixed (0da0689f8): "before any write to the service" |
| The case note's numbered command sequence still names the pinned, unleased gates | savant F2 | Boundary: the sequence records the run of 2026-11-07; the dated amendment of 2026-12-20 below it routes every further submission to the _leased successors |
| A held lease, a transient condition, ends a hypercomplex batch with a durable preflight refusal that needs a newly approved retry | savant F4; agy claim 5 | Boundary: fail-closed with zero provider writes, the contract every local admission refusal of the campaign follows and its runbook documents |
| The source guard of test_qi_series_submit_lease.py covers four files and cannot see the two command-line submitters | savant F5 | Noted: those two stay outside the lease by this change's scope and are listed in usage.md |
| The ten failures of the new tests against main are measured with this branch's tests and successors over main's four scripts; on pristine main the file fails at collection | savant F6 | Fixed in the pull-request body |
| qi_tuna_destination_sequential_run.py stays unchanged | agy claim 3, savant | Confirmed: 15 retained records cite its sha256, and the frozen campaign's producer_inputs bind it; a leased executor needs a new frozen campaign and a new approval |

Verdicts: agy PASS WITH SHOULD-FIX; savant no blocker, one should-fix. Both should-fix items are fixed at 0da0689f8; the
scripts equal the reviewed 09f18a85d after the revert. QI_SUBMIT_LEASE_COMMAND is unset on the build host and the compute
workstation (read 2026-12-20), so every leased route refuses a hardware batch until the lease command is configured.
