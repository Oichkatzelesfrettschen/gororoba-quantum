# Review record: retention of the 2026-11-24 Quantum Inspire runs

The owner chose the reviewers on 2026-11-29: `codex` on gpt-daybreak-blue-latest at low effort, and agy on gemini-4-neon-low as red team. Both ran read-only at head 19897f86c on one brief, and `git status` was clean after the runs. 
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
4. Advisor, last, at 28a5cdfe5:
   - Does a digest pin `usage.json` or `research_state.json`? `git grep` of both old digests finds none. `qi_platform.py check docs/evidence/quantum_inspire` passes with the refreshed `usage.json` beside the unchanged `catalogue.json`.
   - The digest claim needed restating for the committed tree. `sha256sum -c` at the head matches all 45 lab-host files: the 42 committed ones and the three ignored logs. The collection only added files.
   - The replicated-q11 `family` and `question` were written without reading the design note. Both now come from `docs/design/tuna17-matched-response-replicated.md` ("Question"). No earlier acquisition of the series exists to reuse.
