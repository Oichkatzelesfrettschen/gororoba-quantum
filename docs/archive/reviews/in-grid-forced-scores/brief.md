# Adversarial read: in-grid forced scores and shell 1 stamps (gororoba-quantum)

Read ~/Projects/gororoba-workspace/AGENTS.md first, then AGENTS.md in this worktree. Change no file, start no job, spawn no subagent; use only ls, cat, rg, git log, git diff, git show, python3 for arithmetic on numbers you read.
Target: `git diff origin/main...HEAD` in this worktree: docs/evidence/tess-tglc-star-model/PREDICTIONS-in-grid-forced-scores.md (with amendments), in_grid_forced_scores.py, tests/test_tess_in_grid_forced_scores.py, in-grid-forced-scores-results.md and in-grid-forced-scores/, blind_s19_ccd3_shell_stamps.py and shell1-stamps/, the README paragraph and the two QRNG ledger rows.

Claims, each with its falsifier:
1. The prediction record and its amendments precede every result commit (git log order). Falsifier: a result file committed before the record or amendment it is judged by.
2. Each verdict in in-grid-forced-scores-results.md follows from forced-scores.tsv and summary.txt by the rule the record states (FS-1 replay to 0.01; FS-2 at most 0.5; FS-3 below R; FS-4 depth, with inconclusive defined). Falsifier: a verdict that the table numbers and the stated rule do not give.
3. The null excludes tracks within 10 px of every slow-table body at every bin, and the null seeds come only from qrng: references (#512, #513). Falsifier: a code path that skips a body or bin, or a literal seed.
4. The exact-track score and the nearest-trial score use the same stage 3 scoring code and the same pixel anchor convention, so FS-2's 0.643 loss for 2010 WD81 is a lattice effect and not an anchor or code difference. Falsifier: a difference in anchor (Horizons vs two-body pixel) or scoring path between the two numbers.
5. ST-1 (four V4 shell 1 peaks null-like) follows from shell1-stamps/stamps.tsv by the rule in the record. Falsifier: a stamp the rule would call point-like.
6. The tests fail when the replay, the exclusion or the anchor breaks. Falsifier: a rule with no test that fails when it is broken.
Report findings most severe first, with file:line and evidence each; at most 700 words.
