# Brief: wrong periods against the share a timing fit leaves, gororoba-quantum pull request 1694

Read first: AGENTS.md, then AGENTS.md of the worktree you start in. Work read-only: edit no tracked file and add no file to the worktree; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. Read no credential, key, token or login file (~/.ssh, ~/.config, ~/.aws, ~/.oci, ~/.netrc, any auth.json or .env) and nothing of the private documents repositories. Interpreter "$PYTHON", environment GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 OPENBLAS_NUM_THREADS=1 GOROROBA_WORKERS=2. The release it reads is at NANOGRAV; a small run: import period_shares from a scratch script, set SEED to another number, and call pulsar() for one small file (J1843-1113) with 100 trials, about 10 s. Keep each computation under 4 minutes and 2 processes, with scratch files under TMPDIR, outside every repository.

Material: the git worktree you start in. The change is `git diff origin/main...HEAD`.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. period_shares.py counts what PREDICTIONS-period-shares.md defines: the share, the eight ranges, the two strengths, the three answers, and the error between pulsars. Falsifier: a definition that differs.
2. The README table and the lines on T1 to T4 follow from period-shares.json. Falsifier: a number that the scorer does not print.
3. "Above that the strength decides" and "under 0.05, which is where a period lies within about a resolution element of one year, half a year or the length of the record". Falsifier: the record or a run that shows another cause or other periods.
4. The amendment to the prediction was made from shares alone and does not favor a result. Falsifier: a way in which the relative share makes T1 to T4 hold by construction.
5. The standard errors between pulsars are right for a ratio of sums. Falsifier: a better estimate that differs by much.

The head holds the fixes of a first reader: errors that leave out one pulsar at a time, the statement that T2 could hardly fail, the orbit among the small shares. Check these too.

## Questions

- Which prediction could hardly have failed, and does the text say so? Which statement is weakest?
- What does a reader with a real pulsar need that the section leaves out?
- Defects in code and text, with file:line.

Report ranked by consequence, every claim tied to a file:line or a command with its output, each marked proved, computed, measured or hypothesis. Print it as your answer, under 100 lines. Stop each shell job you left in the background, then end with a last line `VERDICT: proceed` or `VERDICT: fix first`.
