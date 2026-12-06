Read the workspace guide the workspace AGENTS.md first, then AGENTS.md and ci/AGENTS.md in this repository.

Role: code reviewer (codex). Find correctness defects.

Subject: gororoba-quantum pull request 1183, branch seed-scan-agents-rule, against origin/main; ci/AGENTS.md seed-ledger paragraph only. Read `git diff origin/main...HEAD`.

Claims: (1) every sentence of the new ci/AGENTS.md seed-ledger text matches the behavior of ci/seed_provenance.py at origin/main (seed_functions, target_ranges, refuse_rebound_bound, module_integers, range_bounds, constant_row_problems, literals); name any form the text says is counted that the code skips, or the reverse; (2) the text omits no rule a contributor needs to add or keep a seed row.

Rules: change no file, create no commit, run only read-only commands (a scratch directory under /tmp is allowed for test runs). For each finding give file:line, concrete failing input, expected and observed behavior, and severity (blocker, important, nit). State "no findings" per claim checked.

The red-teamer received the same brief with the role: find a way this change is wrong, misleads a reader, or hides a defect.
