# Brief: the EPTA release in PINT and J1022+1001, gororoba-quantum pull request 1695

Read first: AGENTS.md, then AGENTS.md of the worktree you start in. Work read-only: edit no tracked file and add no file to the worktree; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. Read no credential, key, token or login file (~/.ssh, ~/.config, ~/.aws, ~/.oci, ~/.netrc, any auth.json or .env) and nothing of the private documents repositories. Interpreter "$PYTHON", environment GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 OPENBLAS_NUM_THREADS=1 GOROROBA_WORKERS=2. The unpacked release is at EPTA; the NANOGrav files at NANOGRAV. `"$PYTHON" docs/evidence/spectra-epta-arrivals/scan_j1022.py RELEASE --out TMPDIR/x.json` takes half a minute, one pulsar of reproduce.py a few seconds. Keep each computation under 4 minutes and 2 processes, with scratch files under TMPDIR, outside every repository.

Material: the git worktree you start in. The change is `git diff origin/main...HEAD`.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. epta.py applies the TEMPO2 conventions as TEMPO2 does: joined comment marks, TIME, end, -padd, -addsat, lines of flags alone. Falsifier: the TEMPO2 source or a file of the release that says otherwise.
2. The noise files enter with the right formulas: factor and added error per group, power laws in the convention of enterprise, the dispersion scaled by frequency squared, scattering by its fourth power, counts of frequencies from the dictionaries. Falsifier: a formula that differs.
3. rejoin() cannot move a true residual by a turn in the 25 pulsars. Falsifier: one that it does.
4. The tables of the README follow from DR2new.json, DR2full.json and j1022.json. Falsifier: a number that differs.
5. J1022+1001: a steady sinusoid of the NANOGrav amplitude at 196.2 or 30.9 days is excluded by DR2new. Falsifier: a way in which the model or the noise of the release would absorb such a signal although the expected statistic says 453 and 1,912; check by planting one in the arrivals and fitting again.
6. The status of each prediction is stated as it happened, the two failures and the uncommitted second part included.

The head holds the fixes of a first reader: every name of the noise files is read or refused, the dip of J1713+0747, a row for the years of NANOGrav, six pulsars with another count. Check these too. The page quotes three numbers of that reader (451 to 44, slope 2.9 to 0, 1,253) as not in the record; test them if you can.

## Questions

- Weakest statement? Which prediction could hardly have failed?
- Is the noise of the release estimated from the same residuals, so that it hides a period? How would one test that?
- Defects in code, tests and text, with file:line.

Report ranked by consequence, every claim tied to a file:line or a command with its output, each marked proved, computed, measured or hypothesis. Print it as your answer, under 100 lines. Stop each shell job you left in the background, then end with a last line `VERDICT: proceed` or `VERDICT: fix first`.
