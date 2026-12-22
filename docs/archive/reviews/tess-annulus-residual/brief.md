# Brief: the annulus residual test of the TESS sector 59 offset bias

Read first: the AGENTS.md at the root of the current directory. Work read-only: change no file, start no job, run no measurement, spawn no subagent. Text and git reads, and short python3 reads of the TSV tables only.

Material: the worktree the reviewed worktree (branch tess/annulus-residual-offset), `git diff origin/main...HEAD`, all under docs/evidence/tess-tglc-star-model/: PREDICTIONS-annulus-residual.md, annulus_residual.py, annulus-residual/annulus-{19,59,73}.tsv, annulus-residual-results.md, and edits to detector-falsification.md, gls-flux-results.md and gls-walsh-results.md.

## Claims under review (each is a claim; justify or falsify it)

1. The predictions precede the measurement (commit 393f8f809 against the later commits), and the only change to the script between them is a blank line. Falsifier: a changed line of code or threshold.
2. A level common to core and annulus leaves the fitted amplitude unchanged, and an annulus-only pedestal b shifts it by -h b. Falsifier: gororoba_quantum/tess/gls_photometry.py fits no intercept, or weights break the identity.
3. Every number in the results table is the stated statistic of the TSV files over the 84 offset rows. Falsifier: a recomputed median that differs.
4. AR-1, AR-2 and AR-3 are scored as registered, and the refutation is limited to the annulus-pedestal form. Falsifier: a sentence that claims more, or a verdict the predictions file does not support.
5. "The retained records hold none [no unscored sector] for ED138 or 2010 WD81" and the reason given for sectors 86 and 93. Falsifier: a row of tess-footprint-census.tsv or a results file that names an unscored sector on science pixels.
6. The inference that a minority of bins carries the bias is marked as a hypothesis everywhere it appears. Falsifier: a sentence that asserts it.

Name defects with file:line, rank them by consequence, tie every claim to a file:line or a command with its output, and print the report as your answer in under 120 lines.
