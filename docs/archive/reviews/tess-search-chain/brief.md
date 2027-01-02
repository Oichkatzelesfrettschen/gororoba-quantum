# Brief: planted bodies through the whole CCD 4 chain (gororoba-quantum, branch tess/search-chain)

Read first: WORKSPACE/AGENTS.md, then AGENTS.md of the worktree you start in. Work read-only: edit no tracked file and add no file to the worktree; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. Read no credential, key, token or login file (~/.ssh, ~/.config, ~/.aws, ~/.oci, ~/.netrc, any auth.json or .env) and nothing of the private documents repositories. Run code with "$PYTHON", environment GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 OPENBLAS_NUM_THREADS=1. Do not use the graphics card. Scratch goes to a directory you make with mktemp -d. The images of the searches are not on this host; the records are in the worktree.

Material: `git diff origin/main...HEAD`, all under docs/evidence/tess-tglc-star-model/injections-moving-sun/: search_chain.py (the run), search_chain_score.py (the scorer, written before the record was read), PREDICTIONS-search-chain.md, best-member/chain/control.json and bodies.json, and the last section of RESULT.md. Code it builds on: best_member_eight.py, best_member_follow_up.py, and blind_s19_cross_search.py, which they load.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. The run plants each body in both sectors, lets the unchanged search of sector 59 find it, and ranks sector 73 at the members of the measured peak. Falsifier: a place where the true path or the true member leaks into the measured reading.
2. Peaks are attributed rightly: the local maximum above 5.0046 nearest the true place, at most 2 pixels off, with several bodies in one copy. Falsifier: a body credited with the peak of another, or with a noise peak that stands there without any body; estimate how often.
3. Loss and limits of S3 and S4 follow the rule of PREDICTIONS-best-member.md and use the denominators that the predictions name. Falsifier: another reading of "the read at the true path of the bodies found in sector 59", or a wrong limit.
4. S0 to S5 were fixed before any score was seen, and the scorer changed only in names after the record existed. Falsifier: git history.
5. "Where the bodies go" and "why the measured peak costs bodies" follow from bodies.json. Falsifier: a number that does not come back.
6. The section says no more than one flux, one held image for each chip and one peak at a time support.

## Questions to answer

- Defects with file:line, in code, scorer and text. Which prediction could hardly fail?
- Is the two-sided count (lost minus gained) a fair price, when gained bodies pass by other members than their own?
- What does the false-alarm rate of the chain at a measured peak look like, and what is the smallest run that measures it?
- Which statement here is weakest?

Report ranked by consequence, every claim tied to a file:line or a command with its output, each marked proved, computed, measured or hypothesis. Print it as your answer, under 100 lines. Stop each shell job you left in the background, then end with a last line `VERDICT: proceed` or `VERDICT: fix first`.
