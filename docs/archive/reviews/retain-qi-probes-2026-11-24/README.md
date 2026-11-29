# Review record: retention of the 2026-11-24 Quantum Inspire runs

The owner chose the reviewers on 2026-11-29: `codex` on gpt-daybreak-blue-latest at low effort, and agy on gemini-4-neon-low as red team. Both ran read-only at head 19897f86c on one brief, and `git status` was clean after the runs. The Advisor reviewed last.

## Findings and dispositions

1. Both reviewers confirmed every claim of the brief.
   - The six run directories are complete: 17 circuit digests match, and the 9 completed jobs have raw shot lists whose length and counts match `results.json`.
   - The outcome table matches the job statuses: 8 failed, 9 completed.
   - `usage.json` holds 962 jobs, keeps every job present on main, and has an empty `unretained` list.
   - `research_state.json` gains six acquisitions and no other change.
   - No credential, account identifier or local path of ours enters the tree.
   - No job id repeats across the retained runs (932 ids).
2. The PR body table omitted the job count of the Tuna-17 probe (agy). Fixed in the body: 3 completed.
3. agy's table check shows that the Tuna-17 probe completed at 08:46Z, while `witness-a.cq` of batch 965260 failed at 08:49Z with the same provider disk message. The PR body records this: the fault sits with the provider and recurs.
