# Brief: two Heron case designs with their power (gororoba-quantum pull request 1555)

Read first: the workspace/AGENTS.md, then the worktree/AGENTS.md. Work read-only: edit no tracked file and add no file to the worktree; never commit, push or stash; start no cloud resource, send no provider job, read no provider account, and spawn no subagents. Read no credential, key, token or login file (~/.ssh, ~/.config, ~/.aws, ~/.netrc, any auth.json or .env) and nothing of the private documents repositories. Your own checks use one process, under 4 GB and under 2 minutes, with scratch files under TMPDIR; run Python with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096.

Material: the git worktree the worktree at commit 2746bebdd2fa2acb025c232911ceeb67d17136ec. Read git diff origin/main...HEAD.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. scripts/msq_screen_null.py computes the pass rates of the reader and persistence screens at the planted boundary and on a healthy qubit, and docs/evidence/measurement_sequence/screen-null.json is its output (--check). Falsifier: a statistic, bound or shot count that differs from docs/design/measurement-sequence-screen-successor.md.
2. scripts/q147_read_gap_power.py computes the power of the decision rule stated in results/live/Q147_READ_GAP_CASE.md and docs/evidence/q147-read-gap/prediction.md, and power.json is its output. Falsifier: a rule, threshold, gap or shot count that differs between the three.
3. Each decision rule can reject: planted known-bad inputs fail it. Falsifier: an outcome of the run that no row of the case's table covers, or a screen that every input passes.
4. The physics of the read-gap case holds: the 4 us wait clears the resonator before the x, and T1 decay, reset failure and thermal population are told apart by the arms. Falsifier: a confound that gives the same verdict as the claimed mechanism.
5. No text authorizes or claims a job; both cases read written, awaiting approval. Falsifier: a sentence or plan state that reads as approval or as a measured device result.
6. The two receipts of commit 2746bebdd are true: live_run.py changed only by an added campaign since the receipts before them. Falsifier: git log and git diff of that file.

Report each finding with file and line, a severity, and the command and output behind it. Name also the weakest prediction and what is missing. Close with the last line VERDICT: proceed or VERDICT: fix first.
