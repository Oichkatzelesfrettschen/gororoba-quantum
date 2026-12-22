# Citations of eight Lean files: review

Pull request 1380, tier T2. Two readers read 1e1a88cf0 on one [brief](brief.md) of six claims, with the cited theorem statements and
the diff attached: `agy` on gemini-4-neon-low, which confirms all six, and opencode on subq-savant-1.4-free at high effort, which confirms
claims 2 to 6.

| # | Finding | Raised by | Disposition |
|---|---|---|---|
| 1 | A5-765 cites the count theorems under "for every such table" without n >= 2 and 2 nonzero, and the mutation without F_3 | Savant | Fixed in the row and in the README of the counts |
| 2 | Statement 11 of that README still sets the equality with `cd_core.cd_sign` outside the Lean statements | Advisor | Fixed there and in row A5-629, the only other place that a search finds |

The Advisor, last among the local readers, found no wrong number. Findings: 2. Fixed 2.

## Checks

Each digest and each theorem name is read from the cited commit, ac1345cd63773cad6ac9ee7ebe5c894c7d3443b5 of gororoba-math. `ledger.py --check` and the self-test
of `wheel_algebra.py` pass. The merge waits for the full Lean gate and the Rocq run of the cited commit.
