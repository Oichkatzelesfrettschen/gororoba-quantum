# Review: the A5 findings ledger keeps open and resolved rows in two files (pull request 1468)

Pull request 1468 splits `ledger.tsv` of `docs/evidence/a5-exceptional-fibers/` into the rows that stand or wait and
the rows with a verdict (`ledger_resolved.tsv`), and makes every reader read both. Tier T3.

First reader: `agy` on gemini-4-neon-high, at e153be1d2. Second reader: `opencode-go/deepseek-v4.1-flash` at high, at
d1a5fee2e. Last: the Advisor.

| Finding | Reader | Disposition |
|---|---|---|
| `a5-qpu-granular-data-audit.md` names audit schema v5 for counts pinned at a commit of v4 | agy | fixed |
| `scratch-runs/ANALYSIS.md` sends readers to `ledger.tsv` alone | agy | fixed: it names both files |
| `sort_files` raises `ValueError` on an empty file and leaves a staged file after a failed write | agy | fixed, with a test |
| No test shows that the results index and the audit bind the resolved file | agy | fixed: one assertion in each test file |
| About 30 documents link `ledger.tsv` for rows that are resolved | DeepSeek | fixed: they link the README, which names both files; two notes bound by digest in `docs/state/plans` keep their link |
| `docs/evidence/a5-gaussian-certificates/README.md` keeps its bytes by the root guide, as evidence of A5-500 | Codex | fixed: the file is as on main, and its link still opens `ledger.tsv` |
| `check_filing` alone passes an id that stands in both files with a fitting status in each | DeepSeek | boundary: `check` reports the repeated id, and `--check` and the results index run both |
| The cleanup after a failed write can raise a second error | DeepSeek | boundary: the first staged file is gone by then, and the run still ends with an `OSError` |
| `evidence_pivots.md` of the pathion kernel map lags 42 later runs | both | present on main before this change; it has a row of its own in the work ledger |
| A digest pinned before an edit is invisible to a scan of the edited files | Advisor | checked: the old bytes of every changed file, searched by sha256, are pinned nowhere |
| The tests of the last head are not the hosted replay's | Advisor | `full.yml` runs on 12a887d9, the last head that changes more than this record |

Evidence: all 764 lines stand in the two files, each once, and so do the 768 of main after the merge of pull request
1467. A hosted Singular replay of `nullity8_fiber_import.py`
changed the producer digest of its record and no value. The pathion evidence table and the output of
`scratch_ranks.py` are the same before and after the split.
